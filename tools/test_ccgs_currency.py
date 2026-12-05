#!/usr/bin/env python3
"""tools/ccgs_currency.py — WYMAGANIA table parse, agent/seat counts, no engine paths."""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ccgs_currency as C  # noqa: E402


class Currency(unittest.TestCase):
    def test_wym_table_is_39(self):
        table = C.wym_table()
        self.assertEqual(len(table), 39)
        self.assertIn("GameplayAbilities", table)
        self.assertIn("PythonScriptPlugin", table)

    def test_agent_and_seat_counts(self):
        self.assertEqual(C.agent_count(), 39)
        self.assertEqual(C.seat_count(), 12)

    def test_catalog_archive_is_not_allowlist(self):
        split = C.catalog_split()
        self.assertEqual(split["catalog"], 557)
        self.assertGreater(split["archive_named_plugin"], 0)
        expanded = set(split["expanded_allowlist"])
        idx = __import__("skill_index").load()
        for name in split["archive_skills"]:
            plug = idx[name]["plugin"]
            self.assertNotIn(plug, expanded, name)

    def test_quick_report_has_no_engine_path(self):
        code, out = C.report(write_status=False, fingerprints=False)
        blob = json.dumps(out)
        self.assertNotIn("Program Files", blob)
        self.assertNotIn("Epic Games", blob)
        self.assertIn(out["verdict"], ("PASS", "FAIL", "NOT ASSESSED"))
        self.assertIn(code, (0, 1, 3))


if __name__ == "__main__":
    unittest.main()
