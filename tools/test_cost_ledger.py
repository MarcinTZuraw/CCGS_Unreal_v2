#!/usr/bin/env python3
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cost_ledger as C  # noqa: E402


class CostLedger(unittest.TestCase):
    def test_add_report(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t) / "kit"
            (kit / ".claude").mkdir(parents=True)
            (kit / "project.yaml").write_text("x: 1\n", encoding="utf-8")
            self.assertEqual(C.main(["add", "--usd", "1.5", "--root", str(kit)]), 3)
            self.assertEqual(C.main(["add", "--usd", "1.5", "--by", "user", "--note", "week", "--root", str(kit)]), 0)
            self.assertEqual(C.main(["report", "--root", str(kit)]), 0)


if __name__ == "__main__":
    unittest.main()
