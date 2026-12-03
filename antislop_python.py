"""Opt-in, syntactic Python policy checks; never imports or executes target code."""

import argparse
import ast
from dataclasses import dataclass
from fnmatch import fnmatchcase
import json
import keyword
import os
from pathlib import Path, PurePosixPath
import sys
import tokenize


@dataclass(frozen=True, order=True)
class Diagnostic:
    path: str
    line: int
    column: int
    rule: str
    cause: str
    fix: str

    def __str__(self) -> str:
        return (
            f"{self.path}:{self.line}:{self.column}: {self.rule} "
            f"{self.cause} Fix: {self.fix}"
        )


@dataclass(frozen=True)
class RestrictedCall:
    callee: str
    alternative: str
    allow: tuple[str, ...] = ()


@dataclass(frozen=True)
class Policy:
    exclude: tuple[str, ...]
    restricted_calls: tuple[RestrictedCall, ...]
    swallowed_exceptions: bool
    allow_swallowed: tuple[str, ...] = ()


def _object(value: object, required: set[str], optional: set[str]) -> dict:
    if not isinstance(value, dict):
        raise ValueError("policy sections must be JSON objects")
    if not required <= value.keys() or value.keys() - required - optional:
        raise ValueError(
            f"expected keys {sorted(required)}; optional {sorted(optional)}"
        )
    return value


def _patterns(value: object) -> tuple[str, ...]:
    if not isinstance(value, list):
        raise ValueError("path patterns must be arrays")
    for pattern in value:
        if (
            not isinstance(pattern, str)
            or not pattern.strip()
            or "\\" in pattern
            or ":" in pattern
            or pattern.startswith("/")
            or any(part in {"", ".", ".."} for part in pattern.split("/"))
        ):
            raise ValueError("patterns must be nonempty root-relative POSIX globs")
    return tuple(value)


def _unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate policy key: {key}")
        result[key] = value
    return result


def load_policy(path: Path) -> Policy:
    data = _object(
        json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object),
        {"exclude", "restricted_calls", "swallowed_exceptions"},
        set(),
    )
    if not isinstance(data["restricted_calls"], list):
        raise ValueError("restricted_calls must be an array")
    restrictions = []
    names = set()
    for item in data["restricted_calls"]:
        item = _object(item, {"callee", "alternative"}, {"allow"})
        callee = item["callee"]
        alternative = item["alternative"]
        if not isinstance(callee, str) or not all(
            part.isidentifier() and not keyword.iskeyword(part)
            for part in callee.split(".")
        ):
            raise ValueError("callee must be a dotted Python name")
        if callee in names:
            raise ValueError(f"duplicate restricted callee: {callee}")
        if not isinstance(alternative, str) or not alternative.strip():
            raise ValueError("each restricted call needs an approved alternative")
        names.add(callee)
        restrictions.append(
            RestrictedCall(callee, alternative, _patterns(item.get("allow", [])))
        )
    swallowed = _object(data["swallowed_exceptions"], {"enabled"}, {"allow"})
    if not isinstance(swallowed["enabled"], bool):
        raise ValueError("swallowed_exceptions.enabled must be a boolean")
    return Policy(
        _patterns(data["exclude"]),
        tuple(restrictions),
        swallowed["enabled"],
        _patterns(swallowed.get("allow", [])),
    )


def matches_path(path: str, patterns: tuple[str, ...]) -> bool:
    """Match the file or an ancestor directory, case-sensitively."""
    parts = PurePosixPath(path).parts
    return any(
        fnmatchcase("/".join(parts[:end]), pattern)
        for end in range(1, len(parts) + 1)
        for pattern in patterns
    )


def _callee_name(node: ast.expr) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = _callee_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else ""
    return ""


def lint_restricted_calls(
    tree: ast.AST, path: str, restrictions: tuple[RestrictedCall, ...]
) -> list[Diagnostic]:
    """Match exact call spellings, not imported aliases or runtime identities."""
    active = {
        restriction.callee: restriction
        for restriction in restrictions
        if not matches_path(path, restriction.allow)
    }
    findings = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and (name := _callee_name(node.func)) in active:
            findings.append(
                Diagnostic(
                    path,
                    node.lineno,
                    node.col_offset + 1,
                    "AS001",
                    f"restricted call '{name}'.",
                    active[name].alternative,
                )
            )
    return sorted(findings)


def lint_swallowed_exceptions(
    tree: ast.AST, path: str, allow: tuple[str, ...] = ()
) -> list[Diagnostic]:
    """Find exception handlers consisting only of pass or constant expressions."""
    if matches_path(path, allow):
        return []
    return sorted(
        Diagnostic(
            path,
            node.lineno,
            node.col_offset + 1,
            "AS004",
            "exception handler silently discards the failure.",
            "Handle the failure explicitly or re-raise; approve narrow path exceptions.",
        )
        for node in ast.walk(tree)
        if isinstance(node, ast.ExceptHandler)
        and all(
            isinstance(statement, ast.Pass)
            or (
                isinstance(statement, ast.Expr)
                and isinstance(statement.value, ast.Constant)
            )
            for statement in node.body
        )
    )


def lint_source(source: str, path: str, policy: Policy) -> list[Diagnostic]:
    """Return deterministic diagnostics; syntax errors are not successful checks."""
    if matches_path(path, policy.exclude):
        return []
    tree = ast.parse(source, filename=path)
    findings = lint_restricted_calls(tree, path, policy.restricted_calls)
    if policy.swallowed_exceptions:
        findings.extend(lint_swallowed_exceptions(tree, path, policy.allow_swallowed))
    return sorted(findings)


def _raise_walk_error(error: OSError) -> None:
    raise error


def collect_files(root: Path, targets: list[str], policy: Policy) -> list[Path]:
    files = set()
    for target in targets:
        candidate = root / target
        resolved = candidate.resolve(strict=True)
        if not resolved.is_relative_to(root):
            raise ValueError(f"target escapes repository root: {target}")
        if candidate.is_symlink() or Path(os.path.abspath(candidate)) != resolved:
            raise ValueError(f"symlink targets are unsupported: {target}")
        relative = resolved.relative_to(root).as_posix()
        if matches_path(relative, policy.exclude):
            continue
        if resolved.is_file():
            if resolved.suffix != ".py":
                raise ValueError(f"target is not a Python file: {target}")
            files.add(resolved)
            continue
        for directory, directories, filenames in os.walk(
            resolved, onerror=_raise_walk_error
        ):
            parent = Path(directory)
            for name in sorted(directories + filenames):
                entry = parent / name
                relative = entry.relative_to(root).as_posix()
                if matches_path(relative, policy.exclude):
                    if name in directories:
                        directories.remove(name)
                    continue
                if entry.is_symlink() or entry.resolve(strict=True) != entry:
                    raise ValueError(f"symlinks are unsupported: {relative}")
                if name in filenames and entry.suffix == ".py":
                    if not entry.is_file():
                        raise ValueError(f"not a regular Python file: {relative}")
                    files.add(entry)
    if not files:
        raise ValueError("no Python files selected after exclusions")
    return sorted(files)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--policy", required=True, type=Path)
    parser.add_argument("paths", nargs="*", default=["."])
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("--root must be a directory")
        policy_path = root / args.policy
        policy = load_policy(policy_path)
        findings = []
        files = collect_files(root, args.paths, policy)
        for path in files:
            with tokenize.open(path) as source:
                findings.extend(
                    lint_source(
                        source.read(), path.relative_to(root).as_posix(), policy
                    )
                )
    except (OSError, ValueError, SyntaxError, RecursionError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    for finding in sorted(findings):
        print(finding)
    print(f"Checked {len(files)} Python file(s); {len(findings)} violation(s).")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
