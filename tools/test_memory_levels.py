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
                             "--text", "Zły próg słyszalności przy barku NPC.")[0], 0)
        self.assertEqual(run(self.root, "note", "personal", "--agent", "ai-programmer", "--kind", "experience",
                             "--text", "Drzewo zachowań czyta tylko własne blackboard keys.")[0], 0)
        self.assertEqual(run(self.root, "note", "team", "--agent", "gameplay-programmer", "--kind", "knowledge",
                             "--text", "Dział kodu trzyma kontrakt blackboardu w src/ai.")[0], 0)
        self.assertEqual(run(self.root, "note", "team", "--agent", "ai-programmer", "--kind", "agreement",
                             "--text", "Audio NPC tylko po grant od audio-director.")[0], 0)
        self.assertEqual(run(self.root, "note", "project", "--agent", "technical-director", "--kind", "problem",
                             "--text", "Brak wpisu o stanie sektora w dzienniku.")[0], 0)
        self.assertEqual(run(self.root, "journal", "ai-programmer", "Bark NPC bez cue.", "--kind", "blocker")[0], 0)
        self.assertEqual(run(self.root, "journal", "ai-programmer", "Wrócić do blackboardu.", "--kind", "next")[0], 0)
        self.assertEqual(run(self.root, "journal", "technical-director", "Silnik zostaje na 5.8.", "--kind", "decision")[0], 0)
        text = self.briefing()
        self.assertIn("## Poziom 1 — pamięć osobista", text)
        self.assertIn("## Poziom 2 — pamięć zespołu (lead-programmer)", text)
        self.assertIn("## Poziom 3 — pamięć centralna projektu", text)
        # the agent's domain comes from production/team/hierarchy.json (English in the merged kit)
        with open(os.path.join(KIT, "production", "team", "hierarchy.json"), encoding="utf-8") as f:
            domain = json.load(f)["agents"]["ai-programmer"]["domain"]
        self.assertIn(domain, text)
        self.assertIn("Zły próg słyszalności przy barku NPC.", text)
        self.assertIn("Bark NPC bez cue.", text)
        self.assertIn("Wrócić do blackboardu.", text)
        self.assertIn("Drzewo zachowań czyta tylko własne blackboard keys.", text)
        self.assertIn("Dział kodu trzyma kontrakt blackboardu w src/ai.", text)
        self.assertIn("Audio NPC tylko po grant od audio-director.", text)
        self.assertIn("Brak wpisu o stanie sektora w dzienniku.", text)
        self.assertIn("Silnik zostaje na 5.8.", text)
        self.assertIn("Silnik: Unreal 5.8 (project.yaml).", text)
        self.assertIn("brak katalogu docs/architecture", text)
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
        self.assertNotIn("brak katalogu docs/architecture", text)

    def test_bad_kind_and_unknown_team_agent_exit_2(self):
        rc, _, err = run(self.root, "note", "personal", "--agent", "ai-programmer", "--kind", "nope", "--text", "x")
        self.assertEqual(rc, 2, err)
        rc, _, err = run(self.root, "note", "team", "--agent", "not-an-agent", "--kind", "knowledge", "--text", "x")
        self.assertEqual(rc, 2, err)
        self.assertFalse(os.path.isdir(os.path.join(self.root, "production", "memory", "notes", "team")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
