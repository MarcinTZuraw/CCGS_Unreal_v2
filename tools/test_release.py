import os
import subprocess
import sys
import tempfile
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "build_release.py")


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="rel out ")
        cls.r = subprocess.run([sys.executable, SCRIPT, "--out", cls.tmp.name, "--verify"], capture_output=True, text=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_build_and_clean_install_verify(self):
        self.assertEqual(self.r.returncode, 0, self.r.stdout + self.r.stderr)
        self.assertIn("verify OK", self.r.stdout)

    def test_checksum_file_and_exclusions(self):
        names = os.listdir(self.tmp.name)
        zips = [n for n in names if n.endswith(".zip")]
        self.assertEqual(len(zips), 1)
        self.assertIn("SHA256SUMS", names)
        with zipfile.ZipFile(os.path.join(self.tmp.name, zips[0])) as z:
            bad = [n for n in z.namelist() if "/.git/" in n or "/dist/" in n or "project.local.yaml" in n or "_wylaczone" in n or n.endswith(".lck")]
            self.assertEqual(bad, [])
            self.assertTrue(any(n.endswith("/LICENSE") for n in z.namelist()))
            self.assertTrue(any(n.endswith("/THIRD_PARTY_NOTICES.md") for n in z.namelist()))


class SaleEditionTests(unittest.TestCase):
    ROOT = os.path.dirname(HERE)
    UPSTREAM = ("buymeacoffee", "github.com/sponsors", "donchitos3", "github: Donchitos")

    def read(self, rel):
        with open(os.path.join(self.ROOT, rel), encoding="utf-8", errors="replace") as f:
            return f.read()

    def test_no_upstream_donation_or_report_links_in_sale_files(self):
        for rel in ("README.md", "README-PRODUCT.md", "SECURITY.md", ".github/FUNDING.yml", "SUPPORT.md"):
            t = self.read(rel)
            for bad in self.UPSTREAM:
                self.assertNotIn(bad, t, rel)
        self.assertNotIn("Donchitos/Claude-Code-Game-Studios/security", self.read("SECURITY.md"))
        self.assertNotIn("Donchitos/Claude-Code-Game-Studios/issues", self.read("README.md"))
        self.assertIn("<set before sale", self.read("SECURITY.md"))
        self.assertIn("<set before sale", self.read(".github/FUNDING.yml"))

    def test_mit_attribution_kept(self):
        self.assertIn("Donchitos", self.read("LICENSE"))
        self.assertIn("Donchitos", self.read("THIRD_PARTY_NOTICES.md"))
        rp = self.read("README-PRODUCT.md")
        self.assertIn("Based on [Claude Code Game Studios](https://github.com/Donchitos/Claude-Code-Game-Studios)", rp)

    def test_branding_name_and_disclaimers(self):
        import json
        b = json.loads(self.read("branding.json"))
        self.assertEqual(b["sale_name"], "CCGS for UE")
        self.assertIn("Epic Games", b["disclaimer_en"])
        self.assertIn("Anthropic", b["disclaimer_en"])
        self.assertNotIn("LICENSE", b["files"])
        self.assertNotIn("THIRD_PARTY_NOTICES.md", b["files"])


if __name__ == "__main__":
    unittest.main()
