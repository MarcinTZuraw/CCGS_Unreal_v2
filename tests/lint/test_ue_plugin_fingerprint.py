#!/usr/bin/env python3
"""A changed plugin source file makes the skills that cite that plugin stale. No editor is launched."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import ue_plugin_fingerprint as fp  # noqa: E402


def _plugin(root, name, body):
    d = Path(root) / "Engine" / "Plugins" / "Runtime" / name
    src = d / "Source"
    src.mkdir(parents=True)
    (d / (name + ".uplugin")).write_text(
        '{\n\t"Version" : 1,\n\t"VersionName" : "1.0",\n}\n', encoding="utf-8")
    (src / "A.cpp").write_text(body, encoding="utf-8")
    return d


class FingerprintDrift(unittest.TestCase):
    def test_same_version_field_still_detects_a_source_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            _plugin(tmp, "Example", "int A(){return 1;}\n")
            names = lambda pin: ["Example"]
            first = fp.collect({"5.7.4": tmp}, names)
            self.assertEqual(first["5.7.4"]["plugins"]["Example"]["version"], 1)
            self.assertEqual(first["5.7.4"]["plugins"]["Example"]["version_name"], "1.0")
            again = fp.collect({"5.7.4": tmp}, names)
            self.assertEqual(fp.compare(again, first, catalog={"ue-example": {"plugin": "Example"}}), [])
            (Path(tmp) / "Engine" / "Plugins" / "Runtime" / "Example" / "Source" / "A.cpp").write_text(
                "int A(){return 2;}\n", encoding="utf-8")
            changed = fp.collect({"5.7.4": tmp}, names)
            drifts = fp.compare(changed, first, catalog={"ue-example": {"plugin": "Example"}})
            self.assertEqual(len(drifts), 1)
            self.assertEqual(drifts[0]["kind"], "changed")
            self.assertEqual(drifts[0]["skills"], ["ue-example"])
            self.assertEqual(drifts[0]["plugin"], "Example")


class InstalledStamp(unittest.TestCase):
    def test_installed_allowlist_matches_stamp(self):
        if not os.path.isfile(fp.STAMP):
            self.skipTest("stamp not written")
        roots = fp.ue_desktop_hosts.installed_roots()
        if set(roots) != {"5.7.4", "5.8.4"}:
            self.skipTest("both engine installs are required")
        current = fp.installed_stamp()
        with open(fp.STAMP, encoding="utf-8") as f:
            stamp = json.load(f)["pins"]
        drifts = fp.compare(current, stamp)
        self.assertEqual(drifts, [], json.dumps(drifts)[:2000])


if __name__ == "__main__":
    unittest.main()
