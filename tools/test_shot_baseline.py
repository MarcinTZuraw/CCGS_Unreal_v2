#!/usr/bin/env python3
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shot_baseline as S  # noqa: E402

PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000a4944415478da63000100000500010d0a2db40000000049454e44ae426082"
)


class ShotBaseline(unittest.TestCase):
    def test_pin_compare_and_refuse_agent(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t) / "kit"
            (kit / ".claude").mkdir(parents=True)
            (kit / "project.yaml").write_text("engine:\n  version: \"5.7\"\n", encoding="utf-8")
            png = kit / "shot.png"
            png.write_bytes(PNG)
            self.assertEqual(S.main(["pin", "--file", str(png), "--map", "/Game/X", "--engine", "5.7", "--by", "agent", "--root", str(kit)]), 3)
            self.assertEqual(S.main(["pin", "--file", str(png), "--map", "/Game/X", "--engine", "5.7", "--by", "user", "--root", str(kit)]), 0)
            self.assertEqual(S.main(["compare", "--file", str(png), "--root", str(kit)]), 0)
            other = kit / "other.png"
            other.write_bytes(PNG)
            self.assertEqual(S.main(["compare", "--file", str(other), "--root", str(kit)]), 3)


if __name__ == "__main__":
    unittest.main()
