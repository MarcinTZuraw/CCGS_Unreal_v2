#!/usr/bin/env python3
"""tools/week_desk.py — no engine. Spec: docs/STUDIO-WEEK-PRO.md function 1."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import week_desk as W  # noqa: E402


class WeekDesk(unittest.TestCase):
    def _kit(self, tmp):
        root = Path(tmp) / "kit"
        (root / ".claude").mkdir(parents=True)
        (root / "project.yaml").write_text("name: T\nengine:\n  version: \"5.7\"\n", encoding="utf-8")
        (root / "production" / "gaps").mkdir(parents=True)
        (root / "production" / "sprints").mkdir(parents=True)
        (root / "production" / "session-state").mkdir(parents=True)
        return root

    def test_missing_root_is_exit_3(self):
        with tempfile.TemporaryDirectory() as t:
            code = W.main(["--root", t, "--json"])
            self.assertEqual(code, 3)

    def test_empty_kit_writes_not_assessed_and_exit_0(self):
        with tempfile.TemporaryDirectory() as t:
            root = self._kit(t)
            out = root / "production" / "session-state" / "week-desk.txt"
            code = W.main(["--root", str(root), "--out", str(out), "--json"])
            self.assertEqual(code, 0)
            text = out.read_text(encoding="utf-8")
            self.assertIn("CCGS week desk", text)
            self.assertIn("NOT ASSESSED", text)
            self.assertIn("production/STOP: absent", text)
            self.assertLessEqual(text.count("\n"), 40)
            self.assertTrue(out.is_file())

    def test_stop_and_open_gap_and_sprint_are_named(self):
        with tempfile.TemporaryDirectory() as t:
            root = self._kit(t)
            (root / "production" / "STOP").write_text("reason: test\n", encoding="utf-8")
            (root / "production" / "gaps" / "GAP-0001.md").write_text(
                "---\nid: GAP-0001\nstatus: open\nowner: producer\n---\nneed a pin\n", encoding="utf-8")
            (root / "production" / "sprints" / "sprint-001.md").write_text("# Sprint 1\n", encoding="utf-8")
            out = Path(t) / "desk.txt"
            buf = __import__("io").StringIO()
            from contextlib import redirect_stdout
            with redirect_stdout(buf):
                code = W.main(["--root", str(root), "--out", str(out), "--json"])
            self.assertEqual(code, 0)
            obj = json.loads(buf.getvalue())
            self.assertTrue(obj["ok"])
            self.assertTrue(obj["data"]["stop_file"]["present"])
            self.assertGreaterEqual(obj["data"]["gaps"]["count"], 1)
            self.assertEqual(obj["data"]["sprint"]["name"], "sprint-001.md")
            text = out.read_text(encoding="utf-8")
            self.assertIn("STOP: present", text)
            self.assertIn("GAP-0001", text)
            self.assertIn("sprint-001.md", text)

    def test_json_ok_when_project_is_red(self):
        with tempfile.TemporaryDirectory() as t:
            root = self._kit(t)
            (root / "production" / "STOP").write_text("x", encoding="utf-8")
            buf = __import__("io").StringIO()
            from contextlib import redirect_stdout
            with redirect_stdout(buf):
                code = W.main(["--root", str(root), "--json"])
            self.assertEqual(code, 0)
            obj = json.loads(buf.getvalue())
            self.assertTrue(obj["ok"])
            self.assertEqual(obj["code"], 0)

    def test_saved_ccgs_omitted_without_local_yaml(self):
        with tempfile.TemporaryDirectory() as t:
            root = self._kit(t)
            text, data = W.build_report(root)
            self.assertIsNone(data["saved_ccgs"]["log"])
            self.assertIn("NOT ASSESSED", text)

    def test_saved_ccgs_names_newest_file(self):
        with tempfile.TemporaryDirectory() as t:
            root = self._kit(t)
            game = Path(t) / "Game"
            up = game / "Game.uproject"
            logdir = game / "Saved" / "CCGS" / "5.7-build-1"
            logdir.mkdir(parents=True)
            (logdir / "ubt.log").write_text("ok\n", encoding="utf-8")
            up.write_text("{}", encoding="utf-8")
            (root / "project.local.yaml").write_text(
                "engine:\n  project_5_7: '%s'\n" % str(up).replace("\\", "/"), encoding="utf-8")
            text, data = W.build_report(root)
            self.assertEqual(data["saved_ccgs"]["log"], "Saved/CCGS/5.7-build-1/ubt.log")
            self.assertIn("Saved/CCGS", text)


if __name__ == "__main__":
    unittest.main()
