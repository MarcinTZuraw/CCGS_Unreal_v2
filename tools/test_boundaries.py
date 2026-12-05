#!/usr/bin/env python3
"""Responsibility boundaries. Temp sandboxes only. python tools/test_boundaries.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
LOCKS = os.path.join(HERE, "locks.py")
TEAM = os.path.join(HERE, "team.py")


def py(script, *args, cwd=None, stdin=None, env=None):
    e = dict(os.environ)
    e.pop("CCGS_AGENT", None)
    e.pop("CCGS_LOCK_MODE", None)
    e.pop("CCGS_BOUNDARY_MODE", None)
    e.update(env or {})
    data = stdin.encode("utf-8") if isinstance(stdin, str) else stdin
    p = subprocess.run([sys.executable, script] + list(args), capture_output=True, cwd=cwd, env=e, input=data)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def run(root, *args, stdin=None, env=None):
    return py(LOCKS, "--root", root, *args, stdin=stdin, env=env)


def team(root, *args):
    return py(TEAM, "--root", root, *args)


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="boundary test ")
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, "production", "team"))
        shutil.copy(os.path.join(KIT, "production", "team", "hierarchy.json"),
                    os.path.join(self.root, "production", "team", "hierarchy.json"))
        shutil.copy(os.path.join(KIT, "production", "team", "boundaries.json"),
                    os.path.join(self.root, "production", "team", "boundaries.json"))
        for agent in ("technical-director", "narrative-director", "audio-director", "ai-programmer", "gameplay-programmer"):
            os.makedirs(os.path.join(self.root, "production", "team", agent, "inbox"))
            os.makedirs(os.path.join(self.root, "production", "team", agent, "outbox"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_cpp_cannot_lock_story_docs(self):
        rc, out, err = run(self.root, "acquire", "design/narrative/akt-ii.md", "--owner", "gameplay-programmer", "--task", "T")
        self.assertEqual(rc, 1)
        self.assertIn("FORBIDDEN", err)
        self.assertNotIn("CREATED", out)
        self.assertIn("technical-director", err)
        board = open(os.path.join(self.root, "production", "impacts", "_BOARD.md"), encoding="utf-8").read()
        self.assertIn("gameplay-programmer", board)
        self.assertIn("forbid", board)
        self.assertIn("the whole project", board)
        notes = os.listdir(os.path.join(self.root, "production", "team", "technical-director", "inbox"))
        self.assertTrue(any(n.endswith(".md") for n in notes))
        self.assertTrue(any(n.endswith(".md") for n in os.listdir(os.path.join(self.root, "production", "team", "narrative-director", "inbox"))))
        rc2, _, err2 = run(self.root, "acquire", "design/narrative/akt-ii.md", "--owner", "unreal-specialist", "--task", "T")
        self.assertEqual(rc2, 1, err2)
        self.assertIn("FORBIDDEN", err2)
        run(self.root, "acquire", "design/narrative/akt-ii.md", "--owner", "gameplay-programmer", "--task", "T")
        ims = [n for n in os.listdir(os.path.join(self.root, "production", "impacts")) if n.startswith("IM-")]
        self.assertEqual(len(ims), 2)  # one row per agent; a repeat the same day does not add a third

    def test_cpp_still_locks_code_and_story_owner_locks_docs(self):
        self.assertEqual(run(self.root, "acquire", "src/gameplay/Hero.cpp", "--owner", "gameplay-programmer", "--task", "T")[0], 0)
        self.assertEqual(run(self.root, "acquire", "design/narrative/akt-ii.md", "--owner", "narrative-director", "--task", "T")[0], 0)
        self.assertEqual(run(self.root, "acquire", "design/narrative/lore.md", "--owner", "ue-blueprint-specialist", "--task", "T")[0], 0)

    def test_refuse_is_all_or_nothing(self):
        rc, _, err = run(self.root, "acquire", "src/gameplay/A.cpp", "design/narrative/x.md", "--owner", "gameplay-programmer", "--task", "T")
        self.assertEqual(rc, 1, err)
        self.assertIn("FORBIDDEN", err)
        self.assertEqual(run(self.root, "status", "src/gameplay/A.cpp")[0], 0)

    def test_npc_audio_needs_agreement_then_grant_allows_write(self):
        rc, _, err = run(self.root, "acquire", "design/audio/sfx/bark.md", "--owner", "ai-programmer", "--task", "STORY-4")
        self.assertEqual(rc, 1)
        self.assertIn("AGREEMENT", err)
        self.assertEqual(run(self.root, "acquire", "src/ai/Npc.cpp", "--owner", "ai-programmer", "--task", "STORY-4")[0], 0)
        self.assertEqual(run(self.root, "acquire", "design/audio/sfx/bark.md", "--owner", "audio-director", "--task", "MIX")[0], 0)
        rc, out, err = team(self.root, "boundary", "request", "--from", "ai-programmer", "--with", "narrative-director",
                            "--path", "design/audio/sfx/bark.md", "--task", "STORY-4", "--summary", "not this owner")
        self.assertEqual(rc, 2, err)
        rc, out, err = team(self.root, "boundary", "request", "--from", "ai-programmer", "--with", "audio-director",
                            "--path", "design/audio/sfx/bark.md", "--task", "STORY-4", "--summary", "The NPC needs an attack cue")
        self.assertEqual(rc, 0, err)
        self.assertIn("AG-0001", out)
        rc, _, err = team(self.root, "boundary", "grant", "AG-0001", "--by", "ai-programmer")
        self.assertEqual(rc, 2, err)
        rc, out, err = team(self.root, "boundary", "grant", "AG-0001", "--by", "audio-director")
        self.assertEqual(rc, 0, err)
        self.assertIn("GRANTED", out)
        self.assertEqual(run(self.root, "release", "design/audio/sfx/bark.md", "--owner", "audio-director")[0], 0)
        rc, out, err = run(self.root, "acquire", "design/audio/sfx/bark.md", "--owner", "ai-programmer", "--task", "STORY-4")
        self.assertEqual(rc, 0, err + out)
        self.assertIn("CREATED", out)
        board = open(os.path.join(self.root, "production", "impacts", "_BOARD.md"), encoding="utf-8").read()
        self.assertIn("granted", board)
        self.assertIn("write", board)
        # a sibling cue was not in the grant
        rc, _, err = run(self.root, "acquire", "design/audio/sfx/other.md", "--owner", "ai-programmer", "--task", "STORY-4")
        self.assertEqual(rc, 1)
        self.assertIn("AGREEMENT", err)

    def test_expired_grant_blocks_again(self):
        team(self.root, "boundary", "request", "--from", "ai-programmer", "--with", "audio-director",
             "--path", "Content/Audio/", "--task", "T", "--summary", "the whole bank for this task")
        team(self.root, "boundary", "grant", "AG-0001", "--by", "audio-director")
        fp = os.path.join(self.root, "production", "agreements", "AG-0001.json")
        doc = json.load(open(fp, encoding="utf-8"))
        doc["expires"] = "2000-01-01T00:00:00Z"
        json.dump(doc, open(fp, "w", encoding="utf-8"))
        rc, _, err = run(self.root, "acquire", "Content/Audio/Bark.uasset", "--owner", "ai-programmer", "--task", "T")
        self.assertEqual(rc, 1, err)
        self.assertIn("AGREEMENT", err)

    def test_guard_blocks_known_cpp_even_when_locks_are_off(self):
        path = os.path.join(self.root, "design", "narrative", "akt.md")
        ev = json.dumps({"tool_name": "Edit", "agent_type": "engine-programmer", "tool_input": {"file_path": path}})
        rc, _, err = run(self.root, "guard", stdin=ev, env={"CCGS_LOCK_MODE": "off"})
        self.assertEqual(rc, 2, err)
        self.assertIn("FORBIDDEN", err)
        rc, _, _ = run(self.root, "guard", stdin=json.dumps({"tool_input": {"file_path": path}}), env={"CCGS_LOCK_MODE": "off"})
        self.assertEqual(rc, 0)  # caller unknown: same limit as the lock guard
        rc, _, _ = run(self.root, "guard", stdin=ev, env={"CCGS_BOUNDARY_MODE": "off", "CCGS_LOCK_MODE": "off"})
        self.assertEqual(rc, 0)

    def test_discipline_alone_is_enough(self):
        doc = json.load(open(os.path.join(self.root, "production", "team", "boundaries.json"), encoding="utf-8"))
        for rule in doc["rules"]:
            if rule["id"] == "cpp-no-story-docs":
                rule["agents"] = []
        json.dump(doc, open(os.path.join(self.root, "production", "team", "boundaries.json"), "w", encoding="utf-8"))
        rc, out, err = team(self.root, "boundary", "check", "lead-programmer", "design/narrative/world.md")
        self.assertEqual(rc, 1)
        self.assertIn("FORBIDDEN", out)

    def test_corrupt_rules_fail_closed_on_acquire(self):
        with open(os.path.join(self.root, "production", "team", "boundaries.json"), "w", encoding="utf-8") as f:
            f.write("{oops")
        rc, _, err = run(self.root, "acquire", "src/gameplay/A.cpp", "--owner", "gameplay-programmer", "--task", "T")
        self.assertEqual(rc, 2, err)
        self.assertIn("boundaries.json", err)

    def test_impacts_command_names_the_project_effect(self):
        run(self.root, "acquire", "design/narrative/akt.md", "--owner", "ui-programmer", "--task", "T")
        rc, out, err = team(self.root, "boundary", "impacts")
        self.assertEqual(rc, 0, err)
        self.assertIn("ui-programmer", out)
        self.assertIn("narrative-director", out)
        self.assertIn("technical director", out)

    def test_shipped_rules_validate(self):
        rc, out, err = py(TEAM, "--root", KIT, "validate")
        self.assertEqual(rc, 0, out + err)


if __name__ == "__main__":
    unittest.main()
