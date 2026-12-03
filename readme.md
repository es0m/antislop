# antislop

Turn the lessons from Lauren Tan's [All Code Is Slop (Except Mine)](https://www.youtube.com/watch?v=O_zcc6Xl12g)
into repeatable engineering constraints for C++, C#, and Python codebases.

Prefer safe APIs, compiler checks, linters, architecture constraints, and executable
verification over ever-growing agent prompts. Review what the checks cannot decide.

## What is here

- [Lessons and sources](docs/lessons.md): timestamped takeaways and adaptation limits.
- [Rules](rules/antislop.md): stable rule IDs, enforcement mechanisms, and evidence.
- [Agent instructions](AGENTS.md): the implementation and verification workflow.
- [C++ instructions](.github/instructions/cpp.instructions.md),
  [C# instructions](.github/instructions/csharp.instructions.md), and
  [Python instructions](.github/instructions/python.instructions.md): language-specific guidance.
- [Python checker](antislop_python.py), [policy](python-policy.json), and
  [tests](tests/test_antislop_python.py): opt-in AST checks for call spellings
  and empty exception handlers.
- [Review agent](.github/agents/antislop-review.agent.md), with optional
  [architecture](.github/agents/antislop-architecture.agent.md) and
  [verification](.github/agents/antislop-verification.agent.md) subagents.

**Status:** the Python checker implements the two narrow checks below.
C++/C# guidance and architecture policies remain instructions, not implemented
linters. No CI gates or merge protection are installed here.

## Adopt in a C++, C#, or Python repository

1. Copy `rules`, the relevant `.github` files, and these instructions into the
   target repository. Merge `AGENTS.md` with existing guidance rather than replacing it.
   `docs/lessons.md` is optional source context, not required on every agent run.
2. Record the repository's actual build, format, lint, test, and runtime commands
   in its agent instructions. Identify source roots, generated/vendor exclusions,
   allowed dependency edges, restricted APIs, and approved alternatives.
3. Use checked-in `.clang-format`/`.clang-tidy` for C++, `.editorconfig` and
   Roslyn analyzers for C#, or Ruff/project equivalents for Python.
   Preserve existing style; this pack prescribes no
   universal naming convention, line length, or source-directory layout.
4. Enforce the adopted rules in CI. Add a passing and a failing fixture for each
   custom hard constraint. A Markdown rule or successful build alone is not
   evidence that a directory or dependency policy is enforced.
5. Review a new diff using the review agent. Supply the base/head or local-diff
   scope, intended behavior, configured gates, and available runtime evidence.
   The same agent profiles can be used as bounded subagents by a parent agent.

## Candidate verification commands

These are examples to adapt, not commands verified against a project in this repo.
Run them from the target repository using its actual paths, presets, and tool versions.

```powershell
# C++: existing CMake/CTest project with a compilation database.
clang-format --dry-run --Werror .\src\changed.cpp
clang-tidy -p .\build .\src\changed.cpp
cmake --build .\build --config Debug
ctest --test-dir .\build -C Debug --output-on-failure

# C#: existing SDK-style solution with configured analyzers.
dotnet format .\Product.sln --verify-no-changes
dotnet build .\Product.sln -warnaserror
dotnet test .\Product.sln --no-build
```

Use the project's established equivalent for MSBuild, other build systems, test
runners, or formatters. These commands do not implement architecture checks.
Configure target/project dependency tests or semantic analyzers separately.

## Python checker

Requires Python 3.11+ and only the standard library. It parses target files without
importing or executing them. Copy `antislop_python.py` and an adopted policy to a
consumer repository; no installation or framework is required.

```powershell
python .\antislop_python.py --root . --policy python-policy.json
# Optional file/directory targets are resolved against --root, not the shell cwd.
python .\antislop_python.py --root D:\repo --policy python-policy.json src tests
```

`--root` and `--policy` are mandatory. Relative policy paths also resolve against
the root. With no targets, scan the root recursively for `.py` files.
Missing/outside-root targets, unexcluded symlinks, invalid encodings, syntax
errors, empty selections, and unreadable files fail visibly. `.pyi` files are not
scanned. Diagnostics are sorted by root-relative path and location and contain
the AS ID, cause, and approved fix. Lines and UTF-8 byte columns are one-based.
Exit codes: `0` clean, `1` policy violations, `2` configuration/input errors.

- **AS001:** `restricted_calls` lists exact dotted call spellings, approved
  `alternative` text, and optional `allow` path patterns. There are no built-in
  API bans. This repo's policy restricts `eval` and `exec`; adopt or change it
  deliberately, not as a speaker-prescribed universal policy.
- **AS004:** `swallowed_exceptions.enabled` opts into rejecting any `except` or
  `except*` handler whose body consists only of `pass` or constant expressions
  (including `...`). Optional `allow` paths permit approved expected-error cases.
  Logging, recovery, and re-raising pass. This does not prove error handling is
  correct or detect every way to hide a failure.

Policies are strict JSON with the three required top-level keys shown in
[`python-policy.json`](python-policy.json). Unknown/duplicate keys, malformed
sections, duplicate callees, or missing alternatives fail rather than disabling
checks. `exclude` prunes files/directories for all checks; per-check `allow` leaves
other checks enabled. Patterns use case-sensitive, root-relative POSIX spelling
(`/` even on Windows). They match files or ancestor directories using Python
`fnmatchcase`: `*` can cross `/`, and `**` has no special recursive semantics.
For example, `vendor` excludes the root vendor tree and `tests/*` allows calls
under tests. Approve narrow exceptions with a recorded reason in code review;
neither comments nor `noqa` silently suppress these checks.

**Limits:** call matching uses AST syntax, not Python symbol resolution.
`time.sleep()` matches that configured spelling; `import time as t; t.sleep()`
does not. A locally rebound `eval()` still matches `eval`. Dynamic attribute
lookups, callable aliases, import graphs, transitive dependencies, types,
scheduling correctness, and runtime behavior are not analyzed. Use appropriate
semantic/import-graph tools for adopted architecture rules, not this checker.
Comments, strings, and bare function references do not count as calls.

Reusable functions are `load_policy`, `lint_restricted_calls`,
`lint_swallowed_exceptions`, and `lint_source`. Lint functions return
`Diagnostic` objects without writing files; `lint_source` propagates syntax errors.
Public lint functions expect root-relative POSIX paths and validated policies;
`load_policy` is the validation boundary for JSON policies.

## Checks for this repository

```powershell
python -m unittest discover -s tests -v
ruff check .
ruff format --check .
python .\antislop_python.py --root . --policy python-policy.json
```

Ruff is separate optional development tooling, not a checker runtime dependency.
Its checked-in configuration selects standard error, undefined-name, and
bug-prone-pattern checks. Consumer repositories should retain their established
formatter, lint, type-check, and test configuration rather than copying it blindly.
The tests include passing/failing source fixtures, approved exceptions, CLI
execution, root/exclusion behavior, and configuration failures.

## Checker contract

Checkers must take an explicit repository root and policy, respect generated/vendor
exclusions, produce deterministic diagnostics containing rule ID, location, cause,
and approved fix, and exit nonzero on violations or tool/configuration failures.
Do not silently skip an unavailable check or call a text search semantic analysis.
Directory checks must validate configured roots and placement; dependency checks
must resolve actual project/target and source dependencies, including forbidden
transitive reachability where the policy requires it.

Track escaping defects, user-visible latency, and rollback rates alongside throughput.
The talk's reported delivery numbers are context, not a quality target or permission
for autonomous merging.

