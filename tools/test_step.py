#!/usr/bin/env python3
"""Tests for tools/step.py (checkpoints, 2-attempt limit, STOP, gap). Temp sandboxes only; never touches the real project.
Usage: python tools/test_step.py"""
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
STEP = os.path.join(HERE, "step.py")
TC = os.path.join(HERE, "toolchain.py")
LOCKS = os.path.join(HERE, "locks.py")
AGENTS = ["producer", "creative-director", "technical-director", "qa-lead", "gameplay-programmer", "technical-artist", "sound-designer"]
AG = "gameplay-programmer"


def rf(p, mode="r"):
    with open(p, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f:
        return f.read()


def run(script, *args, env=None, cwd=None):
    e = dict(os.environ)
    e.pop("CCGS_AGENT", None)
    e["CCGS_DOD"] = "off"   # older tests check other rules; the definition of done has its own class (TestDefinitionOfDone)
    e.update(env or {})
    p = subprocess.run([sys.executable, script] + list(args), capture_output=True, env=e, cwd=cwd)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def make_project(root):
    os.makedirs(os.path.join(root, ".claude", "agents"), exist_ok=True)
    for a in AGENTS:
        with open(os.path.join(root, ".claude", "agents", a + ".md"), "w", encoding="utf-8") as f:
            f.write("---\nname: %s\ndescription: \"t\"\n---\nx\n" % a)
    for d in ("gaps", "handoffs", "reviews", "journal"):
        os.makedirs(os.path.join(root, "production", d), exist_ok=True)
    os.makedirs(os.path.join(root, "production", "team"), exist_ok=True)
    shutil.copy(os.path.join(KIT, "production", "team", "hierarchy.json"), os.path.join(root, "production", "team", "hierarchy.json"))
    # Fresh template registry, not the shipped one: the shipped registry carries owner
    # assignments (modeling/concept-art = Blender 5.2) that these tests must not depend on.
    run(TC, "--root", root, "init")
    for a in AGENTS:
        for s in ("inbox", "outbox"):
            os.makedirs(os.path.join(root, "production", "team", a, s), exist_ok=True)


class Base(unittest.TestCase):
    dirname = "step-test-"

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix=self.dirname)
        make_project(self.root)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def st(self, *args, **kw):
        return run(STEP, "--root", self.root, *args, **kw)

    def js(self, *args, **kw):
        rc, out, err = self.st(*args, "--json", **kw)
        try:
            d = json.loads(out)
        except ValueError:
            self.fail("stdout is not one JSON object: %r (stderr %r)" % (out, err))
        self.assertEqual(sorted(d), ["code", "data", "message", "ok"])
        self.assertEqual(d["code"], rc)
        self.assertEqual(d["ok"], rc == 0)
        return rc, d

    def cp(self, cid="t1"):
        with open(os.path.join(self.root, "production", "checkpoints", cid + ".json"), encoding="utf-8") as f:
            return json.load(f)

    def gaps(self):
        return sorted(glob.glob(os.path.join(self.root, "production", "gaps", "GAP-*.md")))

    def stop_path(self):
        return os.path.join(self.root, "production", "STOP")

    def begin(self, cid="t1", agent=AG, step="first step", *extra):
        return self.js("begin", cid, "--agent", agent, "--step", step, *extra)

    def to_stop(self, cid="t1"):
        self.begin(cid)
        self.assertEqual(self.js("attempt", cid)[0], 0)
        self.assertEqual(self.js("fail", cid, "--note", "first failure")[0], 0)
        self.assertEqual(self.js("attempt", cid)[0], 0)
        return self.js("fail", cid, "--note", "second failure")

    def write(self, rel, text="x\n"):
        fp = os.path.join(self.root, *rel.split("/"))
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        with open(fp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        return fp


class TestBeginAndArguments(Base):
    def test_begin_creates_checkpoint_and_json_envelope(self):
        rc, d = self.begin()
        self.assertEqual(rc, 0)
        self.assertEqual(d["data"]["attempts_left"], 2)
        cp = self.cp()
        self.assertEqual((cp["id"], cp["agent"], cp["status"], cp["spec"], cp["max_attempts"]), ("t1", AG, "open", "1.3", 2))
        self.assertEqual(cp["steps"][0]["status"], "in-progress")
        self.assertEqual(cp["steps"][0]["attempts"], [])

    def test_text_mode_message_on_stdout_and_refusal_on_stderr(self):
        rc, out, err = self.st("begin", "t1", "--agent", AG, "--step", "s")
        self.assertEqual((rc, err), (0, ""))
        self.assertIn("t1 step 1", out)
        rc, out, err = self.st("begin", "t1", "--agent", AG, "--step", "again")
        self.assertEqual((rc, out), (1, ""))
        self.assertIn("still in progress", err)

    def test_invalid_ids_are_exit_2_and_write_nothing(self):
        for bad in ("Bad", "../x", "a b", "-x", "x" * 65, "_hist", "a/b", "a\\b"):
            rc, d = self.begin(bad)
            self.assertEqual(rc, 2, bad)
            self.assertEqual(d["data"]["reason"], "bad_argument_or_data")
        self.assertFalse(os.path.isdir(os.path.join(self.root, "production", "checkpoints")) and os.listdir(os.path.join(self.root, "production", "checkpoints")))

    def test_agent_required_and_validated(self):
        self.assertEqual(self.js("begin", "t1", "--step", "s")[0], 2)
        self.assertEqual(self.js("begin", "t1", "--agent", "Bad Agent", "--step", "s")[0], 2)
        rc, out, err = self.st("begin", "t1", "--step", "s", env={"CCGS_AGENT": AG})
        self.assertEqual(rc, 0, err)
        self.assertEqual(self.cp()["agent"], AG)

    def test_step_title_unknown_category_and_outside_paths(self):
        self.assertEqual(self.begin("t1", AG, "  ")[0], 2)
        self.assertEqual(self.begin("t1", AG, "x" * 201)[0], 2)
        self.assertEqual(self.begin("t1", AG, "s", "--category", "nonsense")[0], 2)
        self.assertEqual(self.begin("t1", AG, "s", "--paths", "../outside.txt")[0], 2)
        self.assertFalse(os.path.exists(os.path.join(self.root, "production", "checkpoints", "t1.json")))

    def test_argparse_errors_are_json_exit_2_when_json_requested(self):
        rc, out, _ = self.st("attempt", "--json")
        self.assertEqual(rc, 2)
        d = json.loads(out)
        self.assertEqual((d["ok"], d["code"]), (False, 2))
        rc, out, _ = self.st("nosuchcommand", "--json")
        self.assertEqual((rc, json.loads(out)["code"]), (2, 2))

    def test_json_flag_before_and_after_subcommand_and_root_after(self):
        rc, out, _ = run(STEP, "--json", "--root", self.root, "status")
        self.assertEqual((rc, json.loads(out)["ok"]), (0, True))
        rc, out, _ = run(STEP, "status", "--root", self.root, "--json")
        self.assertEqual((rc, json.loads(out)["ok"]), (0, True))

    def test_help_exit_0(self):
        rc, out, _ = run(STEP, "--help")
        self.assertEqual(rc, 0)
        self.assertIn("begin", out)

    def test_unknown_checkpoint_is_exit_2(self):
        for cmd in (("attempt", "nope"), ("fail", "nope", "--note", "x"), ("ok", "nope"), ("status", "nope"), ("verify", "nope")):
            self.assertEqual(self.js(*cmd)[0], 2, cmd)


    def test_unknown_agent_is_refused_exit_2(self):
        """v1.3.0 draft, parity with the Godot edition: no .claude/agents/<name>.md => exit 2, nothing written."""
        rc, d = self.js("begin", "t1", "--agent", "nosuchagentxyz", "--step", "s")
        self.assertEqual(rc, 2)
        self.assertEqual(d["data"]["reason"], "bad_argument_or_data")
        self.assertIn("unknown agent", d["message"])
        self.assertFalse(os.path.exists(os.path.join(self.root, "production", "checkpoints", "t1.json")))
        rc, d = self.js("begin", "t1", "--step", "s", env={"CCGS_AGENT": "nosuchagentxyz"})
        self.assertEqual(rc, 2)
        self.assertEqual(self.js("begin", "t1", "--agent", "user", "--step", "s")[0], 0)   # 'user' is always allowed
        self.assertEqual(self.js("attempt", "t1", "--agent", "nosuchagentxyz")[0], 2)


class TestAttemptLimitAndStop(Base):
    def test_counter_0_1_2_stop(self):
        self.begin()
        rc, d = self.js("attempt", "t1")
        self.assertEqual((rc, d["data"]["attempt"], d["data"]["attempts_left"]), (0, 1, 1))
        rc, d = self.js("fail", "t1", "--note", "compile error A")
        self.assertEqual((rc, d["data"]["attempts_left"]), (0, 1))
        rc, d = self.js("attempt", "t1")
        self.assertEqual((rc, d["data"]["attempt"], d["data"]["attempts_left"]), (0, 2, 0))
        rc, d = self.js("fail", "t1", "--note", "compile error B")
        self.assertEqual(rc, 1)
        self.assertEqual(d["data"]["reason"], "attempt_limit")
        self.assertTrue(d["data"]["stop_created"])
        cp = self.cp()
        self.assertEqual((cp["status"], cp["steps"][0]["status"]), ("stopped", "stopped"))
        self.assertEqual([x["result"] for x in cp["steps"][0]["attempts"]], ["fail", "fail"])

    def test_stop_creates_exactly_one_gap_stop_file_journal_and_message(self):
        rc, d = self.to_stop()
        self.assertEqual(rc, 1)
        self.assertEqual(len(self.gaps()), 1)
        gap = rf(self.gaps()[0])
        self.assertIn("first failure", gap)
        self.assertIn("second failure", gap)
        self.assertIn("status: open", gap)
        self.assertEqual(d["data"]["gap"], os.path.basename(self.gaps()[0])[:-3])
        stop = json.loads(rf(self.stop_path()))
        self.assertEqual((stop["id"], stop["agent"], stop["step"], stop["gap"]), ("t1", AG, 1, d["data"]["gap"]))
        j = glob.glob(os.path.join(self.root, "production", "journal", "2*.md"))
        self.assertEqual(len(j), 1)
        self.assertIn("[blocker]", rf(j[0]))
        self.assertTrue(glob.glob(os.path.join(self.root, "production", "team", "producer", "inbox", "*.md")))

    def test_everything_is_refused_while_stop_is_active(self):
        self.to_stop()
        for cmd in (("begin", "t9", "--agent", AG, "--step", "x"), ("attempt", "t1"), ("ok", "t1")):
            rc, d = self.js(*cmd)
            self.assertEqual((rc, d["data"]["reason"]), (1, "stop_active"), cmd)
        self.assertEqual(len(self.gaps()), 1)

    def test_fail_is_still_recorded_while_another_stop_is_active(self):
        self.begin("a1", "producer")
        self.js("attempt", "a1")
        self.to_stop("b1")
        rc, d = self.js("fail", "a1", "--note", "late failure")
        self.assertEqual(rc, 0)
        self.assertEqual(self.cp("a1")["steps"][0]["attempts"][0]["result"], "fail")

    def test_third_attempt_without_results_stops_and_counts_silent_failures(self):
        self.begin()
        self.assertEqual(self.js("attempt", "t1")[0], 0)
        rc, d = self.js("attempt", "t1")
        self.assertEqual((rc, d["data"]["implicit_fail"]), (0, True))
        rc, d = self.js("attempt", "t1")
        self.assertEqual((rc, d["data"]["reason"]), (1, "attempt_limit"))
        cp = self.cp()
        self.assertEqual(cp["status"], "stopped")
        self.assertEqual(len(cp["steps"][0]["attempts"]), 2)
        self.assertEqual(len(self.gaps()), 1)
        self.assertTrue(os.path.exists(self.stop_path()))

    def test_fail_without_attempt_counts_as_an_attempt(self):
        self.begin()
        self.assertEqual(self.js("fail", "t1", "--note", "n1")[0], 0)
        self.assertEqual(self.js("fail", "t1", "--note", "n2")[0], 1)
        self.assertEqual(self.cp()["status"], "stopped")

    def test_fail_needs_a_real_note(self):
        self.begin()
        self.assertEqual(self.js("fail", "t1", "--note", "   ")[0], 2)
        self.assertEqual(self.js("fail", "t1", "--note", "x" * 2001)[0], 2)

    def test_ok_resets_the_counter_for_the_next_step(self):
        self.begin()
        self.js("attempt", "t1")
        self.js("fail", "t1", "--note", "one")
        self.js("attempt", "t1")
        rc, d = self.js("ok", "t1")
        self.assertEqual(rc, 0)
        rc, d = self.begin("t1", AG, "second step")
        self.assertEqual((rc, d["data"]["step"], d["data"]["attempts_left"]), (0, 2, 2))
        rc, d = self.js("attempt", "t1")
        self.assertEqual((rc, d["data"]["attempts_left"]), (0, 1))

    def test_begin_refused_while_a_step_is_in_progress(self):
        self.begin()
        rc, d = self.begin("t1", AG, "other")
        self.assertEqual((rc, d["data"]["reason"]), (1, "step_in_progress"))
        self.assertEqual(len(self.cp()["steps"]), 1)

    def test_only_the_owner_may_continue_a_checkpoint(self):
        self.begin()
        for cmd in (("attempt", "t1", "--agent", "producer"), ("fail", "t1", "--agent", "producer", "--note", "x"), ("ok", "t1", "--agent", "producer")):
            rc, d = self.js(*cmd)
            self.assertEqual((rc, d["data"]["reason"]), (1, "not_owner"), cmd)
        self.assertEqual(self.begin("t1", "producer", "x")[1]["data"]["reason"], "not_owner")

    def test_attempt_needs_a_step(self):
        self.begin()
        self.js("ok", "t1")
        rc, d = self.js("attempt", "t1")
        self.assertEqual((rc, d["data"]["reason"]), (1, "no_step"))

    def test_corrupt_stop_file_still_blocks(self):
        self.begin()
        with open(self.stop_path(), "w", encoding="utf-8") as f:
            f.write("{ not json")
        rc, d = self.js("attempt", "t1")
        self.assertEqual((rc, d["data"]["reason"]), (1, "stop_active"))
        self.assertEqual(self.js("status", "--strict")[0], 1)

    def test_second_stop_of_the_same_step_after_resume_does_not_duplicate_the_open_gap(self):
        self.to_stop()
        self.assertEqual(self.js("resume", "--by", "producer")[0], 0)
        self.js("attempt", "t1")
        self.js("fail", "t1", "--note", "third")
        rc, d = self.js("fail", "t1", "--note", "fourth")
        self.assertEqual(rc, 1)
        self.assertEqual(len(self.gaps()), 1)
        self.assertEqual(d["data"]["gap"], os.path.basename(self.gaps()[0])[:-3])


class TestOkVerifyFinal(Base):
    def test_ok_records_sha256_and_verify_detects_drift(self):
        fp = self.write("Source/Game/Hero.cpp", "int main(){}\n")
        self.begin("t1", AG, "s")
        rc, d = self.js("ok", "t1", "--files", "Source/Game/Hero.cpp,Source\\Game\\Hero.cpp")
        self.assertEqual(rc, 0)
        h = hashlib.sha256(rf(fp, "rb")).hexdigest()
        self.assertEqual(d["data"]["files"], {"Source/Game/Hero.cpp": h})
        self.assertEqual(self.js("verify", "t1")[0], 0)
        self.write("Source/Game/Hero.cpp", "int main(){return 1;}\n")
        rc, d = self.js("verify", "t1")
        self.assertEqual((rc, d["data"]["reason"]), (1, "drift"))
        self.assertEqual(d["data"]["drift"][0]["recorded"], h)
        os.remove(fp)
        rc, d = self.js("verify", "t1")
        self.assertEqual((rc, d["data"]["drift"][0]["now"]), (1, None))

    def test_ok_rejects_missing_file_directories_and_outside_paths(self):
        self.begin()
        self.write("Source/Game/a.cpp")
        self.assertEqual(self.js("ok", "t1", "--files", "Source/Game/missing.cpp")[0], 2)
        self.assertEqual(self.js("ok", "t1", "--files", "Source/Game")[0], 2)
        self.assertEqual(self.js("ok", "t1", "--files", "../x")[0], 2)
        self.assertEqual(self.cp()["steps"][0]["status"], "in-progress")

    def test_final_closes_the_task(self):
        self.begin()
        rc, d = self.js("ok", "t1", "--final", "--note", "done")
        self.assertEqual((rc, d["data"]["task_done"]), (0, True))
        self.assertEqual(self.cp()["status"], "done")
        rc, d = self.begin("t1", AG, "more")
        self.assertEqual((rc, d["data"]["reason"]), (1, "checkpoint_done"))

    def test_verify_needs_a_passed_step(self):
        self.begin()
        rc, d = self.js("verify", "t1")
        self.assertEqual((rc, d["data"]["reason"]), (1, "no_ok_step"))

    def test_verify_specific_step(self):
        self.write("a.txt", "1")
        self.write("b.txt", "2")
        self.begin("t1", AG, "s1")
        self.js("ok", "t1", "--files", "a.txt")
        self.begin("t1", AG, "s2")
        self.js("ok", "t1", "--files", "b.txt")
        self.write("a.txt", "changed")
        self.assertEqual(self.js("verify", "t1")[0], 0)
        self.assertEqual(self.js("verify", "t1", "--step", "1")[0], 1)
        self.assertEqual(self.js("verify", "t1", "--step", "9")[0], 1)


class TestCardBudgetAndQuestions(Base):
    """v1.3.0 draft: a task card's Attempt budget of 1 is enforced; exit 3 carries data.questions."""

    def card(self, who="qa-lead", budget="1"):
        d = os.path.join(self.root, "production", "handoffs")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "HO-001-x.md"), "w", encoding="utf-8") as f:
            f.write("---\nid: HO-001-x\nstatus: accepted\n---\n\n## Who / Kto\n%s\n\n## Attempt budget / Budżet prób\n%s\n" % (who, budget))

    def test_budget_1_from_card_stops_after_one_failure(self):
        self.card()
        rc, d = self.js("begin", "t1", "--agent", "qa-lead", "--step", "s", "--card", "HO-001")
        self.assertEqual((rc, d["data"]["max_attempts"]), (0, 1))
        self.assertEqual(self.js("attempt", "t1")[0], 0)
        rc, d = self.js("fail", "t1", "--note", "broke")
        self.assertEqual((rc, d["data"]["reason"]), (1, "attempt_limit"))
        self.assertTrue(os.path.exists(os.path.join(self.root, "production", "STOP")))
        self.assertEqual(self.js("attempt", "t1")[0], 1)                     # second attempt refused

    def test_budget_1_second_attempt_without_result_is_refused(self):
        self.assertEqual(self.js("begin", "t1", "--agent", "qa-lead", "--step", "s", "--budget", "1")[0], 0)
        self.assertEqual(self.js("attempt", "t1")[0], 0)
        rc, d = self.js("attempt", "t1")                                     # pending counted as failed -> STOP
        self.assertEqual((rc, d["data"]["reason"]), (1, "attempt_limit"))

    def test_budget_2_default_and_bad_values(self):
        self.assertEqual(self.js("begin", "t1", "--agent", "qa-lead", "--step", "s")[1]["data"]["max_attempts"], 2)
        for b in ("0", "3", "x"):
            self.assertEqual(self.js("begin", "t2", "--agent", "qa-lead", "--step", "s", "--budget", b)[0], 2, b)
        self.card(who="ai-programmer")
        self.assertEqual(self.js("begin", "t3", "--agent", "qa-lead", "--step", "s", "--card", "HO-001")[0], 2)  # card is for someone else
        self.card(budget="2")
        self.assertEqual(self.js("begin", "t4", "--agent", "qa-lead", "--step", "s", "--card", "HO-001", "--budget", "1")[0], 2)  # contradiction
        self.assertEqual(self.js("begin", "t1", "--agent", "qa-lead", "--step", "s2", "--budget", "1")[0], 2)  # budget is fixed per checkpoint

    def test_damaged_budget_in_checkpoint_is_invalid(self):
        self.assertEqual(self.js("begin", "t1", "--agent", "qa-lead", "--step", "s")[0], 0)
        fp = os.path.join(self.root, "production", "checkpoints", "t1.json")
        d = self.cp(); d["max_attempts"] = 9
        with open(fp, "w", encoding="utf-8") as f:
            json.dump(d, f)
        self.assertNotEqual(self.js("validate")[0], 0)

    def test_exit_3_returns_questions(self):
        rc, d = self.js("begin", "t1", "--agent", "technical-artist", "--step", "s", "--category", "modeling")
        self.assertEqual(rc, 3, d)
        q = d["data"]["questions"][0]
        self.assertEqual(sorted(q), ["check", "question", "section", "why"])
        self.assertEqual(q["section"], "team")
        rc, out, err = self.st("begin", "t1", "--agent", "technical-artist", "--step", "s", "--category", "modeling")
        self.assertIn("QUESTION for producer [team]", out + err)


class TestDefinitionOfDone(Base):
    """v1.3.0 draft: `ok` needs proof - --files, --evidence or a --verify command that exits 0."""
    ON = {"CCGS_DOD": "on"}

    def begin(self):
        self.assertEqual(self.js("begin", "t1", "--agent", "qa-lead", "--step", "s")[0], 0)

    def test_ok_without_proof_is_refused_and_nothing_written(self):
        self.begin()
        before = rf(os.path.join(self.root, "production", "checkpoints", "t1.json"))
        rc, d = self.js("ok", "t1", env=self.ON)
        self.assertEqual(rc, 2)
        self.assertEqual(d["data"]["reason"], "no_evidence")
        self.assertIn("definition of done", d["message"])
        self.assertEqual(rf(os.path.join(self.root, "production", "checkpoints", "t1.json")), before)
        self.assertEqual(self.js("ok", "t1", "--final", env=self.ON)[0], 2)

    def test_verify_not_run_for_a_foreign_agent_or_without_open_step(self):
        """Fix (review): the --verify command must not run before the owner and the open step are checked."""
        marker = os.path.join(self.root, "ran.txt")
        cmd = '"%s" -c "open(r\'%s\', \'w\').close()"' % (sys.executable, marker)
        self.assertNotEqual(self.js("ok", "nope", "--verify", cmd, env=self.ON)[0], 0)   # no checkpoint
        self.begin()
        self.assertNotEqual(self.js("ok", "t1", "--agent", "producer", "--verify", cmd, env=self.ON)[0], 0)  # not the owner
        self.assertFalse(os.path.exists(marker))
        self.assertEqual(self.js("ok", "t1", "--agent", "qa-lead", "--verify", cmd, env=self.ON)[0], 0)
        self.assertTrue(os.path.exists(marker))

    def test_evidence_file_is_hashed(self):
        self.begin()
        os.makedirs(os.path.join(self.root, "production", "qa"), exist_ok=True)
        with open(os.path.join(self.root, "production", "qa", "report.txt"), "w", encoding="utf-8") as f:
            f.write("12 passed\n")
        rc, d = self.js("ok", "t1", "--evidence", "production/qa/report.txt", env=self.ON)
        self.assertEqual(rc, 0, d)
        self.assertEqual(len(d["data"]["evidence"]["production/qa/report.txt"]), 64)
        self.assertIn("evidence", self.cp()["steps"][0])
        self.assertEqual(self.js("ok", "t1", "--evidence", "production/qa/missing.txt", env=self.ON)[0], 2)

    def test_verify_command_must_pass(self):
        self.begin()
        bad = '"%s" -c "import sys; print(42); sys.exit(3)"' % sys.executable
        rc, d = self.js("ok", "t1", "--verify", bad, env=self.ON)
        self.assertEqual(rc, 1)
        self.assertEqual(d["data"]["reason"], "verify_failed")
        self.assertIn("42", d["data"]["verify"]["tail"])
        self.assertEqual(self.cp()["steps"][0]["status"], "in-progress")   # refused: nothing written
        good = '"%s" -c "pass"' % sys.executable
        rc, d = self.js("ok", "t1", "--verify", good, env=self.ON)
        self.assertEqual(rc, 0, d)
        self.assertEqual(self.cp()["steps"][0]["verify"]["rc"], 0)

    def test_verify_timeout(self):
        self.begin()
        slow = '"%s" -c "import time; time.sleep(5)"' % sys.executable
        rc, d = self.js("ok", "t1", "--verify", slow, env=dict(self.ON, CCGS_VERIFY_TIMEOUT="0.5"))
        self.assertEqual(rc, 1)
        self.assertEqual(d["data"]["reason"], "verify_timeout")

    def test_files_count_as_proof_and_opt_out(self):
        self.begin()
        with open(os.path.join(self.root, "a.txt"), "w", encoding="utf-8") as f:
            f.write("x\n")
        self.assertEqual(self.js("ok", "t1", "--files", "a.txt", env=self.ON)[0], 0)
        self.assertEqual(self.js("begin", "t1", "--agent", "qa-lead", "--step", "s2")[0], 0)
        self.assertEqual(self.js("ok", "t1", env={"CCGS_DOD": "off"})[0], 0)


class TestResumeAndManualStop(Base):
    def test_resume_is_producer_only_and_archives_without_deleting(self):
        self.to_stop()
        before = rf(self.stop_path())
        self.assertEqual(self.js("resume", "--by", AG)[0], 2)
        self.assertTrue(os.path.exists(self.stop_path()))
        rc, d = self.js("resume", "--by", "producer")
        self.assertEqual(rc, 0)
        self.assertFalse(os.path.exists(self.stop_path()))
        arch = os.path.join(self.root, *d["data"]["stop_archived"].split("/"))
        self.assertEqual(rf(arch), before)
        self.assertEqual(d["data"]["resumed"], ["t1"])

    def test_resume_gives_a_fresh_budget_and_keeps_history_and_gap_open(self):
        self.to_stop()
        self.js("resume", "--by", "producer")
        cp = self.cp()
        st = cp["steps"][0]
        self.assertEqual((cp["status"], st["status"], st["attempts"]), ("open", "in-progress", []))
        self.assertEqual([x["result"] for x in st["previous_attempts"]], ["fail", "fail"])
        self.assertEqual(cp["resumed"][0]["by"], "producer")
        self.assertIn("status: open", rf(self.gaps()[0]))
        rc, d = self.js("attempt", "t1")
        self.assertEqual((rc, d["data"]["attempts_left"]), (0, 1))

    def test_resume_by_id_requires_a_stopped_checkpoint(self):
        self.begin()
        rc, d = self.js("resume", "--id", "t1", "--by", "producer")
        self.assertEqual((rc, d["data"]["reason"]), (1, "not_stopped"))
        self.assertEqual(self.js("resume", "--id", "nope", "--by", "producer")[0], 2)

    def test_resume_with_nothing_to_do(self):
        rc, d = self.js("resume", "--by", "producer")
        self.assertEqual(rc, 0)
        self.assertEqual(d["data"]["resumed"], [])

    def test_manual_stop_blocks_and_is_idempotent(self):
        rc, d = self.js("stop", "--reason", "producer wants a freeze", "--by", "producer")
        self.assertEqual((rc, d["data"]["stop_created"]), (0, True))
        self.assertEqual(len(self.gaps()), 1)
        rc, d = self.js("stop", "--reason", "again")
        self.assertEqual((rc, d["data"]["stop_created"]), (0, False))
        self.assertEqual(len(self.gaps()), 1)
        self.assertEqual(self.begin()[1]["data"]["reason"], "stop_active")
        self.assertEqual(self.js("resume", "--by", "user")[0], 0)
        self.assertEqual(self.begin()[0], 0)

    def test_status_strict_follows_stop(self):
        self.begin()
        self.assertEqual(self.js("status", "--strict")[0], 0)
        self.js("stop", "--reason", "x")
        rc, d = self.js("status", "--strict")
        self.assertEqual((rc, d["data"]["reason"]), (1, "stop_active"))
        self.assertEqual(self.js("status")[0], 0)


class TestPrechecksInBegin(Base):
    def test_toolchain_not_ready_is_exit_3_and_creates_nothing(self):
        rc, d = self.begin("t1", "technical-artist", "model the hero", "--category", "modeling")
        self.assertEqual(rc, 3)
        self.assertEqual(d["data"]["reason"], "precheck_toolchain")
        self.assertFalse(os.path.exists(os.path.join(self.root, "production", "checkpoints", "t1.json")))
        rc, out, err = self.st("begin", "t1", "--agent", "technical-artist", "--step", "m", "--category", "modeling")
        self.assertEqual(rc, 3)
        self.assertIn("BRAK PODPI", err)

    def test_toolchain_ready_allows_begin(self):
        self.assertEqual(run(TC, "--root", self.root, "assign", "--category", "modeling", "--program", "Blender", "--license", "free", "--agents", "technical-artist")[0], 0)
        self.assertEqual(run(TC, "--root", self.root, "login-confirm", "--category", "modeling")[0], 0)
        rc, d = self.begin("t1", "technical-artist", "model the hero", "--category", "modeling")
        self.assertEqual(rc, 0)
        self.assertEqual(self.cp()["steps"][0]["category"], "modeling")
        rc, d = self.begin("t2", AG, "other agent", "--category", "modeling")
        self.assertEqual(rc, 3)

    def test_lock_required_on_paths(self):
        rc, d = self.begin("t1", AG, "edit", "--paths", "Source/Game/Hero.cpp")
        self.assertEqual((rc, d["data"]["reason"]), (1, "precheck_lock"))
        self.assertEqual(run(LOCKS, "--root", self.root, "acquire", "Source/Game/", "--owner", AG, "--task", "t1")[0], 0)
        self.assertEqual(self.begin("t1", AG, "edit", "--paths", "Source/Game/Hero.cpp")[0], 0)

    def test_lock_held_by_someone_else_refuses(self):
        self.assertEqual(run(LOCKS, "--root", self.root, "acquire", "Source/Game/Hero.cpp", "--owner", "producer", "--task", "x")[0], 0)
        rc, d = self.begin("t1", AG, "edit", "--paths", "Source/Game/Hero.cpp")
        self.assertEqual(rc, 1)
        self.assertIn("producer", d["message"])


class TestDataIntegrity(Base):
    def test_validate_and_status_report_a_corrupt_checkpoint(self):
        self.begin()
        self.assertEqual(self.js("validate")[0], 0)
        with open(os.path.join(self.root, "production", "checkpoints", "bad.json"), "w", encoding="utf-8") as f:
            f.write("{ nope")
        rc, d = self.js("validate")
        self.assertEqual((rc, d["data"]["reason"]), (2, "invalid_data"))
        rc, d = self.js("status")
        self.assertEqual(rc, 0)
        self.assertEqual([x["id"] for x in d["data"]["invalid"]], ["bad"])
        self.assertEqual(self.js("attempt", "bad")[0], 2)

    def test_schema_violations_are_exit_2(self):
        self.begin()
        cp = self.cp()
        cp["steps"][0]["attempts"] = [{"result": "fail"}] * 3
        with open(os.path.join(self.root, "production", "checkpoints", "t1.json"), "w", encoding="utf-8") as f:
            json.dump(cp, f)
        self.assertEqual(self.js("attempt", "t1")[0], 2)

    def test_files_are_utf8_lf_no_bom_and_polish_text_round_trips(self):
        self.begin("t1", AG, "Zażółć gęślą jaźń \u2013 krok")
        self.js("fail", "t1", "--note", "błąd kompilacji: ąęłńóśźż")
        raw = rf(os.path.join(self.root, "production", "checkpoints", "t1.json"), "rb")
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\r", raw)
        txt = raw.decode("utf-8")
        self.assertIn("Zażółć gęślą jaźń", txt)
        self.assertIn("błąd kompilacji", txt)
        rc, d = self.js("status", "t1")
        self.assertEqual(d["data"]["checkpoint"]["steps"][0]["title"], "Zażółć gęślą jaźń \u2013 krok")

    def test_no_temp_or_lock_files_left_behind(self):
        self.to_stop()
        self.js("resume", "--by", "producer")
        left = [f for f in os.listdir(os.path.join(self.root, "production", "checkpoints")) if f.endswith((".tmp", ".lck"))]
        self.assertEqual(left, [])

    def test_root_with_spaces_and_polish_letters(self):
        base = tempfile.mkdtemp(prefix="step test ")
        try:
            r = os.path.join(base, "projekt gry Zażółć")
            os.makedirs(r)
            make_project(r)
            rc, out, err = run(STEP, "--root", r, "begin", "t1", "--agent", AG, "--step", "s", "--json")
            self.assertEqual(rc, 0, err)
            self.assertTrue(os.path.isfile(os.path.join(r, "production", "checkpoints", "t1.json")))
        finally:
            shutil.rmtree(base, ignore_errors=True)

    def test_status_summary_lists_checkpoints(self):
        self.begin("a1")
        self.begin("b1", "producer")
        rc, d = self.js("status")
        self.assertEqual(sorted(x["id"] for x in d["data"]["checkpoints"]), ["a1", "b1"])
        self.assertIsNone(d["data"]["stop"])


class TestParallel(Base):
    def test_parallel_begin_same_checkpoint_exactly_one_wins(self):
        with ThreadPoolExecutor(max_workers=12) as ex:
            res = list(ex.map(lambda i: self.st("begin", "t1", "--agent", AG, "--step", "s%d" % i, "--json"), range(12)))
        rcs = sorted(r[0] for r in res)
        self.assertEqual(rcs, [0] + [1] * 11)
        self.assertEqual(len(self.cp()["steps"]), 1)

    def test_parallel_begin_different_checkpoints_all_succeed(self):
        with ThreadPoolExecutor(max_workers=12) as ex:
            res = list(ex.map(lambda i: self.st("begin", "c%d" % i, "--agent", AG, "--step", "s", "--json"), range(12)))
        self.assertEqual([r[0] for r in res], [0] * 12, [r[2] for r in res])
        self.assertEqual(len(os.listdir(os.path.join(self.root, "production", "checkpoints"))), 12)

    def test_parallel_fail_after_first_failure_makes_exactly_one_stop_and_one_gap(self):
        self.begin()
        self.js("attempt", "t1")
        self.js("fail", "t1", "--note", "first")
        self.js("attempt", "t1")
        with ThreadPoolExecutor(max_workers=8) as ex:
            res = list(ex.map(lambda i: self.st("fail", "t1", "--note", "racing %d" % i, "--json"), range(8)))
        self.assertEqual([r[0] for r in res], [1] * 8)
        created = [json.loads(r[1])["data"].get("stop_created") for r in res]
        self.assertEqual(created.count(True), 1)
        self.assertEqual(len(self.gaps()), 1)
        self.assertEqual(self.cp()["status"], "stopped")
        self.assertEqual(len(self.cp()["steps"][0]["attempts"]), 2)

    def test_parallel_status_readers_never_see_broken_json(self):
        self.begin()

        def work(i):
            if i % 2:
                return self.st("attempt", "t1", "--json")[0] in (0, 1)
            rc, out, err = self.st("status", "t1", "--json")
            return rc == 0 and json.loads(out)["ok"]
        with ThreadPoolExecutor(max_workers=10) as ex:
            res = list(ex.map(work, range(24)))
        self.assertTrue(all(res))
        self.assertEqual(self.js("validate")[0], 0)

    def test_parallel_stop_requests_create_one_stop_file(self):
        with ThreadPoolExecutor(max_workers=6) as ex:
            res = list(ex.map(lambda i: self.st("stop", "--reason", "r%d" % i, "--by", "producer", "--json"), range(6)))
        self.assertEqual([r[0] for r in res], [0] * 6)
        self.assertEqual(sum(1 for r in res if json.loads(r[1])["data"]["stop_created"]), 1)
        self.assertTrue(json.loads(rf(self.stop_path()))["reason"].startswith("r"))


class TestVerifyWithoutShell(unittest.TestCase):
    """--verify runs as argv (shell=False): quoted Windows paths work, shell operators are not interpreted."""

    def setUp(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("ccgs_step_mod", STEP)
        self.step = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.step)

    def test_quoted_executable_is_unquoted(self):
        argv = self.step.split_verify_command('"%s" -c pass' % sys.executable)
        self.assertEqual(argv[0], sys.executable)
        self.assertEqual(argv[1:], ["-c", "pass"])

    def test_shell_operators_are_plain_arguments(self):
        with tempfile.TemporaryDirectory() as d:
            marker = os.path.join(d, "ran.txt")
            cmd = '"%s" -c "import sys; sys.exit(0)" && "%s" -c "open(r\'%s\', \'w\')"' % (sys.executable, sys.executable, marker)
            rc, _secs, _tail = self.step.run_verify(d, cmd)
            self.assertEqual(rc, 0)
            self.assertFalse(os.path.exists(marker), "the && part must not run as a second command")

    def test_missing_program_is_a_failed_verify(self):
        with tempfile.TemporaryDirectory() as d:
            rc, _secs, tail = self.step.run_verify(d, "ccgs-no-such-program-xyz --version")
            self.assertEqual(rc, 127)
            self.assertTrue(tail)

    def test_empty_command_is_refused(self):
        with self.assertRaises(ValueError):
            self.step.split_verify_command("   ")


if __name__ == "__main__":
    unittest.main(verbosity=1)
