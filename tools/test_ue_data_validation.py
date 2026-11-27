#!/usr/bin/env python3
"""Isolated stdlib tests; no existing UE project or user data is opened."""
import contextlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOL = Path(__file__).with_name("ue_data_validation.py")

class PreflightTests(unittest.TestCase):
    def test_gate_module_exists(self):
        self.assertTrue(TOOL.is_file(), "DataValidation gate not implemented")


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert TOOL.is_file(), "Missing DataValidation gate (expected RED)"
        spec = importlib.util.spec_from_file_location("dv", TOOL)
        cls.dv = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.dv)

    def setUp(self):
        temporary_root = TOOL.parent.parent / "test-temp"
        temporary_root.mkdir(exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(prefix="dv test ", dir=temporary_root)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.project = self.root / "project with space.uproject"
        self.project.write_text("{}", encoding="utf-8")
        self.engine = self.root / "UE engine"
        exe = self.engine / "Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
        exe.parent.mkdir(parents=True)
        exe.touch()
        self.args = ["run", "--uproject", str(self.project), "--allow-project", str(self.project),
                     "--ue-root", str(self.engine), "--log-dir", str(self.root / "logs")]

    def call(self, args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            rc = self.dv.main(args)
        return rc, out.getvalue()

    def test_dry_run_is_not_quality_pass(self):
        with patch.object(self.dv.subprocess, "run") as run:
            rc, out = self.call(self.args + ["--dry-run"])
        self.assertEqual(rc, 0)
        self.assertIn("DRY RUN / NOT EXECUTED", out)
        self.assertIn("-run=DataValidation", out)
        self.assertNotIn("PASS", out)
        run.assert_not_called()

    def test_missing_engine(self):
        args = self.args[:]
        args[args.index("--ue-root")+1] = str(self.root / "absent")
        self.assertEqual(self.call(args)[0], 3)

    def test_outside_denied(self):
        # Checkout may sit under the Windows scratch root; force 'outside scratch' explicitly.
        with patch.object(self.dv.common, "SCRATCH", r"Q:\ccgs-test-no-scratch"):
            self.assertEqual(self.call(["run", "--uproject", str(self.project)])[0], 2)

    def test_allow_project_is_exact_file(self):
        for allow in (self.root, self.root / "other.uproject"):
            args = self.args[:]
            args[args.index("--allow-project")+1] = str(allow)
            self.assertEqual(self.call(args)[0], 2)

    def test_canonical_boundary(self):
        self.assertTrue(self.dv.inside(self.project, self.root))
        self.assertFalse(self.dv.inside(self.root.with_name(self.root.name + "neighbor") / "a", self.root))
        self.assertFalse(self.dv.inside(self.root / ".." / "escape", self.root))
        alias = self.root / "alias"
        try:
            alias.symlink_to(self.root.parent, target_is_directory=True)
        except OSError:
            return
        self.assertFalse(self.dv.inside(alias / "escape", self.root))

    def test_no_engine_from_config(self):
        config = self.root / "project.yaml"
        config.write_text('engine:\n  version: "5.7"\n', encoding="utf-8")
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(self.dv.engine_root(None, config))

    def test_engine_priority(self):
        config = self.root / "project.yaml"
        config.write_text('engine:\n  path: "C:/UE with space"\n', encoding="utf-8")
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(self.dv.engine_root(None, config), Path("C:/UE with space"))
            with patch.dict(os.environ, {"UE_ROOT":"env-engine"}):
                self.assertEqual(self.dv.engine_root(None, config), Path("env-engine"))
                self.assertEqual(self.dv.engine_root("explicit", config), Path("explicit"))

    def test_missing_log(self):
        self.assertEqual(self.call(["parse", "--log", str(self.root / "missing")])[0], 3)

    def test_unknown_and_truncated_logs(self):
        for text in ("", "Error budget is a project label", "LogInit: Success - 0 error(s), 0 warning(s)\n"):
            self.assertEqual(self.dv.parse_text(text)[0], 3)

    def test_timeout(self):
        with patch.object(self.dv.subprocess, "run", side_effect=subprocess.TimeoutExpired("ue", 1)):
            rc, out = self.call(self.args + ["--timeout", "1"])
        self.assertEqual(rc, 3)
        self.assertIn("timeout", out)

    def test_nonzero_engine(self):
        with patch.object(self.dv.subprocess, "run", return_value=subprocess.CompletedProcess([], 7)):
            rc, out = self.call(self.args)
        self.assertEqual(rc, 3)
        self.assertIn("engine exit 7", out)

    def test_no_fresh_log(self):
        with patch.object(self.dv.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)):
            self.assertEqual(self.call(self.args)[0], 3)

    def test_spawn_error(self):
        with patch.object(self.dv.subprocess, "run", side_effect=OSError("cannot start")):
            self.assertEqual(self.call(self.args)[0], 3)

    def test_bad_timeout(self):
        self.assertEqual(self.call(self.args + ["--timeout", "0"])[0], 2)

class ConfigReviewRegressionTests(unittest.TestCase):
    """I1: inspect the whole literal engine mapping before selecting a binary."""
    setUpClass = classmethod(GateTests.setUpClass.__func__)
    setUp = GateTests.setUp
    call = GateTests.call

    def check_rejected_config(self, text):
        config = self.root / "project.yaml"
        config.write_text(text, encoding="utf-8")
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                self.dv.engine_root(None, config)
            # Exercise real config reader through main while intercepting only
            # its config location, not its result. No executable may be started.
            real_resolve = self.dv.engine_root
            args = self.args[:]
            index = args.index("--ue-root")
            del args[index:index+2]
            with patch.object(self.dv, "engine_root", side_effect=lambda explicit, ignored: real_resolve(explicit, config)):
                with patch.object(self.dv.subprocess, "run") as engine:
                    rc, out = self.call(args)
            self.assertEqual(rc, 3)
            self.assertIn("engine configuration", out)
            engine.assert_not_called()

    def test_duplicate_engine_path(self):
        self.check_rejected_config("engine:\n  path: /first-engine\n  path: /second-engine\n")

    def test_duplicate_engine_section(self):
        self.check_rejected_config("engine:\n  path: /first-engine\nengine:\n  path: /second-engine\n")

    def test_null_empty_and_nonstring_path(self):
        for value in ("null", "Null", "~", "true", "false", "123", "1.5", "[]", "{}", "", "''", '\"\"'):
            with self.subTest(value=value):
                self.check_rejected_config("engine:\n  path: " + value + "\n")

    def test_unsupported_relevant_yaml_after_valid_path(self):
        for suffix in ("engine: {path: /second}\n", "engine :\n  path: /second\n",
                       "'engine':\n  path: /second\n", "---\nengine:\n  path: /second\n",
                       "<<: *defaults\n", "  path : /second\n", "  nested:\n    path: /second\n"):
            with self.subTest(suffix=suffix):
                self.check_rejected_config("engine:\n  path: /first-engine\n" + suffix)

    def test_single_literal_control_and_explicit_priority(self):
        config = self.root / "project.yaml"
        config.write_text("name: Fixture\nengine:\n  version: '5.7'\n  path: '/engine with space' # comment\nkind: game\n", encoding="utf-8")
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(self.dv.engine_root(None, config), Path("/engine with space"))
            config.write_text("engine:\n  path: null\n", encoding="utf-8")
            self.assertEqual(self.dv.engine_root("/explicit", config), Path("/explicit"))

class ParserContractTests(unittest.TestCase):
    """Synthetic severity cases, NOT calibrated UE positive/negative fixtures."""
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("dv_parser", TOOL)
        cls.dv = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.dv)

    def test_real_smoke_is_not_quality_pass(self):
        text = (TOOL.parent / "fixtures/aaa_ue574/dv_smoke_excerpt_log.txt").read_text()
        rc, reason = self.dv.parse_text(text)
        self.assertEqual(rc, 3)
        self.assertIn("checked", reason)

    def test_synthetic_validation_error(self):
        text = self.complete("LogContentValidation: Error: Fixture asset failed validation")
        self.assertEqual(self.dv.parse_text(text)[0], 1)

    def test_warning_not_error(self):
        text = self.complete("LogContentValidation: Warning: Error budget is just an asset name")
        self.assertEqual(self.dv.parse_text(text)[0], 3)

    def test_other_category_error_is_execution_not_asset_verdict(self):
        self.assertEqual(self.dv.parse_text(self.complete("LogInit: Error: unrelated startup failure"))[0], 3)

    def test_truncated_error_is_not_completed_validation(self):
        self.assertEqual(self.dv.parse_text("LogContentValidation: Error: failed")[0], 3)

    def test_zero_enumerated(self):
        text = self.complete("").replace("validate 1 assets", "validate 0 assets")
        self.assertEqual(self.dv.parse_text(text)[0], 3)

    def test_unrecognised_checked_format_never_passes(self):
        text = self.complete("Invented summary: 100 checked and passed")
        self.assertEqual(self.dv.parse_text(text)[0], 3)

    def test_review_completion_before_start_is_truncated(self):
        text = ("LogInit: Display: Success - 0 error(s), 0 warning(s)\n"
                "Execution of commandlet took: 1.12 seconds\n"
                "LogInit: Executing Class /Script/DataValidation.DataValidationCommandlet\n"
                "LogContentValidation: Display: Starting to validate 1 assets\n"
                "LogContentValidation: Error: failed\n")
        self.assertEqual(self.dv.parse_text(text)[0], 3)

    def test_review_second_start_after_completion_is_ambiguous(self):
        text = self.complete("LogContentValidation: Error: failed")
        text += "LogInit: Executing Class /Script/DataValidation.DataValidationCommandlet\n"
        self.assertEqual(self.dv.parse_text(text)[0], 3)

    def test_review_truncated_final_run_not_old_failure(self):
        text = self.complete("LogContentValidation: Error: failed")
        text += ("LogInit: Executing Class /Script/DataValidation.DataValidationCommandlet\n"
                 "LogContentValidation: Error: final run truncated\n")
        self.assertEqual(self.dv.parse_text(text)[0], 3)

    def test_review_multiple_complete_blocks_not_one_verdict(self):
        text = self.complete("LogContentValidation: Error: failed") * 2
        self.assertEqual(self.dv.parse_text(text)[0], 3)

    def test_review_summary_before_enumeration_is_contradictory(self):
        text = ("LogInit: Executing Class /Script/DataValidation.DataValidationCommandlet\n"
                "LogInit: Display: Success - 0 error(s), 0 warning(s)\n"
                "LogContentValidation: Display: Starting to validate 1 assets\n"
                "LogContentValidation: Error: failed\n"
                "Execution of commandlet took: 1.12 seconds\n")
        self.assertEqual(self.dv.parse_text(text)[0], 3)

    def test_review_error_outside_completed_block_is_not_its_failure(self):
        for text in ("LogContentValidation: Error: earlier failure\n" + self.complete(""),
                     self.complete("") + "LogContentValidation: Error: later failure\n"):
            with self.subTest(text=text):
                self.assertEqual(self.dv.parse_text(text)[0], 3)

    def test_windows_lexical_contract_only(self):
        cases = [
            (r"X:\_SCRATCH_AI\Fixture\a.uproject", True),
            (r"x:\_scratch_ai\Fixture\a.uproject", True),
            (r"X:\_SCRATCH_AI_NEIGHBOR\a.uproject", False),
            (r"X:\_SCRATCH_AI\..\live\a.uproject", False),
            (r"C:\live\a.uproject", False),
        ]
        with patch.object(self.dv.common, "SCRATCH", r"X:\_SCRATCH_AI"):
            for path, expected in cases:
                self.assertEqual(self.dv.windows_scratch_contract(path), expected)
        # Pure lexical tests cannot establish junction/symlink runtime safety on Windows.

    @staticmethod
    def complete(extra):
        return ("LogInit: Executing Class /Script/DataValidation.DataValidationCommandlet\n"
                "LogContentValidation: Display: Starting to validate 1 assets (0 associated objects such as actors)\n"
                + extra + "\nLogInit: Display: Success - 0 error(s), 0 warning(s)\n"
                "Execution of commandlet took: 1.12 seconds\n")

class RecordReviewRegressionTests(unittest.TestCase):
    """I3 synthetic record contracts; quoted messages are not nested records."""
    setUpClass = classmethod(ParserContractTests.setUpClass.__func__)
    complete = staticmethod(ParserContractTests.complete)
    prefix = "[2026.11.07-04.58.49:421][  0]"

    def test_i3_quotes_inside_warning_display_and_other_categories(self):
        for category in ("LogContentValidation", "LogTemp"):
            for severity in ("Warning", "Display"):
                for prefix in ("", self.prefix):
                    line = prefix + category + ': ' + severity + ': Example text: "LogContentValidation: Error: fake"'
                    with self.subTest(line=line):
                        self.assertEqual(self.dv.parse_text(self.complete(line))[0], 3)

    def test_i3_real_validation_error_and_fatal_records(self):
        for severity in ("Error", "Fatal"):
            for prefix in ("", self.prefix):
                line = prefix + "LogContentValidation: " + severity + ": actual failure"
                with self.subTest(line=line):
                    self.assertEqual(self.dv.parse_text(self.complete(line))[0], 1)

    def test_i3_other_error_category_cannot_be_disguised_by_message(self):
        for severity in ("Error", "Fatal"):
            line = 'LogTemp: ' + severity + ': Example "LogContentValidation: Error: fake"'
            with self.subTest(line=line):
                self.assertEqual(self.dv.parse_text(self.complete(line))[0], 3)

    def test_i3_other_error_quotes_inside_message_not_records(self):
        for severity in ("Warning", "Display"):
            line = 'LogContentValidation: ' + severity + ': Example "LogTemp: Error: fake"'
            with self.subTest(line=line):
                rc, reason = self.dv.parse_text(self.complete(line))
                self.assertEqual(rc, 3)
                self.assertIn("checked", reason)

    def test_i3_quoted_markers_cannot_complete_a_run(self):
        full = self.complete("LogContentValidation: Error: actual failure")
        for marker in full.splitlines():
            if marker.startswith(("LogInit: Executing", "LogContentValidation: Display: Starting", "LogInit: Display: Success")):
                for outer in ("LogTemp: Display: ", "LogContentValidation: Warning: "):
                    with self.subTest(marker=marker,outer=outer):
                        text = full.replace(marker, outer + 'Quoted: "' + marker + '"')
                        self.assertEqual(self.dv.parse_text(text)[0], 3)

    def test_i3_quoted_extra_markers_do_not_create_second_run(self):
        quoted = ('LogTemp: Display: Example "LogInit: Executing Class /Script/DataValidation.DataValidationCommandlet"\n'
                  'LogTemp: Warning: Example "LogContentValidation: Display: Starting to validate 1 assets"\n'
                  'LogTemp: Display: Example "LogInit: Display: Success - 0 error(s), 0 warning(s)"')
        text = self.complete(quoted + "\nLogContentValidation: Error: actual failure")
        self.assertEqual(self.dv.parse_text(text)[0], 1)

    def test_i3_all_known_prefixed_records_and_crlf(self):
        full = self.complete("LogContentValidation: Fatal: actual failure")
        text = "\r\n".join(self.prefix+line if line.startswith("Log") else line for line in full.splitlines()) + "\r\n"
        self.assertEqual(self.dv.parse_text(text)[0], 1)

    def test_i3_multiline_continuations_are_not_records(self):
        for line in ('  LogContentValidation: Error: indented quote',
                     'Trace: LogContentValidation: Error: not a record',
                     'LogTemp: Display: first line\n  LogContentValidation: Error: continuation'):
            with self.subTest(line=line):
                self.assertEqual(self.dv.parse_text(self.complete(line))[0], 3)
        # A genuine separate record at column zero IS an error, even after Display.
        self.assertEqual(self.dv.parse_text(self.complete('LogTemp: Display: first line\nLogContentValidation: Error: actual failure'))[0],1)

    def test_i3_unconfirmed_prefix_cannot_authenticate_record(self):
        for prefix in ("[fake][  0]", "[2026.11.07-04.58.49:421]", "2026-11-07 ", " arbitrary "):
            with self.subTest(prefix=prefix):
                self.assertEqual(self.dv.parse_text(self.complete(prefix+'LogContentValidation: Error: fake'))[0],3)

    def test_i3_prefixed_ordering_stays_fail_closed(self):
        text = self.complete("LogContentValidation: Error: actual failure")
        lines=text.splitlines()
        lines=lines[-2:] + lines[:-2]
        text="\n".join(self.prefix+line if line.startswith("Log") else line for line in lines)+"\n"
        self.assertEqual(self.dv.parse_text(text)[0],3)

class FreshnessTests(unittest.TestCase):
    setUpClass = classmethod(GateTests.setUpClass.__func__)
    setUp = GateTests.setUp
    call = GateTests.call

    def test_stale_log_not_assessed(self):
        def fake_run(command, **kwargs):
            path = Path(next(arg.split("=", 1)[1] for arg in command if arg.startswith("-abslog=")))
            path.write_text(ParserContractTests.complete(""), encoding="utf-8")
            os.utime(path, (1, 1))
            return subprocess.CompletedProcess(command, 0)
        with patch.object(self.dv.subprocess, "run", side_effect=fake_run):
            rc, out = self.call(self.args)
        self.assertEqual(rc, 3)
        self.assertIn("stale", out)

    def test_fresh_smoke_not_quality_pass(self):
        def fake_run(command, **kwargs):
            path = Path(next(arg.split("=", 1)[1] for arg in command if arg.startswith("-abslog=")))
            path.write_text(ParserContractTests.complete(""), encoding="utf-8")
            return subprocess.CompletedProcess(command, 0)
        with patch.object(self.dv.subprocess, "run", side_effect=fake_run):
            self.assertEqual(self.call(self.args)[0], 3)

    def test_log_names_unique(self):
        calls = []
        def fake_run(command, **kwargs):
            calls.append(next(arg for arg in command if arg.startswith("-abslog=")))
            return subprocess.CompletedProcess(command, 0)
        with patch.object(self.dv.subprocess, "run", side_effect=fake_run):
            self.call(self.args)
            self.call(self.args)
        self.assertNotEqual(calls[0], calls[1])

class ProcessContractTests(unittest.TestCase):
    """Real Linux subprocess tests use generated executable fixtures, NEVER UE."""
    setUpClass = classmethod(GateTests.setUpClass.__func__)
    setUp = GateTests.setUp
    call = GateTests.call

    def fake_engine(self, body):
        exe = self.engine / "Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
        exe.write_text("#!/usr/bin/env python3\n" + body, encoding="utf-8")
        exe.chmod(0o700)

    @unittest.skipUnless(os.name == "posix", "Linux generated executable contract")
    def test_actual_subprocess_exit_failure(self):
        self.fake_engine("raise SystemExit(9)\n")
        rc, out = self.call(self.args)
        self.assertEqual(rc, 3)
        self.assertIn("engine exit 9", out)

    @unittest.skipUnless(os.name == "posix", "Linux generated executable contract")
    def test_actual_timeout_reports_not_assessed(self):
        self.fake_engine("import time\ntime.sleep(30)\n")
        rc, out = self.call(self.args + ["--timeout", "0.1"])
        self.assertEqual(rc, 3)
        self.assertIn("timeout", out)

    def test_real_cli_dry_run(self):
        result = subprocess.run([sys.executable, str(TOOL)] + self.args + ["--dry-run"],
                                text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 0)
        self.assertIn("DRY RUN / NOT EXECUTED", result.stdout)
        self.assertFalse((self.root / "logs").exists())

    def test_command_arguments_preserve_spaces_without_shell(self):
        with patch.object(self.dv.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as mocked:
            self.call(self.args)
        command = mocked.call_args.args[0]
        self.assertEqual(command[1], str(self.project.resolve()))
        self.assertEqual(command.count("-run=DataValidation"), 1)
        self.assertNotIn("shell", mocked.call_args.kwargs)

    def test_yaml_tags_rejected(self):
        config = self.root / "project.yaml"
        config.write_text("engine:\n  path: !unsafe value\n", encoding="utf-8")
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                self.dv.engine_root(None, config)

    def test_windows_cli_path_is_not_posix_relative_filename(self):
        if os.name == "nt":
            self.skipTest("POSIX-only input rejection")
        self.assertEqual(self.call(["run", "--uproject", r"X:\_SCRATCH_AI\A.uproject"])[0], 2)

    def test_opt_in_profile_is_disabled_and_explicitly_pending(self):
        import json
        profile = json.loads((TOOL.parent / "fixtures/aaa_ue574/validator-profile.opt-in.json").read_text())
        self.assertFalse(profile["enabled"])
        self.assertEqual(profile["runtime_status"], "PENDING_UE_5_7_4_INTEGRATION")
        self.assertEqual({r["id"] for r in profile["rules"]},
                         {"naming", "missing_material", "missing_skeleton"})

if __name__ == "__main__":
    unittest.main(verbosity=2)
