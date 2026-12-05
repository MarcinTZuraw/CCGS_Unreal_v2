#!/usr/bin/env python3
"""Host command paths match UnrealBuildTool, and the Windows launcher trees lack the foreign editors."""
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import ue_desktop_hosts as hosts  # noqa: E402


class CommandPaths(unittest.TestCase):
    def test_development_editors(self):
        self.assertEqual(hosts.editor_path("Windows"), "Engine/Binaries/Win64/UnrealEditor-Cmd.exe")
        self.assertEqual(hosts.editor_path("Linux"), "Engine/Binaries/Linux/UnrealEditor")
        self.assertEqual(
            hosts.editor_path("Mac"),
            "Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor")

    def test_other_configurations_follow_hotreload(self):
        self.assertEqual(
            hosts.editor_path("Mac", "Shipping"),
            "Engine/Binaries/Mac/UnrealEditor-Mac-Shipping.app/Contents/MacOS/UnrealEditor-Mac-Shipping")
        self.assertEqual(hosts.editor_path("Linux", "Debug"), "Engine/Binaries/Linux/UnrealEditor-Linux-Debug")
        self.assertEqual(
            hosts.editor_path("Windows", "Test"),
            "Engine/Binaries/Win64/UnrealEditor-Win64-Test.exe")


class InstalledTrees(unittest.TestCase):
    def test_both_pins_match_ubt_and_have_no_foreign_editor(self):
        roots = hosts.installed_roots()
        if set(roots) != {"5.7.4", "5.8.4"}:
            self.skipTest("both engine installs are required, found %s" % sorted(roots))
        for pin, root in roots.items():
            report = hosts.probe(root)
            for marker, ok in report["hotreload_markers"].items():
                self.assertTrue(ok, "%s HotReload.cs missing %s" % (pin, marker))
            for marker, ok in report["runubt_markers"].items():
                self.assertTrue(ok, "%s RunUBT.sh missing %s" % (pin, marker))
            present = report["present"]
            self.assertTrue(present["Windows:editor"], pin)
            self.assertTrue(present["Windows:build"], pin)
            self.assertTrue(present["Mac:build"], pin)
            self.assertTrue(present["Mac:uat"], pin)
            self.assertTrue(present["Linux:uat"], pin)
            self.assertFalse(present["Linux:build"], pin)
            self.assertFalse(present["Linux:setup"], pin)
            self.assertFalse(present["Linux:editor"], pin)
            self.assertFalse(present["Mac:editor"], pin)
            mac_build = os.path.join(root, "Engine", "Build", "BatchFiles", "Mac", "Build.sh")
            with open(mac_build, encoding="utf-8") as f:
                text = f.read()
            self.assertIn("UnrealBuildTool.dll", text)
            linux_dir = os.path.join(root, "Engine", "Build", "BatchFiles", "Linux")
            names = set(os.listdir(linux_dir))
            self.assertEqual(names, {"dpkg-query.tps"}, "%s Linux batch dir is %s" % (pin, sorted(names)))


if __name__ == "__main__":
    unittest.main()
