#!/usr/bin/env python3
"""The seven Agent Skill packages stay loadable and their scripts keep the gates."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable

PACKAGES = {
    "ue5-cpp-programmer": "UE5_CPP_PROGRAMMER",
    "ue5-blueprint-specialist": "UE5_BLUEPRINT_SPECIALIST",
    "blender-city-builder": "BLENDER_CITY_BUILDER",
    "npc-ai-engineer": "NPC_AI_ENGINEER",
    "world-optimization": "WORLD_OPTIMIZATION",
    "lore-guard": "LORE_GUARD",
    "wugiel-testing-protocol": "WU GIEL_TESTING_PROTOCOL",
}


def run(script, *args):
    # UTF-8 both ways: on Windows the parent would otherwise decode the child's UTF-8 output with the ANSI code page
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run([PY, str(script), *args], cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env)


class AgentSkillTests(unittest.TestCase):
    def test_packages_match_the_spec_names(self):
        for name, token in PACKAGES.items():
            skill = ROOT / ".claude" / "skills" / name
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("name: %s" % name, text)
            self.assertIn(token, text)
            self.assertIn("references/", text)
            self.assertTrue((skill / "scripts").is_dir(), name)
            self.assertNotIn(b"\r", (skill / "SKILL.md").read_bytes(), name)

    def test_pins_stay_574_and_584(self):
        proc = run(ROOT / ".claude/skills/ue5-cpp-programmer/scripts/pin.py")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Unreal Engine 5.7.4 and Unreal Engine 5.8.4", proc.stdout)
        self.assertIn("not the pin", proc.stdout)

    def test_blueprint_auto_approve_stays_off(self):
        proc = run(ROOT / ".claude/skills/ue5-blueprint-specialist/scripts/consent.py")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("false", proc.stdout)

    def test_city_builder_refuses_a_sector_list(self):
        ok = run(ROOT / ".claude/skills/blender-city-builder/scripts/scope.py")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("Osiem sektorów", ok.stdout)
        refused = run(ROOT / ".claude/skills/blender-city-builder/scripts/scope.py", "--list-sectors")
        self.assertEqual(refused.returncode, 1)
        self.assertNotIn("Sector_01", refused.stdout)

    def test_npc_audio_needs_an_agreement_file(self):
        script = ROOT / ".claude/skills/npc-ai-engineer/scripts/audio_path.py"
        outside = run(script, "--path", "src/ai/npc.cpp")
        self.assertEqual(outside.returncode, 0, outside.stderr)
        blocked = run(script, "--path", "design/audio/cue.wav")
        self.assertEqual(blocked.returncode, 1)
        folder = ROOT / "production" / "agreements"
        folder.mkdir(parents=True, exist_ok=True)
        fd, name = tempfile.mkstemp(prefix="AG-skill-", suffix=".json", dir=str(folder))
        os.close(fd)
        rel = str(Path(name).relative_to(ROOT)).replace("\\", "/")
        try:
            allowed = run(script, "--path", "Content/Audio/Voice.uasset", "--agreement", rel)
            self.assertEqual(allowed.returncode, 0, allowed.stderr)
        finally:
            os.remove(name)

    def test_world_budget_needs_a_file(self):
        script = ROOT / ".claude/skills/world-optimization/scripts/budget.py"
        missing = run(script)
        self.assertEqual(missing.returncode, 2)
        absent = run(script, "--source", "production/qa/perf/no-such-capture.txt")
        self.assertEqual(absent.returncode, 1)
        quoted = run(script, "--source", "PROJECT_TRUTH.md")
        self.assertEqual(quoted.returncode, 0, quoted.stderr)
        self.assertIn("PROJECT_TRUTH.md", quoted.stdout)

    def test_lore_guard_does_not_invent_text(self):
        script = ROOT / ".claude/skills/lore-guard/scripts/guard.py"
        blocked = run(script, "--path", "design/narrative/kanon.md")
        self.assertEqual(blocked.returncode, 1)
        self.assertNotIn("Był sobie", blocked.stdout)
        allowed = run(script, "--path", "design/narrative/kanon.md", "--source", "user")
        self.assertEqual(allowed.returncode, 0, allowed.stderr)
        other = run(script, "--path", "src/Door.cpp")
        self.assertEqual(other.returncode, 0, other.stderr)

    def test_wugiel_report_needs_four_proposals_and_does_not_write(self):
        script = ROOT / ".claude/skills/wugiel-testing-protocol/scripts/proposals.py"
        before = set((ROOT / "production" / "wugiel").glob("WG-*.json"))
        short = run(script, "--scenario", "scenariusz", "--defect", "defekt", "--proposal", "a", "--proposal", "b", "--proposal", "c")
        self.assertEqual(short.returncode, 1)
        four = run(
            script, "--scenario", "scenariusz", "--defect", "defekt",
            "--proposal", "a", "--proposal", "b", "--proposal", "c", "--proposal", "d",
        )
        self.assertEqual(four.returncode, 0, four.stderr)
        self.assertIn("not written", four.stdout)
        self.assertEqual(set((ROOT / "production" / "wugiel").glob("WG-*.json")), before)


if __name__ == "__main__":
    unittest.main()
