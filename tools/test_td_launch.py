#!/usr/bin/env python3
"""tools/td_launch.py — START blocked until TD research then update."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import td_launch as T  # noqa: E402


def kit():
    d = Path(tempfile.mkdtemp())
    (d / "project.yaml").write_text("engine:\n  version: \"5.7\"\n", encoding="utf-8")
    (d / ".claude").mkdir()
    return d


class TdLaunch(unittest.TestCase):
    def test_blocked_until_research_and_update(self):
        k = kit()
        code, data = T.allow_start(k)
        self.assertEqual(code, 3)
        self.assertFalse(data["start_allowed"])
        with self.assertRaises(ValueError):
            T.record_research(k, "producer", "notes", ["https://example.invalid/a"])
        with self.assertRaises(ValueError):
            T.record_research(k, "technical-director", "", ["https://example.invalid/a"])
        with self.assertRaises(ValueError):
            T.record_update(k, "technical-director", "none")
        T.record_research(
            k, "technical-director",
            "Checked Epic 5.7 and 5.8 plugin notes; no allowlist change.",
            ["https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7"],
        )
        code, data = T.allow_start(k)
        self.assertEqual(code, 3)
        T.record_update(k, "technical-director", "none", run_currency=False)
        code, data = T.allow_start(k)
        self.assertEqual(code, 0)
        self.assertTrue(data["start_allowed"])
        self.assertEqual(data["research"]["by"], "technical-director")
        self.assertEqual(data["update"]["kind"], "none")
        blob = json.dumps(data)
        self.assertNotIn("Program Files", blob)

    def test_research_clears_update(self):
        k = kit()
        T.record_research(k, "technical-director", "first", ["https://example.invalid/a"])
        T.record_update(k, "technical-director", "none", run_currency=False)
        self.assertTrue(T.load(k)["start_allowed"])
        T.record_research(k, "technical-director", "second pass", ["https://example.invalid/b"])
        self.assertFalse(T.load(k)["start_allowed"])

    def test_cli_allow_start(self):
        k = kit()
        self.assertEqual(T.main(["--root", str(k), "allow-start"]), 3)


if __name__ == "__main__":
    unittest.main()
