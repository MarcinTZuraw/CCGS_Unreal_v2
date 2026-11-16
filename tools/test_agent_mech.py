#!/usr/bin/env python3
"""Tests for tools/agent_mech.py (temporary project roots; never touches the live project). Usage: python tools/test_agent_mech.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOOL = os.path.join(HERE, "agent_mech.py")
AGENTS = ("release-manager", "qa-lead", "qa-tester", "devops-engineer", "localization-lead", "performance-analyst", "security-engineer", "producer")


def wf(fp, text=""):
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


class Base(unittest.TestCase):
    def setUp(self):
        self.r = tempfile.mkdtemp(prefix="mech ")

    def tearDown(self):
        shutil.rmtree(self.r, ignore_errors=True)

    def w(self, rel, text=""):
        wf(os.path.join(self.r, *rel.split("/")), text)

    def run_j(self, *args):
        p = subprocess.run([sys.executable, TOOL, "--json", "--root", self.r] + list(args), capture_output=True)
        out = p.stdout.decode("utf-8")
        obj = json.loads(out)
        self.assertEqual(obj["code"], p.returncode)
        self.assertEqual(obj["ok"], p.returncode == 0)
        self.assertEqual(set(obj), {"ok", "code", "message", "data"})
        return p.returncode, obj

    def assertQuestions(self, obj):
        qs = obj["data"]["questions"]
        self.assertTrue(qs)
        for x in qs:
            self.assertEqual(set(x), {"section", "check", "question", "why"})


class Route(Base):
    def test_every_agent_has_a_route_and_its_scripts_exist(self):
        for ag in AGENTS:
            rc, o = self.run_j("route", "--agent", ag)
            self.assertEqual(rc, 0, ag)
            self.assertTrue(o["data"]["agent_decides"])
            for cmd in o["data"]["first"]:
                parts = cmd.split()
                script = parts[1]
                self.assertTrue(os.path.isfile(os.path.join(ROOT, *script.split("/"))), (ag, script))

    def test_unknown_agent_is_exit_2_and_agent_files_point_here(self):
        self.assertEqual(self.run_j("route", "--agent", "nobody")[0], 2)
        for ag in AGENTS:
            with open(os.path.join(ROOT, ".claude", "agents", ag + ".md"), encoding="utf-8") as f:
                t = f.read()
            self.assertIn("<!-- mech-scripts:start -->", t, ag)
            self.assertIn("## Level and role", t, ag)
            self.assertIn("invent", t, ag)


class Release(Base):
    def test_version_from_version_file_and_bump(self):
        self.w("VERSION", "1.2.0\n")
        rc, o = self.run_j("release-version", "--bump", "minor", "--build", "7")
        self.assertEqual(rc, 0)
        self.assertEqual((o["data"]["next"], o["data"]["internal"], o["data"]["source"]), ("1.3.0", "1.3.0.7", "VERSION"))

    def test_ini_project_version_wins_and_reuse_refused(self):
        self.w("VERSION", "9.9.9\n")
        self.w("Config/DefaultGame.ini", "[/Script/EngineSettings.GeneralProjectSettings]\nProjectVersion=1.0.0.4\n")
        self.w("CHANGELOG.md", "# Changelog\n\n## [1.0.1] - 2026-01-02\n\n## [1.0.0]\n")
        rc, o = self.run_j("release-version", "--bump", "patch")
        self.assertEqual(rc, 1)
        self.assertEqual(o["data"]["reason"], "version_reused")
        self.assertEqual(o["data"]["build"], 4)

    def test_missing_version_is_exit_3_with_questions_and_bad_version_exit_2(self):
        rc, o = self.run_j("release-version")
        self.assertEqual(rc, 3)
        self.assertQuestions(o)
        self.w("VERSION", "one\n")
        self.assertEqual(self.run_j("release-version")[0], 2)
        self.w("VERSION", "1.0.0\n")
        self.assertEqual(self.run_j("release-version", "--bump", "huge")[0], 2)

    def test_changelog_entry(self):
        self.assertEqual(self.run_j("release-changelog", "--version", "1.0.0")[0], 3)
        self.w("CHANGELOG.md", "# Changelog\n## [Unreleased]\n## [1.0.0] - 2026-01-01\n")
        rc, o = self.run_j("release-changelog", "--version", "1.0.0")
        self.assertEqual(rc, 0)
        self.assertTrue(o["data"]["unreleased_section"])
        self.assertEqual(self.run_j("release-changelog", "--version", "1.1.0")[0], 1)
        self.assertEqual(self.run_j("release-changelog")[0], 3)

    def test_checklist_and_schedule(self):
        rc, o = self.run_j("release-checklist", "--version", "1.0.0", "--launch", "2026-12-01", "--cert-days", "10", "--today", "2026-11-01")
        self.assertEqual(rc, 0)
        self.assertEqual(o["data"]["pipeline"], ["Build", "Test", "Cert", "Submit", "Verify", "Launch"])
        self.assertEqual(len(o["data"]["release_day"]), 11)
        s = o["data"]["schedule"]
        self.assertEqual((s["latest_first_submission"], s["buffer_days"], s["rejection_consumes_buffer"]), ("2026-11-11", 10, False))
        rc, o = self.run_j("release-checklist", "--version", "1.0.0", "--launch", "2026-11-10", "--cert-days", "10", "--today", "2026-11-01")
        self.assertTrue(o["data"]["schedule"]["rejection_consumes_buffer"])
        self.assertEqual(self.run_j("release-checklist", "--version", "1.0.0", "--launch", "2026-11-10")[0], 3)
        self.assertEqual(self.run_j("release-checklist")[0], 3)
        self.assertEqual(self.run_j("release-checklist", "--version", "1", "--launch", "x", "--cert-days", "2")[0], 2)

    def test_rollback_target(self):
        self.w("CHANGELOG.md", "## [1.1.0]\n## [1.0.0]\n")
        rc, o = self.run_j("release-rollback", "--version", "1.1.0")
        self.assertEqual(rc, 0)
        self.assertEqual(o["data"]["rollback_target"], "1.0.0")
        self.assertIn("v1.1.0", o["data"]["hotfix_steps"][0])
        self.assertEqual(len(o["data"]["hotfix_steps"]), 6)
        rc, o = self.run_j("release-rollback", "--version", "1.0.0")
        self.assertEqual(rc, 3)
        self.assertQuestions(o)
        self.assertEqual(self.run_j("release-rollback", "--version", "1.0.0", "--previous", "0.9.0")[0], 0)


class QaGate(Base):
    def gate(self, *extra):
        rc, o = self.run_j("qa-gate", *extra)
        return rc, {r["type"]: r for r in o["data"].get("types", [])}, o

    def test_unset_level_is_exit_3(self):
        self.w("project.yaml", "name: X\n")
        rc, _, o = self.gate()
        self.assertEqual(rc, 3)
        self.assertQuestions(o)

    def test_minimal_via_rigor_waives_tests_not_screenshots(self):
        self.w("project.yaml", "modes:\n  rigor: minimal\n")
        rc, t, o = self.gate()
        self.assertEqual(rc, 0)
        self.assertEqual(o["data"]["qa_level_source"], "modes.rigor")
        self.assertEqual((t["logic"]["gate"], t["integration"]["gate"], t["visual"]["gate"], t["ui"]["gate"], t["config"]["gate"]),
                         ("WAIVED", "WAIVED", "BLOCKING", "BLOCKING", "WAIVED"))

    def test_standard_defaults_and_strict_overrides_local_first(self):
        self.w("project.yaml", "modes:\n  rigor: minimal\nqa:\n  level: full   # comment\ntesting:\n  strict:\n    logic: false\n")
        self.w("project.local.yaml", "testing:\n  strict:\n    logic: true\n    ui: false\n")
        rc, t, o = self.gate()
        self.assertEqual(o["data"]["qa_level"], "full")
        self.assertEqual((t["logic"]["gate"], t["logic"]["strict_source"]), ("BLOCKING", "project.local.yaml"))
        self.assertEqual(t["ui"]["gate"], "ADVISORY")
        self.assertEqual(t["config"]["gate"], "ADVISORY")
        rc, t, o = self.gate("--smoke", "--type", "config")
        self.assertEqual(list(t), ["config"])
        self.assertEqual(t["config"]["gate"], "BLOCKING")

    def test_legacy_bool_and_bad_values(self):
        self.w("project.yaml", "qa:\n  level: standard\ntesting:\n  strict: false\n")
        rc, t, o = self.gate()
        self.assertEqual(t["logic"]["gate"], "ADVISORY")
        self.assertEqual(t["config"]["gate"], "ADVISORY")
        self.w("project.yaml", "qa:\n  level: huge\n")
        self.assertEqual(self.gate()[0], 2)
        self.w("project.yaml", "qa:\n  level: standard\n")
        self.assertEqual(self.gate("--type", "audio")[0], 2)


class QaTester(Base):
    def test_next_bug_id(self):
        rc, o = self.run_j("bug-next-id")
        self.assertEqual(o["data"]["next"], "BUG-0001")
        self.w("production/qa/bugs/BUG-0009.md", "x")
        self.w("production/qa/bugs/BUG-0012.md", "x")
        self.w("production/qa/bugs/notes.md", "x")
        rc, o = self.run_j("bug-next-id")
        self.assertEqual((rc, o["data"]["next"], o["data"]["existing"]), (0, "BUG-0013", 2))

    def test_regression_checklist(self):
        self.w("production/qa/bugs/BUG-0003.md", "# BUG-0003\n**Title**: Save lost\n**Severity**: S1-Critical\n**Status**: Open\n- **System**: save-system\n")
        rc, o = self.run_j("regression-checklist", "--bug", "BUG-0003", "--date", "2026-10-22")
        self.assertEqual(rc, 0)
        self.assertEqual(o["data"]["label"], "Regression: BUG-0003 - save-system - 2026-10-22")
        self.assertEqual(len(o["data"]["items"]), 3)
        self.w("production/qa/bugs/BUG-0004.md", "**Title**: x\n- **System**: [system]\n")
        rc, o = self.run_j("regression-checklist", "--bug", "BUG-0004")
        self.assertEqual(rc, 3)
        self.assertQuestions(o)
        self.assertEqual(self.run_j("regression-checklist", "--bug", "BUG-0999")[0], 2)
        self.assertEqual(self.run_j("regression-checklist", "--bug", "nope")[0], 2)


class Ci(Base):
    """ci-check accepts local tests; a GitHub workflow is neither required nor sufficient (local-only-vcs)."""
    def test_no_local_tests_is_exit_3(self):
        rc, o = self.run_j("ci-check")
        self.assertEqual(rc, 3)
        self.assertQuestions(o)

    def test_workflow_alone_is_not_enough(self):
        self.w(".github/workflows/ci.yml", "on:\n  push:\njobs:\n  a:\n    steps:\n      - run: make test\n")
        rc, o = self.run_j("ci-check")
        self.assertEqual(rc, 3)
        self.assertEqual(o["data"]["ci_yml"], "present, unused by owner decision")

    def test_local_unittest_ok(self):
        self.w("tools/test_x.py", "import unittest\n")
        rc, o = self.run_j("ci-check")
        self.assertEqual(rc, 0, o)
        self.assertEqual(o["data"]["mode"], "local")
        self.assertFalse(o["data"]["workflow_required"])
        self.assertIn("unittest discover -s tools", o["data"]["test_command"])
        self.assertEqual(o["data"]["test_files"], ["tools/test_x.py"])
        self.assertEqual(o["data"]["ci_yml"], "absent")

    def test_commands_test_wins(self):
        self.w("project.yaml", "commands:\n  test: run-local-tests.bat\n")
        rc, o = self.run_j("ci-check")
        self.assertEqual(rc, 0, o)
        self.assertEqual(o["data"]["test_command"], "run-local-tests.bat")

    def test_kit_local_tests_ok_ci_yml_unused(self):
        p = subprocess.run([sys.executable, TOOL, "--json", "--root", ROOT, "ci-check"], capture_output=True)
        o = json.loads(p.stdout.decode("utf-8"))
        self.assertEqual(p.returncode, 0, o)
        self.assertGreater(o["data"]["test_file_count"], 10)
        self.assertEqual(o["data"]["ci_yml"], "present, unused by owner decision")


class Loc(Base):
    def test_missing_dir_and_base_are_questions(self):
        rc, o = self.run_j("loc-check")
        self.assertEqual(rc, 3)
        self.assertQuestions(o)
        self.w("loc/en/ui_menu.json", '{"menu": {"start": "Start"}}')
        rc, o = self.run_j("loc-check", "--dir", "loc")
        self.assertEqual(rc, 3)
        self.assertEqual(o["data"]["locales"], ["en"])
        self.assertEqual(self.run_j("loc-check", "--dir", "loc", "--base", "fr")[0], 2)
        self.assertEqual(self.run_j("loc-check", "--dir", "nothere", "--base", "en")[0], 2)

    def test_locale_issues(self):
        self.w("loc/en/ui_menu.json", '{"menu": {"start": "Start", "count": "{n, plural, one {# item} other {# items}}"}, "BadKey": "x"}')
        self.w("loc/pl/ui_menu.json", '{"menu": {"start": "", "count": "{n, plural, one {# rzecz} few {# rzeczy}}"}, "BadKey": "BadKey", "extra": "e"}')
        rc, o = self.run_j("loc-check", "--dir", "loc", "--base", "en")
        self.assertEqual(rc, 1)
        kinds = {(i["locale"], i["issue"]) for i in o["data"]["issues"]}
        for k in (("en", "key_not_dot_notation"), ("pl", "empty"), ("pl", "plural_without_other"), ("pl", "value_is_key"), ("pl", "extra")):
            self.assertIn(k, kinds)

    def test_clean_tables_and_po_and_flat_files(self):
        self.w("loc/strings-en.json", '{"menu.start": "Start"}')
        self.w("loc/strings-de.json", '{"menu.start": "Los"}')
        self.assertEqual(self.run_j("loc-check", "--dir", "loc", "--base", "en")[0], 0)
        po_en = 'msgid ""\nmsgstr ""\n\nmsgctxt "menu.start"\nmsgid "Start"\nmsgstr "Start"\n'
        po_fr = 'msgid ""\nmsgstr ""\n\nmsgctxt "menu.start"\nmsgid "Start"\nmsgstr ""\n'
        self.w("Content/Localization/Game/en/Game.po", po_en)
        self.w("Content/Localization/Game/fr/Game.po", po_fr)
        rc, o = self.run_j("loc-check", "--dir", "Content/Localization", "--base", "en")
        self.assertEqual(rc, 1)
        self.assertEqual(o["data"]["locales"]["fr"]["empty"], ["Game:menu.start"])

    def test_extract(self):
        rc, o = self.run_j("loc-extract")
        self.assertEqual(rc, 3)
        self.w("Source/Game/Private/Menu.cpp", '#define LOCTEXT_NAMESPACE "Menu"\nFText A = LOCTEXT("Start", "Start game");\n'
               'FText B = LOCTEXT("Start", "Begin");\n#undef LOCTEXT_NAMESPACE\nFText C = NSLOCTEXT("Hud", "Hp", "Health");\n'
               'FText D = FText::FromString(TEXT("Raw text"));\n// FText E = FText::FromString(TEXT("commented"));\n')
        rc, o = self.run_j("loc-extract")
        self.assertEqual(rc, 0)
        self.assertEqual(o["data"]["count"], 3)
        self.assertEqual(len(o["data"]["key_conflicts"]), 1)
        self.assertEqual([h["text"] for h in o["data"]["hardcoded_candidates"]], ["Raw text"])


class Perf(Base):
    def test_compare_against_budgets(self):
        self.assertEqual(self.run_j("perf-compare")[0], 3)
        self.w("project.yaml", "performance:\n  target_framerate: 60\n  frame_budget_ms: 16.6\n  draw_call_limit: 2000\n  memory_ceiling_mb: 4096\n")
        self.w("m.json", '{"build": "b2", "fps": 62, "frame_ms": 16.1, "draw_calls": 1800, "memory_mb": 3000}')
        self.w("prev.json", '{"fps": 65, "frame_ms": 15.0, "draw_calls": 1800, "memory_mb": 3100}')
        rc, o = self.run_j("perf-compare", "--metrics", "m.json", "--previous", "prev.json")
        self.assertEqual(rc, 0, o)
        self.assertEqual(o["data"]["enforce"], "warn")
        self.assertEqual(o["data"]["regressed"], 2)
        self.w("m.json", '{"fps": 50, "frame_ms": 20, "draw_calls": 1800, "memory_mb": 3000}')
        rc, o = self.run_j("perf-compare", "--metrics", "m.json")
        self.assertEqual((rc, o["data"]["over"]), (1, 2))

    def test_unset_budget_is_not_assessed_never_a_pass(self):
        self.w("project.yaml", "performance:\n  target_framerate: 60\n")
        self.w("project.local.yaml", "performance:\n  enforce: block\n")
        self.w("m.json", '{"fps": 60}')
        rc, o = self.run_j("perf-compare", "--metrics", "m.json")
        self.assertEqual(rc, 3)
        self.assertQuestions(o)
        self.assertEqual(o["data"]["enforce"], "block")
        self.assertEqual([r["status"] for r in o["data"]["rows"]], ["OK", "NOT_ASSESSED", "NOT_ASSESSED", "NOT_ASSESSED"])
        self.w("m.json", '{"fps": "fast"}')
        self.assertEqual(self.run_j("perf-compare", "--metrics", "m.json")[0], 2)
        self.assertEqual(self.run_j("perf-compare", "--metrics", "none.json")[0], 2)


class ThirdParty(Base):
    def test_wraps_third_party_check(self):
        self.assertEqual(self.run_j("third-party")[0], 0)
        self.w("Plugins/FooKit/FooKit.uplugin", "{}")
        rc, o = self.run_j("third-party")
        self.assertEqual(rc, 1)
        self.assertEqual(o["data"]["count"], 2)

    def test_plain_output_without_json(self):
        p = subprocess.run([sys.executable, TOOL, "route", "--agent", "producer", "--root", self.r], capture_output=True)
        self.assertEqual(p.returncode, 0)
        self.assertIn("project-state.sh", p.stdout.decode("utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
