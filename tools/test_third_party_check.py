#!/usr/bin/env python3
"""Testy tools/third_party_check.py (katalogi tymczasowe). Uzycie: python tools/test_third_party_check.py"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "third_party_check.py")


def run(root):
    p = subprocess.run([sys.executable, TOOL, "--root", root], capture_output=True)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def wf(fp, text=""):
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w", encoding="utf-8") as f:
        f.write(text)


class T(unittest.TestCase):
    def setUp(self):
        self.r = tempfile.mkdtemp(prefix="tp-")

    def tearDown(self):
        shutil.rmtree(self.r, ignore_errors=True)

    def test_empty_project_ok(self):
        self.assertEqual(run(self.r)[0], 0)

    def test_plugin_without_license_and_entry_fails(self):
        wf(os.path.join(self.r, "Plugins", "FooKit", "FooKit.uplugin"), "{}")
        rc, out = run(self.r)
        self.assertEqual(rc, 1)
        self.assertIn("brak pliku licencji", out)
        self.assertIn("THIRD_PARTY_INVENTORY", out)

    def test_plugin_with_license_and_entry_ok(self):
        wf(os.path.join(self.r, "Plugins", "FooKit", "LICENSE.txt"), "MIT")
        wf(os.path.join(self.r, "docs", "THIRD_PARTY_INVENTORY.md"), "| FooKit | 1.0 | https://example.com | MIT | audio | 2026-01-01 |\n")
        self.assertEqual(run(self.r)[0], 0)

    def test_name_must_match_whole_word(self):
        wf(os.path.join(self.r, "Plugins", "Foo", "LICENSE"), "x")
        wf(os.path.join(self.r, "docs", "THIRD_PARTY_INVENTORY.md"), "| FooBar | 1 |\n")
        self.assertEqual(run(self.r)[0], 1)

    def test_thirdparty_source_scanned_and_utf8_inventory(self):
        wf(os.path.join(self.r, "Source", "ThirdParty", "zlib-ng", "COPYING"), "x")
        wf(os.path.join(self.r, "docs", "THIRD_PARTY_INVENTORY.md"), "| zlib-ng | Zażółć | licencja zlib |\n")
        self.assertEqual(run(self.r)[0], 0)

    def test_hidden_dirs_ignored_and_bad_args(self):
        wf(os.path.join(self.r, "Plugins", ".git", "x"), "x")
        self.assertEqual(run(self.r)[0], 0)
        p = subprocess.run([sys.executable, TOOL, "--root"], capture_output=True)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=1)
