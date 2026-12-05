#!/usr/bin/env python3
"""tools/ccgs_desk.py — classify, dest sandbox, approve gate."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ccgs_desk as D  # noqa: E402


class CcgsDeskIntake(unittest.TestCase):
    def test_classify_gdd_and_scenario(self):
        self.assertEqual(D.classify("GDD/combat-system.md"), "gdd")
        self.assertEqual(D.classify("docs/scenario.md"), "scenario")
        self.assertEqual(D.classify("Scenariusz/akt1.md"), "scenario")
        self.assertEqual(D.classify("notes/tone.txt"), "extra")

    def test_dest_stays_under_design(self):
        used = set()
        a = D.dest_for("gdd", "Combat System.md", used)
        b = D.dest_for("scenario", "story.md", used)
        c = D.dest_for("extra", "lore notes.md", used)
        self.assertEqual(a, "design/gdd/combat-system.md")
        self.assertEqual(b, "design/scenario/scenario.md")
        self.assertTrue(c.startswith("design/quick-specs/"))

    def test_scan_and_copy_only_approved(self):
        with tempfile.TemporaryDirectory() as t:
            src = Path(t) / "in"
            kit = Path(t) / "kit"
            (src / "gdd").mkdir(parents=True)
            (kit / "design").mkdir(parents=True)
            (src / "gdd" / "combat-system.md").write_text("## Overview\n", encoding="utf-8")
            (src / "scenario.md").write_text("# Scene\n", encoding="utf-8")
            files = D.scan_folder(src)
            roles = {f["role"] for f in files}
            self.assertEqual(roles, {"gdd", "scenario"})
            data = {"files": files, "copied": False}
            ok, reason, unapproved = D.ready_state(data)
            self.assertFalse(ok)
            self.assertEqual(len(unapproved), 2)
            for f in files:
                f["approved"] = True
            n = D.copy_approved(kit, data)
            self.assertEqual(n, 2)
            self.assertTrue((kit / "design" / "gdd" / "combat-system.md").is_file())
            self.assertTrue((kit / "design" / "scenario" / "scenario.md").is_file())

    def test_refuses_dest_escape(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t) / "kit"
            kit.mkdir()
            src = kit / "x.md"
            src.write_text("x", encoding="utf-8")
            data = {"files": [{
                "approved": True,
                "src": str(src),
                "rel": "x.md",
                "dest": "tools/escaped.md",
            }]}
            with self.assertRaises(ValueError):
                D.copy_approved(kit, data)

    def test_extra_ack_note_is_qualitative(self):
        self.assertIn("Token use rises", D.COST_NOTE)
        self.assertNotIn("$", D.COST_NOTE)

    def test_health_probe_import(self):
        import ccgs_load as CL
        self.assertTrue(hasattr(D.Handler, "heavy"))
        self.assertGreaterEqual(CL.MAX_LIVE, 1)

    def test_progress_uses_files_not_tokens(self):
        import studio_status as SS
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t) / "kit"
            (kit / "design" / "gdd").mkdir(parents=True)
            (kit / "design" / "gdd" / "combat-system.md").write_text("## Overview\n", encoding="utf-8")
            m = SS.measure(kit)
            self.assertGreaterEqual(m["documents"], 1)
            self.assertGreaterEqual(m["progress_percent"], 20)
            self.assertIn("not token", m["progress_basis"])


if __name__ == "__main__":
    unittest.main()
