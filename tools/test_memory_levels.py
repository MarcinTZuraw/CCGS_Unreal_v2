#!/usr/bin/env python3
"""Tests for the three memory levels. Temp sandbox only. Usage: python tools/test_memory_levels.py"""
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


def run(root, *args):
    e = dict(os.environ)
    e.pop("CCGS_AGENT", None)
    p = subprocess.run([sys.executable, TEAM, "--root", root] + list(args), capture_output=True, env=e)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


class MemoryLevelTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, ".claude"))
        os.makedirs(os.path.join(self.root, "production", "team"))
        shutil.copy(os.path.join(KIT, "production", "team", "hierarchy.json"),
                    os.path.join(self.root, "production", "team", "hierarchy.json"))
        with open(os.path.join(self.root, "project.yaml"), "w", encoding="utf-8", newline="\n") as f:
            f.write('engine:\n  name: "Unreal"\n  version: "5.8"\n')

    def tearDown(self):
        self.tmp.cleanup()

    def briefing(self):
        rc, out, err = run(self.root, "briefing", "ai-programmer")
        self.assertEqual(rc, 0, err)
        self.assertIn("production/memory/briefing/ai-programmer.md", out)
        fp = os.path.join(self.root, "production", "memory", "briefing", "ai-programmer.md")
        with open(fp, encoding="utf-8") as f:
            return f.read()

    def test_three_levels_from_notes_journal_and_hierarchy(self):
        self.assertEqual(run(self.root, "note", "personal", "--agent", "ai-programmer", "--kind", "mistake",
                             "--text", "The hearing threshold on the NPC bark is wrong.")[0], 0)
        self.assertEqual(run(self.root, "note", "personal", "--agent", "ai-programmer", "--kind", "experience",
                             "--text", "The behavior tree reads only its own blackboard keys.")[0], 0)
        self.assertEqual(run(self.root, "note", "team", "--agent", "gameplay-programmer", "--kind", "knowledge",
                             "--text", "The code department keeps the blackboard contract in src/ai.")[0], 0)
        self.assertEqual(run(self.root, "note", "team", "--agent", "ai-programmer", "--kind", "agreement",
                             "--text", "NPC audio only after a grant from audio-director.")[0], 0)
        self.assertEqual(run(self.root, "note", "project", "--agent", "technical-director", "--kind", "problem",
                             "--text", "No sector-state entry in the journal.")[0], 0)
        self.assertEqual(run(self.root, "journal", "ai-programmer", "NPC bark has no cue.", "--kind", "blocker")[0], 0)
        self.assertEqual(run(self.root, "journal", "ai-programmer", "Return to the blackboard.", "--kind", "next")[0], 0)
        self.assertEqual(run(self.root, "journal", "technical-director", "The engine stays on 5.8.", "--kind", "decision")[0], 0)
        text = self.briefing()
        self.assertIn("## Level 1 — personal memory", text)
        self.assertIn("## Level 2 — team memory (lead-programmer)", text)
        self.assertIn("## Level 3 — project memory", text)
        # the agent's domain comes from production/team/hierarchy.json (English in the merged kit)
        with open(os.path.join(KIT, "production", "team", "hierarchy.json"), encoding="utf-8") as f:
            domain = json.load(f)["agents"]["ai-programmer"]["domain"]
        self.assertIn(domain, text)
        self.assertIn("The hearing threshold on the NPC bark is wrong.", text)
        self.assertIn("NPC bark has no cue.", text)
        self.assertIn("Return to the blackboard.", text)
        self.assertIn("The behavior tree reads only its own blackboard keys.", text)
        self.assertIn("The code department keeps the blackboard contract in src/ai.", text)
        self.assertIn("NPC audio only after a grant from audio-director.", text)
        self.assertIn("No sector-state entry in the journal.", text)
        self.assertIn("The engine stays on 5.8.", text)
        self.assertIn("Engine: Unreal 5.8 (project.yaml).", text)
        self.assertIn("no docs/architecture directory", text)
        self.assertNotIn("NPC_Controller", text)
        self.assertIn("git worktree", text)
        rc, out, err = run(self.root, "memory")
        self.assertEqual(rc, 0, err)
        with open(os.path.join(self.root, "production", "memory", "previous-day.md"), encoding="utf-8") as f:
            prev = f.read()
        self.assertIn("Previous-day memory", prev)

    def test_architecture_names_only_files_that_exist(self):
        os.makedirs(os.path.join(self.root, "docs", "architecture"))
        with open(os.path.join(self.root, "docs", "architecture", "overview.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("# overview\n")
        text = self.briefing()
        self.assertIn("overview.md", text)
        self.assertNotIn("no docs/architecture directory", text)

    def test_bad_kind_and_unknown_team_agent_exit_2(self):
        rc, _, err = run(self.root, "note", "personal", "--agent", "ai-programmer", "--kind", "nope", "--text", "x")
        self.assertEqual(rc, 2, err)
        rc, _, err = run(self.root, "note", "team", "--agent", "not-an-agent", "--kind", "knowledge", "--text", "x")
        self.assertEqual(rc, 2, err)
        self.assertFalse(os.path.isdir(os.path.join(self.root, "production", "memory", "notes", "team")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
