#!/usr/bin/env python3
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import prod_snapshot as P  # noqa: E402


class ProdSnapshot(unittest.TestCase):
    def test_snapshot_restore_park(self):
        with tempfile.TemporaryDirectory() as t:
            kit = Path(t) / "kit"
            (kit / ".claude").mkdir(parents=True)
            (kit / "project.yaml").write_text("x: 1\n", encoding="utf-8")
            (kit / "production" / "journal").mkdir(parents=True)
            (kit / "production" / "journal" / "x.md").write_text("j", encoding="utf-8")
            self.assertEqual(P.main(["snapshot", "--root", str(kit)]), 3)
            self.assertEqual(P.main(["snapshot", "--by", "user", "--root", str(kit)]), 0)
            tars = list((kit / "backups").glob("prod-*.tar"))
            self.assertEqual(len(tars), 1)
            stamp = tars[0].stem.replace("prod-", "")
            self.assertEqual(P.main(["restore", "--id", stamp, "--by", "user", "--root", str(kit)]), 0)
            dest = kit / "_DO_USUNIECIA" / ("restore-" + tars[0].stem)
            self.assertTrue(dest.is_dir())
            self.assertTrue((kit / "production" / "journal" / "x.md").is_file())


if __name__ == "__main__":
    unittest.main()
