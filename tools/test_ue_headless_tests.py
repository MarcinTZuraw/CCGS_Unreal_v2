"""Unit tests for .claude/skills/ue-headless-tests/scripts/run_tests.py (parser, verdict, SDK check, commands).

No engine is started; fixtures live in .claude/skills/ue-headless-tests/tests/fixtures.
"""
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".claude/skills/ue-headless-tests"
FIX = SKILL / "tests/fixtures"
spec = importlib.util.spec_from_file_location("run_tests", SKILL / "scripts/run_tests.py")
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)


def case(name, exit_code=0, timed_out=False):
    d = FIX / name
    log = (d / "editor_log.txt").read_text(encoding="utf-8")
    return rt.decide(rt.parse_report(d / "report"), log, exit_code, timed_out)


class Verdicts(unittest.TestCase):
    def test_pass_needs_a_passed_test(self):
        v, total, passed, failed, _ = case("pass")
        self.assertEqual((v, total, passed, failed), ("PASS", 2, 2, []))

    def test_fail_lists_name_and_first_error(self):
        v, total, passed, failed, _ = case("fail")
        self.assertEqual(v, "FAIL")
        self.assertEqual(failed, [dict(path="Project.Feature.B", first_error="Expected 3 but was 2")])

    def test_error_entry_on_success_state_is_fail(self):
        self.assertEqual(case("error_entry")[0], "FAIL")

    def test_crash_marker_wins(self):
        v, *_rest, reason = case("crash", exit_code=0)
        self.assertEqual(v, "CRASH")
        self.assertIn("Critical error", reason)

    def test_timeout(self):
        self.assertEqual(case("pass", exit_code=None, timed_out=True)[0], "TIMEOUT")

    def test_no_tests(self):
        self.assertEqual(case("no_tests")[0], "NO_TESTS")

    def test_all_skipped_is_no_tests_not_pass(self):
        self.assertEqual(case("all_skipped")[0], "NO_TESTS")

    def test_log_fallback(self):
        self.assertEqual(case("log_only")[0], "FAIL")
        self.assertEqual(case("log_only_pass")[:3], ("PASS", 1, 1))

    def test_cut_off_run_is_not_pass(self):
        self.assertEqual(case("cut_off")[0], "FAIL")
        self.assertEqual(case("in_process")[0], "FAIL")

    def test_nonzero_exit_blocks_pass(self):
        self.assertEqual(case("pass", exit_code=3)[0], "FAIL")

    def test_report_not_process_exit_alone(self):
        """A green index.json is required; exit 0 without tests is not PASS (ue_run.py test uses this JSON)."""
        v, total, passed, failed, _ = case("pass", exit_code=0)
        self.assertEqual(v, "PASS")
        self.assertEqual(passed, 2)
        self.assertEqual(case("no_tests", exit_code=0)[0], "NO_TESTS")


class GauntletModes(unittest.TestCase):
    def test_boot_pass_and_fail(self):
        self.assertEqual(rt.decide(None, "LogInit: Display: ok\n", 0, False, "boot")[0], "PASS")
        self.assertEqual(rt.decide(None, "", 1, False, "boot")[0], "FAIL")
        self.assertEqual(rt.decide(None, "=== Critical error: ===\n", 0, False, "boot")[0], "CRASH")

    def test_resumed_crash_stays_crash_by_default(self):
        self.assertEqual(case("resumed_crash")[0], "CRASH")

    def test_resumed_crash_opt_in_reports_resume(self):
        d = FIX / "resumed_crash"
        v, total, passed, failed, reason = rt.decide(rt.parse_report(d / "report"), (d / "editor_log.txt").read_text(encoding="utf-8"), 0, False, "gauntlet", True)
        self.assertEqual(v, "PASS")
        self.assertIn("resumed", reason)
        self.assertEqual(rt.resumes((d / "editor_log.txt").read_text(encoding="utf-8")), 1)

    def test_boot_command(self):
        cmd = rt.gauntlet_cmd("E", "P.uproject", "", "out", "boot")
        self.assertIn("-test=UE.EditorBootTest", cmd)
        self.assertIn("-build=editor", cmd)
        self.assertFalse(any(c.startswith("-runtest") for c in cmd))

    def test_target_command_with_resume_and_platform(self):
        cmd = rt.gauntlet_cmd("E", "P.uproject", "Project", "out", "target", "/work/build/Win64", "Win64", None, True)
        for x in ("-test=UE.TargetAutomation", "-build=/work/build/Win64", "-platform=Win64", "-runtest=Project", "-ResumeOnCriticalFailure"):
            self.assertIn(x, cmd)

    def test_custom_gauntlet_test(self):
        cmd = rt.gauntlet_cmd("E", "P.uproject", "Project", "out", "gauntlet", test="MyTest(foo,bar='x')")
        self.assertIn("-test=MyTest(foo,bar='x')", cmd)


class Environment(unittest.TestCase):
    def test_sdk_incomplete_newer_version_does_not_count(self):
        with tempfile.TemporaryDirectory() as kits:
            for v, full in (("10.0.19041.0", True), ("10.0.26100.0", False)):
                for f in rt.SDK_FILES:
                    if not full and "ucrt" in f:
                        continue
                    p = Path(kits) / f.format(v=v)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text("")
            s = rt.windows_sdk_status(FIX / "sdk", kits)
        self.assertEqual(s["required"], "10.0.22621.0")
        self.assertEqual(s["complete"], ["10.0.19041.0"])
        self.assertEqual(s["incomplete"], ["10.0.26100.0"])
        self.assertFalse(s["meets_required"])

    def test_rules_error_pattern_names_duplicates(self):
        text = (FIX / "build_ruleserror_log.txt").read_text(encoding="utf-8")
        self.assertTrue(rt.RULES_ERROR_RE.search(text))
        self.assertEqual(sorted(set(rt.RULES_DUP_RE.findall(text))), ["AIToolKit", "EmergenceCore"])
        self.assertFalse(rt.SDK_BLOCK_RE.search(text))

    def run_failed_build(self, log_text, sdk):
        """one_engine() with a failing Build.bat whose build.log is log_text; sdk = windows_sdk_status() result."""
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            root, proj = Path(d) / "UE", Path(d) / "P"
            (root / "Engine" / "Build").mkdir(parents=True)
            (root / "Engine" / "Build" / "Build.version").write_text(
                '{"MajorVersion": 5, "MinorVersion": 7, "PatchVersion": 4}', encoding="utf-8")
            proj.mkdir()
            up = proj / "P.uproject"
            up.write_text('{"FileVersion": 3, "EngineAssociation": "5.7", "Modules": [{"Name": "P"}]}', encoding="utf-8")

            def fake_run(cmd, log_path, timeout):
                Path(log_path).write_text(log_text, encoding="utf-8")
                return 6, False
            import argparse
            a = argparse.Namespace(mode="automation", filter=None, uproject=str(up), engine="5.7",
                                   config=str(Path(d) / "project.yaml"), no_build=False, timeout=60, render=False,
                                   build=None, platform=None, device=None, resume_on_crash=False,
                                   accept_resumed_crash=False, gauntlet_test=None)
            with mock.patch.object(rt, "run", side_effect=fake_run), \
                    mock.patch.object(rt, "windows_sdk_status", return_value=sdk), \
                    mock.patch.dict(rt.os.environ, {"UE_ROOT_5_7": str(root)}):
                return rt.one_engine("5.7", a)

    def test_failed_build_verdicts(self):
        old_sdk = {"required": "10.0.22621.0", "complete": ["10.0.19041.0"], "incomplete": ["10.0.26100.0"], "meets_required": False}
        rules = self.run_failed_build((FIX / "build_ruleserror_log.txt").read_text(encoding="utf-8"), old_sdk)
        self.assertEqual(rules["verdict"], "FAIL")
        self.assertTrue(rules["reason"].startswith("UBT RulesError"), rules["reason"])
        compile_err = self.run_failed_build("Foo.cpp(3): error C2065: 'x': undeclared identifier\nResult: Failed (OtherCompilationError)\n", old_sdk)
        self.assertEqual(compile_err["verdict"], "FAIL")  # an older complete SDK alone never blocks
        sdk = self.run_failed_build((FIX / "build_sdk_error_log.txt").read_text(encoding="utf-8"), old_sdk)
        self.assertEqual(sdk["verdict"], "ENV_BLOCKED")

    def test_sdk_build_error_pattern(self):
        self.assertTrue(rt.SDK_BLOCK_RE.search((FIX / "build_sdk_error_log.txt").read_text(encoding="utf-8")))

    def test_run_timeout_kills(self):
        with tempfile.TemporaryDirectory() as d:
            code, to = rt.run([sys.executable, "-c", "import time; time.sleep(30)"], os.path.join(d, "x.log"), 1)
        self.assertTrue(to)
        self.assertIsNone(code)


class Commands(unittest.TestCase):
    def test_automation_uses_testexit_not_quit(self):
        cmd = rt.automation_cmd("E", "P.uproject", "Project", "out", False, "5.8")
        self.assertIn("-ExecCmds=Automation RunTests Project", cmd)
        self.assertIn("-TestExit=Automation Test Queue Empty", cmd)
        self.assertFalse(any("Quit" in c for c in cmd))
        self.assertIn("-RenderOffScreen", cmd)
        self.assertIn("-muteaudio", cmd)
        self.assertNotIn("-nullrhi", cmd)

    def test_57_defaults_to_render_offscreen(self):
        cmd = rt.automation_cmd("E", "P.uproject", "Project", "out", False, "5.7")
        self.assertIn("-RenderOffScreen", cmd)
        self.assertNotIn("-nullrhi", cmd)

    def test_gauntlet_command(self):
        cmd = rt.gauntlet_cmd("E", "P.uproject", "Project", "out")
        self.assertEqual(sorted(cmd[1:6]), sorted(["RunUnreal", "-project=P.uproject", "-build=editor", "-test=UE.EditorAutomation", "-runtest=Project"]))

    def test_local_yaml_project_paths(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = Path(d) / "project.yaml"
            cfg.write_text('engine:\n  version: "5.8"\n')
            (Path(d) / "project.local.yaml").write_text("engine:\n  project_5_7: '/work/a/A57.uproject'\n  project_5_8: '/work/b/B58.uproject'  # note\n")
            self.assertEqual(rt._local_value(cfg, "project_5_7"), "/work/a/A57.uproject")
            self.assertEqual(rt._local_value(cfg, "project_5_8"), "/work/b/B58.uproject")


if __name__ == "__main__":
    unittest.main()
