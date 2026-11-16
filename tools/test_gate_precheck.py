#!/usr/bin/env python3
"""Tests for tools/gate_precheck.py (scripted evidence for steps and phase gates). Temp sandboxes only.
Usage: python tools/test_gate_precheck.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
GP = os.path.join(HERE, "gate_precheck.py")
STEP = os.path.join(HERE, "step.py")
TC = os.path.join(HERE, "toolchain.py")
LOCKS = os.path.join(HERE, "locks.py")
GDD_SCRIPT = os.path.join(KIT, ".claude", "scripts", "gdd-structure-check.sh")
BASH = shutil.which("bash")
if os.name == "nt" and os.path.isfile(r"C:\Program Files\Git\bin\bash.exe"):
    BASH = r"C:\Program Files\Git\bin\bash.exe"
AGENTS = ["producer", "qa-lead", "gameplay-programmer", "technical-artist"]
AG = "gameplay-programmer"
SECTIONS = ["Overview", "Player Fantasy", "Detailed Rules", "Formulas", "Edge Cases", "Dependencies", "Tuning Knobs", "Acceptance Criteria"]


def rf(p, mode="r"):
    with open(p, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f:
        return f.read()


def run(script, *args, env=None):
    e = dict(os.environ)
    e.pop("CCGS_AGENT", None)
    e.update(env or {})
    p = subprocess.run([sys.executable, script] + list(args), capture_output=True, env=e)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def snapshot(root):
    out = {}
    for d, ds, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, root)] = rf(p, "rb")
    return out


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="gate-test-")
        os.makedirs(os.path.join(self.root, ".claude", "agents"))
        for a in AGENTS:
            self.w(".claude/agents/%s.md" % a, "---\nname: %s\ndescription: \"t\"\n---\nx\n" % a)
        for d in ("gaps", "journal"):
            os.makedirs(os.path.join(self.root, "production", d))
        os.makedirs(os.path.join(self.root, "production", "team"))
        # Fresh template registry, not the shipped one: the shipped registry carries owner
        # assignments (modeling/concept-art = Blender 5.2) that these tests must not depend on.
        run(TC, "--root", self.root, "init")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def w(self, rel, text="line one\nline two\n", binary=False):
        fp = os.path.join(self.root, *rel.split("/"))
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        with open(fp, "wb") as f:
            f.write(text if binary else text.encode("utf-8"))
        return fp

    def gp(self, *args, **kw):
        return run(GP, "--root", self.root, *args, **kw)

    def js(self, *args, **kw):
        rc, out, err = self.gp(*args, "--json", **kw)
        try:
            d = json.loads(out)
        except ValueError:
            self.fail("stdout is not one JSON object: %r (stderr %r)" % (out, err))
        self.assertEqual(sorted(d), ["code", "data", "message", "ok"])
        self.assertEqual(d["code"], rc)
        self.assertEqual(d["ok"], rc == 0)
        return rc, d

    def checks(self, d):
        return {c["id"]: c for c in d["data"]["checks"]}

    def gdd(self, name="combat", sections=SECTIONS, head="## ", extra=""):
        body = "# %s\n\n" % name + "".join("%s%s\ntext\n\n" % (head, s) for s in sections) + extra
        return self.w("design/gdd/%s.md" % name, body)


class TestEnvelopeAndArguments(Base):
    def test_list_phases(self):
        rc, d = self.js("list")
        self.assertEqual(rc, 0)
        self.assertEqual(sorted(d["data"]["phases"]), sorted(["systems-design", "technical-setup", "pre-production", "production", "polish", "release"]))

    def test_unknown_phase_and_profile_are_exit_2(self):
        self.assertEqual(self.js("phase", "alpha")[0], 2)
        self.assertEqual(self.js("phase", "production", "--profile", "ultra")[0], 2)
        self.assertEqual(self.js("gdd", "x.md", "--profile", "ultra")[0], 2)

    def test_argparse_error_is_json_exit_2(self):
        rc, out, _ = self.gp("phase", "--json")
        self.assertEqual(rc, 2)
        self.assertEqual(json.loads(out)["code"], 2)

    def test_step_needs_agent_and_valid_names(self):
        self.assertEqual(self.js("step")[0], 2)
        self.assertEqual(self.js("step", "--agent", "Bad Agent")[0], 2)
        self.assertEqual(self.js("step", "--agent", AG, "--category", "nonsense")[0], 2)
        self.assertEqual(self.js("step", "--agent", AG, "--paths", "../x")[0], 2)
        self.assertEqual(self.js("step", "--agent", AG, "--checkpoint", "../x")[0], 2)

    def test_help(self):
        self.assertEqual(run(GP, "--help")[0], 0)

    def test_text_mode_renders_a_table_and_uses_stderr_when_refused(self):
        rc, out, err = self.gp("phase", "systems-design")
        self.assertEqual((rc, out), (1, ""))
        self.assertIn("[FAIL", err)
        self.assertIn("concept-doc", err)

    def test_read_only_and_deterministic(self):
        self.w("design/gdd/game-concept.md", "# c\n## Pillars\ntext\n")
        before = snapshot(self.root)
        rc1, out1, _ = self.gp("phase", "systems-design", "--json")
        rc2, out2, _ = self.gp("phase", "systems-design", "--json")
        self.assertEqual((rc1, out1), (rc2, out2))
        self.assertEqual(snapshot(self.root), before)


class TestGddSections(Base):
    def test_full_profile_requires_all_eight(self):
        self.gdd("combat")
        self.gdd("loot", [s for s in SECTIONS if s != "Player Fantasy"])
        rc, d = self.js("gdd", "design/gdd/combat.md,design/gdd/loot.md", "--profile", "full")
        c = self.checks(d)
        self.assertEqual(rc, 1)
        self.assertEqual(c["gdd:design/gdd/combat.md"]["status"], "PASS")
        self.assertEqual(c["gdd:design/gdd/loot.md"]["status"], "FAIL")
        self.assertEqual(c["gdd:design/gdd/loot.md"]["required_missing"], ["Player Fantasy"])

    def test_standard_profile_accepts_missing_player_fantasy_and_tuning_knobs(self):
        self.gdd("loot", ["Overview", "Detailed Rules", "Edge Cases", "Dependencies", "Acceptance Criteria", "Formulas"])
        rc, d = self.js("gdd", "design/gdd/loot.md", "--profile", "standard")
        c = self.checks(d)["gdd:design/gdd/loot.md"]
        self.assertEqual((rc, c["status"]), (0, "PASS"))
        self.assertEqual(c["advisory_absent"], ["Player Fantasy", "Tuning Knobs"])

    def test_standard_notes_formulas_but_does_not_decide(self):
        self.gdd("loot", ["Overview", "Detailed Rules", "Edge Cases", "Dependencies", "Acceptance Criteria"])
        rc, d = self.js("gdd", "design/gdd/loot.md", "--profile", "standard")
        self.assertEqual(rc, 0)
        self.assertIn("Formulas absent", self.checks(d)["gdd:design/gdd/loot.md"]["message"])

    def test_minimal_profile_checks_existence_only(self):
        self.w("design/gdd/a.md", "# nothing\n")
        rc, d = self.js("gdd", "design/gdd/a.md", "--profile", "minimal")
        self.assertEqual(rc, 0)
        self.assertEqual(self.js("gdd", "design/gdd/missing.md", "--profile", "minimal")[0], 1)

    def test_heading_rules_match_the_shell_script(self):
        self.w("design/gdd/h.md", "## 1. Overview\n### 2) Player Fantasy\n##\tDetailed Design\n## Formulas and Curves\n##Edge Cases\n## edge cases\n# Dependencies\n## Tuning knobs\n```\n## Acceptance Criteria\n```\n")
        rc, d = self.js("gdd", "design/gdd/h.md", "--profile", "full")
        c = self.checks(d)["gdd:design/gdd/h.md"]
        self.assertEqual(c["present"], ["Overview", "Player Fantasy", "Detailed Rules", "Formulas", "Edge Cases", "Tuning Knobs", "Acceptance Criteria"])
        self.assertEqual(c["absent"], ["Dependencies"])

    def test_crlf_and_polish_headings(self):
        self.w("design/gdd/crlf.md", "## Overview\r\ntekst zażółć\r\n## Detailed Rules\r\n", binary=False)
        rc, d = self.js("gdd", "design/gdd/crlf.md", "--profile", "minimal")
        self.assertEqual(self.checks(d)["gdd:design/gdd/crlf.md"]["present"], ["Overview", "Detailed Rules"])

    @unittest.skipUnless(BASH and os.path.isfile(GDD_SCRIPT), "bash or gdd-structure-check.sh not available")
    def test_parity_with_gdd_structure_check_sh(self):
        os.makedirs(os.path.join(self.root, ".claude", "scripts"))
        shutil.copy(GDD_SCRIPT, os.path.join(self.root, ".claude", "scripts", "gdd-structure-check.sh"))
        fixtures = {"a": SECTIONS, "b": SECTIONS[:3], "c": ["Overview", "Edge Cases"], "d": []}
        for name, secs in fixtures.items():
            self.gdd(name, secs)
        self.w("design/gdd/numbered.md", "## 1. Overview\n### 2) Dependencies\n##\tTuning Knobs\n##Formulas\n## Detailed Design\n")
        for name in list(fixtures) + ["numbered"]:
            r = subprocess.run([BASH, os.path.join(self.root, ".claude", "scripts", "gdd-structure-check.sh"), "design/gdd/%s.md" % name], capture_output=True, cwd=self.root)
            lines = r.stdout.decode("utf-8").splitlines()
            present = [x for x in lines if " PRESENT:" in x][0].split("PRESENT:")[1].strip().split(",") if lines else []
            present = [p for p in present if p]
            rc, d = self.js("gdd", "design/gdd/%s.md" % name, "--profile", "full")
            self.assertEqual(self.checks(d)["gdd:design/gdd/%s.md" % name]["present"], present, name)


class TestProfileResolution(Base):
    def test_default_standard_then_project_yaml_then_local_then_flag(self):
        self.gdd("a", ["Overview"])
        rc, d = self.js("gdd", "design/gdd/a.md")
        self.assertEqual((d["data"]["profile"], d["data"]["profile_source"]), ("standard", "default"))
        self.w("project.yaml", "name: x\nmodes:\n  rigor: minimal\n  automation: collaborative\n")
        rc, d = self.js("gdd", "design/gdd/a.md")
        self.assertEqual((rc, d["data"]["profile"], d["data"]["profile_source"]), (0, "minimal", "project.yaml"))
        self.w("project.local.yaml", "modes:\n  rigor: \"full\"\n")
        rc, d = self.js("gdd", "design/gdd/a.md")
        self.assertEqual((rc, d["data"]["profile"], d["data"]["profile_source"]), (1, "full", "project.local.yaml"))
        rc, d = self.js("gdd", "design/gdd/a.md", "--profile", "minimal")
        self.assertEqual((rc, d["data"]["profile_source"]), (0, "flag"))

    def test_unknown_rigor_falls_back_to_standard(self):
        self.w("project.yaml", "modes:\n  rigor: weird\n")
        self.gdd("a", ["Overview"])
        rc, d = self.js("gdd", "design/gdd/a.md")
        self.assertEqual((d["data"]["profile"], d["data"]["profile_source"]), ("standard", "default"))


class TestStepPrechecks(Base):
    def setup_ready(self, cat="modeling", agent="technical-artist"):
        self.assertEqual(run(TC, "--root", self.root, "assign", "--category", cat, "--program", "Blender", "--license", "paid", "--agents", agent)[0], 0)
        self.assertEqual(run(TC, "--root", self.root, "login-confirm", "--category", cat)[0], 0)

    def test_clean_step_passes(self):
        rc, d = self.js("step", "--agent", AG)
        self.assertEqual(rc, 0)
        self.assertEqual(self.checks(d)["stop"]["status"], "PASS")

    def test_toolchain_not_ready_is_exit_3_with_the_producer_instructions(self):
        rc, d = self.js("step", "--agent", "technical-artist", "--category", "modeling")
        c = self.checks(d)["toolchain"]
        self.assertEqual((rc, c["status"], c["reason"]), (3, "NOT_READY", "unassigned"))
        self.assertIn("BRAK PODPI", c["detail"])
        self.assertEqual(d["data"]["questions"][0]["section"], "team")      # v1.3.0 draft: questions instead of guessing
        rc, out, err = self.gp("step", "--agent", "technical-artist", "--category", "modeling")
        self.assertEqual(rc, 3); self.assertIn("QUESTION for producer", out + err)

    def test_toolchain_login_missing_and_ready(self):
        run(TC, "--root", self.root, "assign", "--category", "modeling", "--program", "Blender", "--license", "free", "--agents", "technical-artist")
        rc, d = self.js("step", "--agent", "technical-artist", "--category", "modeling")
        self.assertEqual((rc, self.checks(d)["toolchain"]["reason"]), (3, "login"))
        run(TC, "--root", self.root, "login-confirm", "--category", "modeling")
        rc, d = self.js("step", "--agent", "technical-artist", "--category", "modeling")
        self.assertEqual(rc, 0)
        rc, d = self.js("step", "--agent", AG, "--category", "modeling")
        self.assertEqual((rc, self.checks(d)["toolchain"]["reason"]), (3, "not_owner"))

    def test_missing_registry_is_not_ready_and_corrupt_registry_is_exit_2(self):
        os.remove(os.path.join(self.root, "production", "toolchain.json"))
        rc, d = self.js("step", "--agent", AG, "--category", "audio")
        self.assertEqual((rc, self.checks(d)["toolchain"]["reason"]), (3, "no_file"))
        self.w("production/toolchain.json", "{ broken")
        self.assertEqual(self.js("step", "--agent", AG, "--category", "audio")[0], 2)

    def test_fail_beats_not_ready(self):
        self.w("production/STOP", '{"id":"x","by":"producer","reason":"freeze"}')
        rc, d = self.js("step", "--agent", AG, "--category", "modeling")
        self.assertEqual(rc, 1)
        self.assertEqual(self.checks(d)["stop"]["status"], "FAIL")
        self.assertEqual(self.checks(d)["toolchain"]["status"], "NOT_READY")

    def test_corrupt_stop_file_is_a_fail(self):
        self.w("production/STOP", "garbage")
        self.assertEqual(self.js("step", "--agent", AG)[0], 1)

    def test_lock_held_directory_lock_covers_file(self):
        run(LOCKS, "--root", self.root, "acquire", "Source/Game/", "--owner", AG, "--task", "t")
        rc, d = self.js("step", "--agent", AG, "--paths", "Source/Game/Hero.cpp,Source/Game/Sub/Enemy.cpp")
        self.assertEqual(rc, 0, d["message"])

    def test_file_lock_does_not_cover_a_directory(self):
        run(LOCKS, "--root", self.root, "acquire", "Source/Game/Hero.cpp", "--owner", AG, "--task", "t")
        self.assertEqual(self.js("step", "--agent", AG, "--paths", "Source/Game/Hero.cpp")[0], 0)
        self.assertEqual(self.js("step", "--agent", AG, "--paths", "Source/Game/")[0], 1)

    def test_no_lock_and_foreign_lock_fail(self):
        rc, d = self.js("step", "--agent", AG, "--paths", "Source/Game/Hero.cpp")
        self.assertEqual((rc, self.checks(d)["lock:Source/Game/Hero.cpp"]["status"]), (1, "FAIL"))
        run(LOCKS, "--root", self.root, "acquire", "Source/Game/Hero.cpp", "--owner", "producer", "--task", "t")
        rc, d = self.js("step", "--agent", AG, "--paths", "Source/Game/Hero.cpp")
        self.assertEqual(self.checks(d)["lock:Source/Game/Hero.cpp"]["holder"], "producer")

    def test_expired_lock_does_not_count(self):
        run(LOCKS, "--root", self.root, "acquire", "Source/Game/Hero.cpp", "--owner", AG, "--task", "t")
        ld = os.path.join(self.root, "production", "locks")
        f = [x for x in os.listdir(ld) if x.endswith(".lock")][0]
        d = json.loads(rf(os.path.join(ld, f)))
        d["expires"] = "2020-01-01T00:00:00Z"
        self.w("production/locks/" + f, json.dumps(d))
        self.assertEqual(self.js("step", "--agent", AG, "--paths", "Source/Game/Hero.cpp")[0], 1)

    def test_team_state_paths_are_lock_exempt(self):
        rc, d = self.js("step", "--agent", AG, "--paths", "production/gaps/x.md")
        self.assertEqual((rc, self.checks(d)["lock:production/gaps/x.md"]["status"]), (0, "INFO"))

    def test_required_files(self):
        self.w("Source/Game/a.h", "")
        self.w("Source/Game/b.h", "x")
        rc, d = self.js("step", "--agent", AG, "--require-file", "Source/Game/a.h,Source/Game/b.h,Source/Game/c.h")
        c = self.checks(d)
        self.assertEqual((rc, c["file:Source/Game/a.h"]["status"], c["file:Source/Game/b.h"]["status"], c["file:Source/Game/c.h"]["status"]), (1, "FAIL", "PASS", "FAIL"))

    def test_gdd_in_step(self):
        self.gdd("combat")
        self.gdd("loot", ["Overview"])
        rc, d = self.js("step", "--agent", AG, "--gdd", "design/gdd/combat.md,design/gdd/loot.md", "--profile", "standard")
        c = self.checks(d)
        self.assertEqual((rc, c["gdd:design/gdd/combat.md"]["status"], c["gdd:design/gdd/loot.md"]["status"]), (1, "PASS", "FAIL"))

    def test_checkpoint_state(self):
        self.assertEqual(self.js("step", "--agent", AG, "--checkpoint", "t1")[0], 1)
        run(STEP, "--root", self.root, "begin", "t1", "--agent", AG, "--step", "s")
        self.assertEqual(self.js("step", "--agent", AG, "--checkpoint", "t1")[0], 0)
        self.assertEqual(self.js("step", "--agent", "producer", "--checkpoint", "t1")[0], 1)
        run(STEP, "--root", self.root, "ok", "t1", "--final", "--verify", '"%s" -c pass' % sys.executable)  # definition of done (v1.3.0 draft)
        self.assertEqual(self.js("step", "--agent", AG, "--checkpoint", "t1")[0], 1)

    def test_agent_from_environment(self):
        rc, out, err = self.gp("step", "--json", env={"CCGS_AGENT": AG})
        self.assertEqual(rc, 0, err)


class TestPhaseEvidence(Base):
    def test_empty_project_every_phase_fails_or_is_unassessed_never_passes(self):
        for ph in ("systems-design", "technical-setup", "pre-production", "production", "polish", "release"):
            rc, d = self.js("phase", ph)
            self.assertEqual(rc, 1, ph)
            self.assertGreater(d["data"]["counts"]["FAIL"], 0, ph)
            self.assertEqual(d["data"]["baseline"], "full")

    def test_nothing_that_needs_judgement_is_ever_pass(self):
        self.w("design/gdd/game-concept.md", "# Concept\n## Pillars\ntext\n## Visual Identity Anchor\ntext\n")
        rc, d = self.js("phase", "systems-design")
        c = self.checks(d)
        self.assertEqual((rc, c["concept-doc"]["status"], c["pillars"]["status"], c["visual-anchor"]["status"]), (3, "PASS", "PASS", "PASS"))
        self.assertEqual(c["concept-reviewed"]["status"], "NOT_ASSESSED")
        self.assertEqual(c["prototype-report"]["status"], "INFO")
        self.assertEqual(d["data"]["counts"]["FAIL"], 0)

    def test_concept_without_content_fails(self):
        self.w("design/gdd/game-concept.md", "# only a title\n")
        self.assertEqual(self.checks(self.js("phase", "systems-design")[1])["concept-doc"]["status"], "FAIL")

    def test_technical_setup_gdd_evidence(self):
        self.w("design/gdd/systems-index.md", "# Index\n| combat | MVP |\n")
        self.gdd("combat")
        self.gdd("loot", ["Overview"])
        self.w("design/gdd/game-concept.md")
        self.w("design/gdd/gdd-cross-review-2026-10-01.md")
        rc, d = self.js("phase", "technical-setup", "--profile", "full")
        c = self.checks(d)
        self.assertEqual((c["systems-index"]["status"], c["mvp-tier"]["status"], c["system-gdds"]["status"]), ("PASS", "PASS", "PASS"))
        self.assertEqual(c["system-gdds"]["files"], ["design/gdd/combat.md", "design/gdd/loot.md"])      # governance docs and cross-reviews excluded
        self.assertEqual(c["gdd-sections"]["status"], "FAIL")
        self.assertEqual(c["gdd-sections"]["failing"][0]["id"], "design/gdd/loot.md")
        self.assertEqual(c["cross-gdd-review"]["status"], "PASS")
        self.assertEqual(c["cross-review-verdict"]["status"], "NOT_ASSESSED")
        self.assertEqual(rc, 1)

    def test_technical_setup_no_gdds_is_not_assessed_for_sections(self):
        self.w("design/gdd/systems-index.md")
        c = self.checks(self.js("phase", "technical-setup")[1])
        self.assertEqual((c["system-gdds"]["status"], c["gdd-sections"]["status"]), ("FAIL", "NOT_ASSESSED"))

    def ue_project(self, version="5.7", engine="Unreal"):
        self.w("project.yaml", "name: G\nengine:\n  name: %s\n  version: \"%s\"\n  language: C++\n" % (engine, version))
        self.w("docs/engine-reference/unreal/VERSION.md", "# Unreal\nPinned: %s\n" % version)

    def test_ci_tests_check_accepts_local_tests_not_a_workflow(self):
        self.w(".github/workflows/tests.yml", "on: push\njobs: {}\n")
        self.assertEqual(self.checks(self.js("phase", "pre-production")[1])["ci-tests-workflow"]["status"], "FAIL")
        self.w("tools/test_x.py", "import unittest\nprint(1)\n")
        c = self.checks(self.js("phase", "pre-production")[1])["ci-tests-workflow"]
        self.assertEqual(c["status"], "PASS")
        self.assertIn("unittest discover -s tools", c["message"])

    def test_pre_production_engine_checks_are_ue_specific(self):
        self.ue_project()
        c = self.checks(self.js("phase", "pre-production")[1])
        self.assertEqual((c["engine-chosen"]["status"], c["engine-version"]["status"], c["engine-reference"]["status"]), ("PASS", "PASS", "PASS"))
        self.ue_project(engine="Godot")
        self.assertEqual(self.checks(self.js("phase", "pre-production")[1])["engine-chosen"]["status"], "FAIL")
        self.ue_project(version="5.7")
        self.w("docs/engine-reference/unreal/VERSION.md", "# Unreal\nPinned: 5.4\n")
        self.assertEqual(self.checks(self.js("phase", "pre-production")[1])["engine-version"]["status"], "FAIL")

    def test_engine_values_are_read_from_local_override_first(self):
        self.ue_project()
        self.w("project.local.yaml", "engine:\n  version: \"9.9\"\n")
        self.assertEqual(self.checks(self.js("phase", "pre-production")[1])["engine-version"]["status"], "FAIL")

    def test_pre_production_adr_sections_and_ue_test_root(self):
        adr = "# ADR\n## Status\nAccepted\n## Engine Compatibility\nx\n## ADR Dependencies\nNone\n## GDD Requirements Addressed\nx\n"
        for i in (1, 2, 3):
            self.w("docs/architecture/adr-000%d-x.md" % i, adr)
        self.w("docs/architecture/adr-0004-bad.md", "# ADR\n## Status\nProposed\n## Engine Compatibility\nx\n")
        c = self.checks(self.js("phase", "pre-production")[1])
        self.assertEqual(c["adr-count"]["status"], "PASS")
        self.assertEqual(c["adr-sections"]["status"], "FAIL")
        self.assertEqual(sorted(c["adr-sections"]["failing"]), ["docs/architecture/adr-0004-bad.md"])
        self.assertEqual(c["ue-test-root"]["status"], "FAIL")
        self.w("Source/Game/Private/Tests/HeroTest.cpp", "// test\n")
        c = self.checks(self.js("phase", "pre-production")[1])
        self.assertEqual(c["ue-test-root"]["status"], "PASS")
        self.assertEqual(c["ue-uproject"]["status"], "INFO")

    def test_adr_status_is_info_not_pass_or_fail_when_not_all_accepted(self):
        self.w("docs/architecture/adr-0001-a.md", "# A\nStatus: Accepted\n")
        self.w("docs/architecture/adr-0002-b.md", "# B\n**Status**: Proposed\n")
        self.w("docs/architecture/adr-0003-c.md", "# C\n")
        c = self.checks(self.js("phase", "production")[1])["adr-accepted"]
        self.assertEqual(c["status"], "INFO")
        self.assertEqual(len(c["not_accepted"]), 2)

    def test_uproject_is_required_from_production_on(self):
        self.assertEqual(self.checks(self.js("phase", "production")[1])["ue-uproject"]["status"], "FAIL")
        self.w("Game.uproject", "{}")
        self.assertEqual(self.checks(self.js("phase", "production")[1])["ue-uproject"]["status"], "PASS")

    def test_production_artifacts(self):
        self.w("production/sprints/sprint-01.md")
        self.w("production/epics/core/EPIC.md")
        self.w("production/epics/core/story-001.md")
        self.w("design/ux/hud.md")
        self.w("design/art/art-bible.md", "# Art\n## 1 a\n## 2 b\n## 3 c\n## 4 d\nAD-ART-BIBLE: SKIPPED\n")
        c = self.checks(self.js("phase", "production")[1])
        for k in ("sprint-plan", "epics", "stories", "art-bible-signoff"):
            self.assertEqual(c[k]["status"], "PASS", k)
        self.assertEqual(c["hud-design"]["status"], "PASS")
        self.assertEqual(c["vertical-slice-report"]["status"], "INFO")

    def test_art_bible_needs_four_sections(self):
        self.w("design/art/art-bible.md", "# Art\n## 1 a\n## 2 b\n")
        self.assertEqual(self.checks(self.js("phase", "pre-production")[1])["art-bible"]["status"], "FAIL")

    def test_polish_smoke_and_signoff_verdicts(self):
        self.w("production/qa/smoke-2026-10-17.md", "# Smoke\nVerdict: PASS WITH WARNINGS\n")
        self.w("production/qa/qa-plan-s1-2026-10-17.md")
        self.w("production/qa/qa-signoff-s1-2026-10-17.md", "# S\n**Verdict**: APPROVED WITH CONDITIONS\n")
        for i in (1, 2, 3):
            self.w("production/qa/playtests/p%d.md" % i)
        c = self.checks(self.js("phase", "polish")[1])
        self.assertEqual((c["smoke-check"]["status"], c["qa-signoff"]["status"], c["qa-plan"]["status"], c["playtests"]["status"]), ("PASS", "PASS", "PASS", "PASS"))
        self.assertEqual(c["tests-passing"]["status"], "NOT_ASSESSED")

    def test_release_smoke_needs_a_clean_pass_not_pass_with_warnings(self):
        self.w("production/qa/smoke-2026-10-17.md", "Verdict: PASS WITH WARNINGS\n")
        c = self.checks(self.js("phase", "release")[1])["smoke-check"]
        self.assertEqual((c["status"], c["verdict"]), ("FAIL", "PASS WITH WARNINGS"))
        time.sleep(0.02)
        self.w("production/qa/smoke-2026-10-18.md", "Verdict: PASS\n")
        os.utime(os.path.join(self.root, "production", "qa", "smoke-2026-10-18.md"), (time.time() + 5, time.time() + 5))
        self.assertEqual(self.checks(self.js("phase", "release")[1])["smoke-check"]["status"], "PASS")

    def test_report_without_a_verdict_line_is_not_assessed_and_fail_verdict_fails(self):
        self.w("production/qa/smoke-2026-10-17.md", "Looks fine to me.\n")
        self.assertEqual(self.checks(self.js("phase", "polish")[1])["smoke-check"]["status"], "NOT_ASSESSED")
        self.w("production/qa/smoke-2026-10-17.md", "Verdict: FAIL\n")
        self.assertEqual(self.checks(self.js("phase", "polish")[1])["smoke-check"]["status"], "FAIL")

    def test_open_bugs(self):
        self.assertEqual(self.checks(self.js("phase", "polish")[1])["open-bugs"]["status"], "NOT_ASSESSED")
        self.w("production/qa/bugs/b1.md", "# b\nSeverity: S1\nStatus: Open\n")
        self.w("production/qa/bugs/b2.md", "# b\nSeverity: S1\nStatus: Fixed\n")
        self.w("production/qa/bugs/b3.md", "# b\nSeverity: S3\nStatus: Open\n")
        c = self.checks(self.js("phase", "polish")[1])["open-bugs"]
        self.assertEqual((c["status"], c["bugs"]), ("FAIL", ["production/qa/bugs/b1.md (S1)"]))
        c = self.checks(self.js("phase", "release")[1])["open-bugs"]
        self.assertEqual(sorted(c["bugs"]), ["production/qa/bugs/b1.md (S1)", "production/qa/bugs/b3.md (S3)"])

    def test_release_security_and_localization_are_never_passed_by_script(self):
        c = self.checks(self.js("phase", "release")[1])
        self.assertEqual((c["security-audit"]["status"], c["localization-qa"]["status"], c["build-packages"]["status"]), ("NOT_ASSESSED", "NOT_ASSESSED", "NOT_ASSESSED"))
        self.w("production/security/security-audit-2026-10-01.md", "# A\nScope: full\n")
        self.assertEqual(self.checks(self.js("phase", "release")[1])["security-audit"]["status"], "INFO")

    def test_common_items_gaps_stop_and_registry(self):
        self.w("production/gaps/GAP-001-x.md", "---\nid: GAP-001-x\ntitle: Something\nstatus: open\n---\n")
        self.w("production/gaps/GAP-002-y.md", "---\nid: GAP-002-y\ntitle: Done\nstatus: filled\n---\n")
        c = self.checks(self.js("phase", "production")[1])
        self.assertEqual((c["open-gaps"]["status"], c["open-gaps"]["gaps"]), ("INFO", ["GAP-001-x"]))
        self.assertEqual(c["toolchain-registry"]["status"], "INFO")
        self.assertEqual(c["stop"]["status"], "PASS")
        self.w("production/STOP", '{"id":"t","by":"qa-lead","reason":"freeze"}')
        self.assertEqual(self.checks(self.js("phase", "production")[1])["stop"]["status"], "FAIL")

    def test_missing_registry_is_not_assessed_and_corrupt_is_exit_2(self):
        os.remove(os.path.join(self.root, "production", "toolchain.json"))
        self.assertEqual(self.checks(self.js("phase", "production")[1])["toolchain-registry"]["status"], "NOT_ASSESSED")
        self.w("production/toolchain.json", "{ broken")
        self.assertEqual(self.js("phase", "production")[0], 2)

    def test_invalid_registry_content_fails(self):
        d = json.loads(rf(os.path.join(KIT, "production", "toolchain.json")))
        d["entries"][0]["status"] = "ready"
        self.w("production/toolchain.json", json.dumps(d))
        self.assertEqual(self.checks(self.js("phase", "production")[1])["toolchain-registry"]["status"], "FAIL")

    def test_paths_with_spaces_and_polish_letters(self):
        base = tempfile.mkdtemp(prefix="gate test ")
        try:
            r = os.path.join(base, "gra Zażółć")
            shutil.copytree(self.root, r)
            os.makedirs(os.path.join(r, "design", "gdd"), exist_ok=True)
            with open(os.path.join(r, "design", "gdd", "walka ąę.md"), "w", encoding="utf-8") as f:
                f.write("## Overview\n## Detailed Rules\n")
            rc, out, err = run(GP, "--root", r, "gdd", "design/gdd/walka ąę.md", "--profile", "minimal", "--json")
            self.assertEqual(rc, 0, err)
            self.assertEqual(json.loads(out)["data"]["checks"][0]["present"], ["Overview", "Detailed Rules"])
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def test_parallel_runs_agree(self):
        self.gdd("a")
        with ThreadPoolExecutor(max_workers=8) as ex:
            res = list(ex.map(lambda i: self.gp("phase", "technical-setup", "--json"), range(8)))
        self.assertEqual(len({r[1] for r in res}), 1)
        self.assertEqual({r[0] for r in res}, {1})


class TestStepIntegration(Base):
    def test_step_begin_uses_the_same_checks(self):
        rc, out, err = run(STEP, "--root", self.root, "begin", "t1", "--agent", AG, "--step", "s", "--paths", "Source/Game/Hero.cpp", "--json")
        self.assertEqual(rc, 1)
        self.assertEqual(json.loads(out)["data"]["checks"][0]["id"], "lock:Source/Game/Hero.cpp")
        rc, d = self.js("step", "--agent", AG, "--paths", "Source/Game/Hero.cpp")
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)
