import ast
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from antislop_python import (
    Policy,
    RestrictedCall,
    collect_files,
    lint_restricted_calls,
    lint_source,
    lint_swallowed_exceptions,
    load_policy,
    main,
)


POLICY = Policy(
    ("vendor",),
    (RestrictedCall("eval", "Use json.loads.", ("tests/*",)),),
    True,
    ("expected.py",),
)


class LintTests(unittest.TestCase):
    def test_restricted_call_reports_location_and_fix(self):
        findings = lint_restricted_calls(
            ast.parse("x = eval(data)"), "app.py", POLICY.restricted_calls
        )
        self.assertEqual(len(findings), 1)
        self.assertEqual(
            str(findings[0]),
            "app.py:1:5: AS001 restricted call 'eval'. Fix: Use json.loads.",
        )

    def test_dotted_call_and_nested_call(self):
        policy = replace(
            POLICY, restricted_calls=(RestrictedCall("time.sleep", "Use an event."),)
        )
        findings = lint_source("result = wrap(time.sleep(1))", "app.py", policy)
        self.assertEqual([finding.rule for finding in findings], ["AS001"])

    def test_call_matching_is_syntactic_not_symbol_resolution(self):
        cases = {
            "from builtins import eval as parse\nparse(data)": 0,
            "obj.eval(data)": 0,
            "factory().eval(data)": 0,
            "eval = custom_parser\neval(data)": 1,
            "getattr(builtins, 'eval')(data)": 0,
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(len(lint_source(source, "app.py", POLICY)), expected)

    def test_comments_strings_references_and_approved_paths_pass(self):
        for source, path in [
            ("# eval(data)\ntext = 'eval(data)'\nf = eval", "app.py"),
            ("json.loads(data)", "app.py"),
            ("eval(data)", "tests/test_parser.py"),
            ("eval(data)", "vendor/pkg/code.py"),
        ]:
            with self.subTest(source=source, path=path):
                self.assertEqual(lint_source(source, path, POLICY), [])

    def test_empty_handler_fixtures(self):
        for body in ["pass", "...", "'ignored'", "pass\n    ..."]:
            with self.subTest(body=body):
                source = f"try:\n    work()\nexcept ValueError:\n    {body}\n"
                findings = lint_swallowed_exceptions(ast.parse(source), "app.py")
                self.assertEqual(len(findings), 1)
                self.assertEqual(findings[0].rule, "AS004")
                self.assertEqual(findings[0].line, 3)

    def test_bare_and_exception_group_handlers(self):
        for clause in ["except:", "except* ValueError:"]:
            with self.subTest(clause=clause):
                findings = lint_source(
                    f"try:\n    work()\n{clause}\n    pass", "app.py", POLICY
                )
                self.assertEqual([finding.rule for finding in findings], ["AS004"])

    def test_handled_reraised_and_approved_exceptions_pass(self):
        for body, path in [
            ("raise", "app.py"),
            ("logger.exception('failed')", "app.py"),
            ("recover()", "app.py"),
            ("pass", "expected.py"),
        ]:
            with self.subTest(body=body, path=path):
                source = f"try:\n    work()\nexcept ValueError:\n    {body}"
                self.assertEqual(lint_source(source, path, POLICY), [])

    def test_disabled_handler_check_and_sorted_findings(self):
        source = "try:\n    eval(data)\nexcept Exception:\n    pass"
        findings = lint_source(source, "app.py", POLICY)
        self.assertEqual([finding.rule for finding in findings], ["AS001", "AS004"])
        policy = replace(POLICY, swallowed_exceptions=False)
        self.assertEqual(len(lint_source(source, "app.py", policy)), 1)

    def test_handler_exception_does_not_disable_call_check(self):
        source = "try:\n    eval(data)\nexcept ValueError:\n    pass"
        findings = lint_source(source, "expected.py", POLICY)
        self.assertEqual([finding.rule for finding in findings], ["AS001"])

    def test_invalid_python_is_not_a_pass(self):
        with self.assertRaises(SyntaxError):
            lint_source("def broken(", "app.py", POLICY)


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temporary = TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.policy_data = {
            "exclude": ["vendor"],
            "restricted_calls": [{"callee": "eval", "alternative": "Use json.loads."}],
            "swallowed_exceptions": {"enabled": True},
        }
        self.write_policy()
        (self.root / "app.py").write_text("print('ok')\n", encoding="utf-8")

    def write_policy(self):
        (self.root / "policy.json").write_text(
            json.dumps(self.policy_data), encoding="utf-8"
        )

    def run_cli(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = main(["--root", str(self.root), "--policy", "policy.json", *args])
        return result, stdout.getvalue(), stderr.getvalue()

    def test_clean_and_failing_cli(self):
        self.assertEqual(
            self.run_cli(), (0, "Checked 1 Python file(s); 0 violation(s).\n", "")
        )
        (self.root / "app.py").write_text("eval(data)\n", encoding="utf-8")
        result, output, error = self.run_cli()
        self.assertEqual(result, 1)
        self.assertIn("app.py:1:1: AS001", output)
        self.assertEqual(error, "")

    def test_explicit_root_not_current_directory_and_no_execution(self):
        (self.root / "app.py").write_text(
            "raise RuntimeError('must not execute')\n", encoding="utf-8"
        )
        checker = Path(__file__).resolve().parents[1] / "antislop_python.py"
        result = subprocess.run(
            [
                sys.executable,
                str(checker),
                "--root",
                str(self.root),
                "--policy",
                "policy.json",
            ],
            cwd=self.root.parent,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Checked 1 Python file(s)", result.stdout)

    def test_exclusion_prunes_invalid_python(self):
        vendor = self.root / "vendor"
        vendor.mkdir()
        (vendor / "broken.py").write_text("def broken(", encoding="utf-8")
        self.assertEqual(self.run_cli()[0], 0)

    def test_process_exit_codes_for_violation_and_invalid_policy(self):
        checker = Path(__file__).resolve().parents[1] / "antislop_python.py"
        command = [
            sys.executable,
            str(checker),
            "--root",
            str(self.root),
            "--policy",
            "policy.json",
        ]
        (self.root / "app.py").write_text("eval(data)", encoding="utf-8")
        violation = subprocess.run(command, capture_output=True, text=True, check=False)
        self.assertEqual(violation.returncode, 1)
        self.assertIn("AS001", violation.stdout)
        (self.root / "policy.json").write_text("{}", encoding="utf-8")
        invalid = subprocess.run(command, capture_output=True, text=True, check=False)
        self.assertEqual(invalid.returncode, 2)
        self.assertIn("ERROR:", invalid.stderr)

    def test_excluding_all_files_fails_instead_of_reporting_clean(self):
        self.policy_data["exclude"] = ["*.py"]
        self.write_policy()
        self.assertEqual(self.run_cli()[0], 2)

    def test_overlapping_targets_are_deduplicated(self):
        files = collect_files(self.root, [".", "app.py"], POLICY)
        self.assertEqual(files, [self.root / "app.py"])

    def test_missing_outside_non_python_and_empty_targets_fail(self):
        (self.root / "empty").mkdir()
        for target in [
            "missing.py",
            "..",
            str(self.root.parent),
            "policy.json",
            "empty",
        ]:
            with self.subTest(target=target):
                result, _, error = self.run_cli(target)
                self.assertEqual(result, 2)
                self.assertIn("ERROR:", error)

    def test_missing_root_or_policy_fails(self):
        (self.root / "policy.json").unlink()
        self.assertEqual(self.run_cli()[0], 2)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(
                main(["--root", str(self.root / "missing"), "--policy", "policy.json"]),
                2,
            )
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            main([])
        self.assertEqual(error.exception.code, 2)

    def test_syntax_and_encoding_failures(self):
        for content in [b"def broken(", b"# coding: no-such-codec\n", b"\xff\n"]:
            with self.subTest(content=content):
                (self.root / "app.py").write_bytes(content)
                self.assertEqual(self.run_cli()[0], 2)

    def test_python_source_encoding_is_honored(self):
        (self.root / "app.py").write_bytes(b"# coding: latin-1\nname = '\xe9'\n")
        self.assertEqual(self.run_cli()[0], 0)

    def test_invalid_policy_fixtures(self):
        fixtures = [
            [],
            {},
            {**self.policy_data, "typo": True},
            {**self.policy_data, "exclude": "../outside"},
            {**self.policy_data, "exclude": ["../outside"]},
            {**self.policy_data, "exclude": ["C:\\outside"]},
            {**self.policy_data, "exclude": ["."]},
            {**self.policy_data, "exclude": ["vendor/"]},
            {**self.policy_data, "restricted_calls": {}},
            {**self.policy_data, "restricted_calls": [{"callee": "eval"}]},
            {
                **self.policy_data,
                "restricted_calls": [{"callee": "", "alternative": "fix"}],
            },
            {
                **self.policy_data,
                "restricted_calls": [{"callee": "for", "alternative": "fix"}],
            },
            {
                **self.policy_data,
                "restricted_calls": [{"callee": "eval", "alternative": ""}],
            },
            {
                **self.policy_data,
                "restricted_calls": self.policy_data["restricted_calls"] * 2,
            },
            {**self.policy_data, "swallowed_exceptions": {"enabled": "yes"}},
            {**self.policy_data, "swallowed_exceptions": {"enabled": True, "alow": []}},
        ]
        for fixture in fixtures:
            with self.subTest(fixture=fixture):
                (self.root / "policy.json").write_text(
                    json.dumps(fixture), encoding="utf-8"
                )
                self.assertEqual(self.run_cli()[0], 2)

    def test_duplicate_keys_and_invalid_json_fail(self):
        for content in ['{"exclude": [], "exclude": []}', "{"]:
            with self.subTest(content=content):
                (self.root / "policy.json").write_text(content, encoding="utf-8")
                self.assertEqual(self.run_cli()[0], 2)

    def test_narrow_exceptions_load_and_apply(self):
        self.policy_data["restricted_calls"][0]["allow"] = ["app.py"]
        self.write_policy()
        policy = load_policy(self.root / "policy.json")
        self.assertEqual(lint_source("eval(data)", "app.py", policy), [])
        self.assertEqual(len(lint_source("eval(data)", "other.py", policy)), 1)

    def test_symlink_escape_is_rejected(self):
        with TemporaryDirectory() as outside:
            target = Path(outside) / "outside.py"
            target.write_text("eval(data)", encoding="utf-8")
            try:
                (self.root / "linked.py").symlink_to(target)
            except OSError as error:
                self.skipTest(f"symlink creation unavailable: {error}")
            self.assertEqual(self.run_cli()[0], 2)
            self.assertEqual(self.run_cli("linked.py")[0], 2)

    def test_in_root_directory_links_are_rejected_or_explicitly_excluded(self):
        package = self.root / "package"
        package.mkdir()
        (package / "code.py").write_text("print('ok')", encoding="utf-8")
        try:
            (self.root / "linked").symlink_to(package, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"symlink creation unavailable: {error}")
        self.assertEqual(self.run_cli()[0], 2)
        self.assertEqual(self.run_cli(str(Path("linked") / "code.py"))[0], 2)
        self.policy_data["exclude"] = ["linked"]
        self.write_policy()
        self.assertEqual(self.run_cli()[0], 0)


if __name__ == "__main__":
    unittest.main()
