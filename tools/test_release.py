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
            self.assertTrue(any(n.endswith("/NOTICE") for n in z.namelist()))
            self.assertTrue(any(n.endswith("/THIRD_PARTY_NOTICES.md") for n in z.namelist()))

    def test_kit_exclude_files_not_in_template(self):
        # W6: the studio's own gaps and the P.P. canon carry `kit: exclude` and must not reach a new game's template.
        sys.path.insert(0, HERE)
        import build_release
        root = os.path.dirname(HERE)
        marked = [os.path.relpath(os.path.join(r, f), root).replace(os.sep, "/")
                  for r, ds, fs in os.walk(root) if "/.git" not in r.replace(os.sep, "/") + "/"
                  for f in fs if build_release.kit_excluded(os.path.join(r, f))]
        self.assertTrue(any(m.startswith("production/gaps/GAP-") for m in marked), marked)
        zips = [n for n in os.listdir(self.tmp.name) if n.endswith(".zip")]
        with zipfile.ZipFile(os.path.join(self.tmp.name, zips[0])) as z:
            names = {n.split("/", 1)[1] for n in z.namelist() if "/" in n}
        self.assertEqual([m for m in marked if m in names], [])
        self.assertIn("production/gaps/GAP-001-pin-silnika.md", names)  # the closed engine-pin decision stays
        self.assertIn(".claude/docs/templates/narrative-canon.md", names)


class SaleEditionTests(unittest.TestCase):
    ROOT = os.path.dirname(HERE)
    UPSTREAM = ("buymeacoffee", "github.com/sponsors", "github.com/")

    def read(self, rel):
        with open(os.path.join(self.ROOT, rel), encoding="utf-8", errors="replace") as f:
            return f.read()

    def test_no_upstream_donation_or_report_links_in_sale_files(self):
        for rel in ("README.md", "README-PRODUCT.md", "SECURITY.md", ".github/FUNDING.yml", "SUPPORT.md"):
            t = self.read(rel)
            for bad in self.UPSTREAM:
                self.assertNotIn(bad, t, rel)
        self.assertNotIn("Claude Code Game Studios/security", self.read("SECURITY.md"))
        self.assertNotIn("Claude Code Game Studios/issues", self.read("README.md"))
        self.assertIn("<set before sale", self.read("SECURITY.md"))
        self.assertIn("<set before sale", self.read(".github/FUNDING.yml"))

    def test_mit_attribution_kept(self):
        lic = self.read("LICENSE")
        self.assertIn("MIT License", lic)
        self.assertIn("Copyright (c) 2026 CCGS", lic)
        self.assertIn("Copyright (c) 2026 DCSTUDIOGAM3", lic)
        self.assertNotIn("github.com/", lic)
        self.assertIn("MIT", self.read("THIRD_PARTY_NOTICES.md"))
        rp = self.read("README-PRODUCT.md")
        self.assertIn("Based on Claude Code Game Studios (MIT)", rp)
        self.assertNotIn("github.com/", rp)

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
