#!/usr/bin/env python3
"""Tests for departments, tasks, gaps-as-proposals, WuGieL, and PROJECT_TRUTH. Temp sandboxes. Usage: python tools/test_governance.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
TEAM = os.path.join(HERE, "team.py")
LOCKS = os.path.join(HERE, "locks.py")


def py(script, *args, stdin=None, env=None):
    e = dict(os.environ)
    e.pop("CCGS_AGENT", None)
    e.pop("CCGS_TRUTH_MODE", None)
    e.update(env or {})
    p = subprocess.run([sys.executable, script] + list(args), capture_output=True, env=e,
                       input=stdin.encode("utf-8") if isinstance(stdin, str) else stdin)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def write(fp, text):
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def read(fp):
    with open(fp, encoding="utf-8") as f:
        return f.read()


def load(fp):
    with open(fp, encoding="utf-8") as f:
        return json.load(f)


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="gov test ")
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, "production", "team"), exist_ok=True)
        shutil.copy(os.path.join(KIT, "production", "team", "hierarchy.json"),
                    os.path.join(self.root, "production", "team", "hierarchy.json"))
        shutil.copy(os.path.join(KIT, "production", "team", "departments.json"),
                    os.path.join(self.root, "production", "team", "departments.json"))
        shutil.copy(os.path.join(KIT, "PROJECT_TRUTH.md"), os.path.join(self.root, "PROJECT_TRUTH.md"))
        os.makedirs(os.path.join(self.root, "production", "truth"), exist_ok=True)
        shutil.copy(os.path.join(KIT, "production", "truth", "approval.json"),
                    os.path.join(self.root, "production", "truth", "approval.json"))
        agents = load(os.path.join(self.root, "production", "team", "hierarchy.json"))["agents"]
        for name in agents:
            write(os.path.join(self.root, ".claude", "agents", name + ".md"),
                  "---\nname: %s\ndescription: test\n---\n" % name)
        for d in ("gaps", "handoffs", "journal"):
            os.makedirs(os.path.join(self.root, "production", d), exist_ok=True)
        self.t = lambda *a, **k: py(TEAM, "--root", self.root, *a, **k)
        self.lk = lambda *a, **k: py(LOCKS, "--root", self.root, *a, **k)

    def tearDown(self):
        self.tmp.cleanup()

    def test_task_dependencies_and_acceptance(self):
        self.assertEqual(self.t("task", "new", "--owner", "gameplay-programmer", "--reviewer", "lead-programmer", "--title", "bez kryteriow")[0], 2)
        self.assertEqual(self.t("task", "new", "--owner", "gameplay-programmer", "--reviewer", "gameplay-programmer",
                                "--title", "sam siebie", "--acceptance", "x")[0], 2)
        rc, out, err = self.t("task", "new", "--owner", "gameplay-programmer", "--reviewer", "lead-programmer",
                              "--title", "A", "--acceptance", "dziala|zapisane")
        self.assertEqual(rc, 0, err)
        self.assertIn("TK-0001 ready", out)
        rc, out, err = self.t("task", "new", "--owner", "gameplay-programmer", "--reviewer", "lead-programmer",
                              "--title", "B", "--acceptance", "po A", "--depends", "TK-0001")
        self.assertEqual(rc, 0, err)
        self.assertIn("TK-0002 blocked", out)
        self.assertEqual(self.t("task", "new", "--owner", "gameplay-programmer", "--reviewer", "lead-programmer",
                                "--title", "C", "--acceptance", "po B", "--depends", "TK-0002")[0], 0)
        rc, _out, err = self.t("task", "finish", "TK-0001", "--by", "gameplay-programmer")
        self.assertEqual(rc, 1, err)
        self.assertIn("reviewer has not accepted", err)
        self.assertEqual(self.t("task", "accept", "TK-0001", "--by", "gameplay-programmer")[0], 1)
        self.assertEqual(self.t("task", "accept", "TK-0001", "--by", "lead-programmer")[0], 0)
        rc, out, err = self.t("task", "finish", "TK-0001", "--by", "gameplay-programmer")
        self.assertEqual(rc, 0, err)
        self.assertIn("unblocked: TK-0002", out)
        self.assertNotIn("TK-0003", out)
        listed = self.t("task", "list")[1]
        self.assertIn("TK-0002 ready", listed)
        self.assertIn("TK-0003 blocked", listed)
        self.assertEqual(self.t("task", "finish", "TK-0002", "--by", "gameplay-programmer")[0], 1)
        self.assertEqual(self.t("task", "accept", "TK-0002", "--by", "lead-programmer")[0], 0)
        rc, out, err = self.t("task", "finish", "TK-0002", "--by", "gameplay-programmer")
        self.assertEqual(rc, 0, err)
        self.assertIn("unblocked: TK-0003", out)
        self.assertIn("TK-0003 ready", self.t("task", "list")[1])

    def test_finish_refuses_while_dependency_open(self):
        self.t("task", "new", "--owner", "ai-programmer", "--reviewer", "lead-programmer", "--title", "pierwsze", "--acceptance", "jest")
        self.t("task", "new", "--owner", "ai-programmer", "--reviewer", "lead-programmer", "--title", "drugie", "--acceptance", "czeka", "--depends", "TK-0001")
        self.assertEqual(self.t("task", "accept", "TK-0002", "--by", "lead-programmer")[0], 1)
        self.assertIn("blocked", self.t("task", "list")[1])

    def card(self):
        # ours' handoff requires a full task card (TEAM-SYSTEM-SPEC v1.3 task cards)
        os.makedirs(os.path.join(self.root, "design", "gdd"), exist_ok=True)
        with open(os.path.join(self.root, "design", "gdd", "brama.md"), "w", encoding="utf-8") as f:
            f.write("# Brama\n")
        return ["--goal", "Przejść bramę zadania.", "--inputs", "design/gdd/brama.md", "--outputs", "Source/Game/Brama.cpp",
                "--done-when", "`python tools/team.py task list` pokazuje TK-0001 done",
                "--out-of-scope", "nic poza design/gdd/brama.md", "--hand-to", "lead-programmer", "--budget", "2"]

    def test_handoff_done_uses_the_task_gate(self):
        self.assertEqual(self.t("task", "new", "--owner", "gameplay-programmer", "--reviewer", "lead-programmer",
                                "--title", "przez handoff", "--acceptance", "odbior")[0], 0)
        rc, out, err = self.t("handoff", "new", "--from", "gameplay-programmer", "--to", "lead-programmer",
                              "--slug", "brama", "--task", "TK-0001", *self.card())
        self.assertEqual(rc, 0, err)
        hid = out.split("production/handoffs/", 1)[1].split(".md", 1)[0]
        rc, _out, err = self.t("handoff", "set", hid, "done", "--by", "lead-programmer")
        self.assertEqual(rc, 1, err)
        self.assertIn("reviewer has not accepted", err)
        self.assertIn("open", self.t("handoff", "list")[1])
        self.assertEqual(self.t("task", "accept", "TK-0001", "--by", "lead-programmer")[0], 0)
        self.assertEqual(self.t("handoff", "set", hid, "done", "--by", "lead-programmer")[0], 0)
        self.assertIn("TK-0001 done", self.t("task", "list")[1])

    def test_gap_proposal_is_not_a_fact(self):
        self.assertEqual(self.t("gap", "add", "--title", "brak pinu", "--owner", "technical-director", "--by", "user")[0], 0)
        rc, out, err = self.t("gap", "propose", "GAP-001", "--text", "Zostawic pin 5.8 do decyzji dyrekcji.", "--by", "technical-director")
        self.assertEqual(rc, 0, err)
        self.assertIn("status stays open", out)
        self.assertIn("open", self.t("gap", "list")[1])
        body = read(os.path.join(self.root, "production", "gaps", os.listdir(os.path.join(self.root, "production", "gaps"))[0]))
        self.assertIn("status: open", body)
        self.assertIn("Zostawic pin 5.8", body)
        self.assertEqual(self.t("gap", "set", "GAP-001", "filled")[0], 2)
        self.assertEqual(self.t("gap", "set", "GAP-001", "filled", "--source", "nie ma takiego pliku")[0], 1)
        write(os.path.join(self.root, "evidence.txt"), "zrodlo\n")
        self.assertEqual(self.t("gap", "set", "GAP-001", "filled", "--source", "evidence.txt")[0], 0)
        self.assertIn("source: evidence.txt", read(os.path.join(self.root, "production", "gaps", [n for n in os.listdir(os.path.join(self.root, "production", "gaps")) if n.startswith("GAP-")][0])))
        self.assertEqual(self.t("gap", "propose", "GAP-001", "--text", "za pozno")[0], 1)

    def test_wugiel_reports_to_the_directorate(self):
        props = ["--proposal", "a", "--proposal", "b", "--proposal", "c"]
        rc, _out, err = self.t("wugiel", "report", "--scenario", "drzwi", "--defect", "nie otwieraja sie", *props)
        self.assertEqual(rc, 1, err)
        self.assertFalse(os.path.isdir(os.path.join(self.root, "production", "wugiel")) and any(n.startswith("WG-") for n in os.listdir(os.path.join(self.root, "production", "wugiel"))))
        rc, out, err = self.t("wugiel", "report", "--scenario", "drzwi", "--defect", "nie otwieraja sie",
                              "--proposal", "sprawdzic zamek", "--proposal", "sprawdzic kolizje",
                              "--proposal", "sprawdzic stan questa", "--proposal", "zostawic decyzje dyrekcji")
        self.assertEqual(rc, 0, err)
        self.assertIn("WG-0001", out)
        doc = load(os.path.join(self.root, "production", "wugiel", "WG-0001.json"))
        self.assertEqual(doc["to"], ["creative-director", "technical-director", "producer"])
        self.assertNotIn("lead-programmer", doc["to"])
        self.assertEqual(len(doc["proposals"]), 4)
        self.assertTrue(os.path.isdir(os.path.join(self.root, "production", "team", "producer", "inbox")))
        mail = os.listdir(os.path.join(self.root, "production", "team", "producer", "inbox"))
        self.assertTrue(any("WuGieL" in read(os.path.join(self.root, "production", "team", "producer", "inbox", n)) or "WG-0001" in n for n in mail))
        lead_inbox = os.path.join(self.root, "production", "team", "lead-programmer", "inbox")
        self.assertFalse(os.path.isdir(lead_inbox))
        agents = load(os.path.join(KIT, "production", "team", "hierarchy.json"))["agents"]
        self.assertEqual(agents["wugiel"]["reports_to"], ["producer"])
        self.assertNotIn(agents["wugiel"]["reports_to"][0], ("lead-programmer", "gameplay-programmer", "ai-programmer", "qa-lead"))

    def test_compliance_and_truth_hash(self):
        rc, out, err = self.t("comply", "lead-programmer", "PROJECT_TRUTH.md")
        self.assertEqual(rc, 1, err)
        self.assertIn("truth-directorate-only", out)
        rc, out, _err = self.t("comply", "wugiel", "Source/Door.cpp")
        self.assertEqual(rc, 1)
        self.assertIn("wugiel-does-not-patch", out)
        self.assertEqual(self.t("comply", "producer", "PROJECT_TRUTH.md")[0], 0)
        self.assertEqual(self.t("comply", "wugiel", "production/wugiel/WG-0001.md")[0], 0)
        self.assertEqual(self.t("comply", "lead-programmer", "production/wugiel/WG-0001.md")[0], 1)
        rc, _out, err = self.lk("acquire", "PROJECT_TRUTH.md", "--owner", "lead-programmer", "--task", "T")
        self.assertEqual(rc, 1, err)
        self.assertIn("FORBID", err)
        locks = os.path.join(self.root, "production", "locks")
        if os.path.isdir(locks):
            self.assertEqual([n for n in os.listdir(locks) if n.endswith(".lock")], [])
        self.assertEqual(self.lk("acquire", "PROJECT_TRUTH.md", "--owner", "producer", "--task", "T")[0], 0)
        self.assertEqual(self.lk("release", "PROJECT_TRUTH.md", "--owner", "producer")[0], 0)
        rc, _out, err = self.lk("acquire", "Source/Door.cpp", "--owner", "wugiel", "--task", "T")
        self.assertEqual(rc, 1, err)
        self.assertIn("wugiel-does-not-patch", err)
        off = self.lk("acquire", "PROJECT_TRUTH.md", "--owner", "lead-programmer", "--task", "T", env={"CCGS_TRUTH_MODE": "off"})
        self.assertEqual(off[0], 0, off[2])
        ev = json.dumps({"tool_input": {"file_path": os.path.join(self.root, "Source", "Door.cpp")}, "agent_type": "wugiel"})
        rc, _out, err = self.lk("guard", stdin=ev)
        self.assertEqual(rc, 2, err)
        self.assertIn("FORBID", err)
        self.assertEqual(self.t("truth", "check")[0], 0)
        with open(os.path.join(self.root, "PROJECT_TRUTH.md"), "a", encoding="utf-8") as f:
            f.write("\nniezatwierdzone\n")
        self.assertEqual(self.t("truth", "check")[0], 1)
        self.assertEqual(self.t("truth", "approve", "--by", "lead-programmer")[0], 1)
        self.assertEqual(self.t("truth", "check")[0], 1)
        self.assertEqual(self.t("truth", "approve", "--by", "user")[0], 0)
        self.assertEqual(self.t("truth", "check")[0], 0)

    def test_missing_departments_allow(self):
        os.remove(os.path.join(self.root, "production", "team", "departments.json"))
        self.assertEqual(self.t("comply", "lead-programmer", "PROJECT_TRUTH.md")[0], 0)
        self.assertEqual(self.t("validate")[0], 0, self.t("validate")[1])
        self.assertEqual(self.lk("acquire", "PROJECT_TRUTH.md", "--owner", "lead-programmer", "--task", "T")[0], 0)

    def test_kit_truth_engine_and_departments(self):
        rc, out, err = py(TEAM, "--root", KIT, "validate")
        self.assertEqual(rc, 0, out + err)
        rc, _out, err = py(TEAM, "--root", KIT, "truth", "check")
        self.assertEqual(rc, 0, err)
        truth = read(os.path.join(KIT, "PROJECT_TRUTH.md"))
        version = read(os.path.join(KIT, "docs", "engine-reference", "unreal", "VERSION.md"))
        for pin in ("5.7.4", "5.8.4"):
            self.assertIn(pin, version)
            self.assertIn(pin, truth)
        self.assertIn("OBA SILNIKI", truth)
        gap = read(os.path.join(KIT, "production", "gaps", "GAP-001-pin-silnika.md"))
        self.assertIn("status: filled", gap)
        self.assertIn("source: user", gap)
        agents = load(os.path.join(KIT, "production", "team", "hierarchy.json"))["agents"]
        org = load(os.path.join(KIT, "production", "team", "departments.json"))
        seen = []
        for dep in org["departments"].values():
            seen.extend(dep["members"])
        self.assertEqual(sorted(seen), sorted(agents))
        self.assertEqual(len(seen), len(set(seen)))
        self.assertEqual(set(org["directorate"]), {"creative-director", "technical-director", "producer"})
        self.assertEqual(org["departments"]["audio"]["members"], ["audio-director", "sound-designer"])
        self.assertEqual(agents["wugiel"]["reports_to"], ["producer"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
