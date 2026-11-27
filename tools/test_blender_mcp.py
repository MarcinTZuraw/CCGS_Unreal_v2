#!/usr/bin/env python3
"""Blender 5.2 is wired through the official MCP and stays unconfirmed in CCGS."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import install_blender_mcp as B  # noqa: E402


class BlenderMcpTests(unittest.TestCase):
    def test_pin_accepts_blender_52_and_ccgs_is_not_ready(self):
        self.assertEqual(B.main([]), 0)
        pin = B.load_json(B.PIN_PATH)
        self.assertEqual(pin["commit"], "4309a39646e644261624bfcd2bca669b343b7621")
        self.assertEqual(pin["license"], "GPL-3.0-or-later")
        proc = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "toolchain.py"), "--root", str(ROOT),
             "require", "--agent", "technical-artist", "--category", "modeling"],
            cwd=str(ROOT), capture_output=True, encoding="utf-8", errors="replace",
            env=dict(__import__("os").environ, PYTHONIOENCODING="utf-8"),
        )
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)

    def test_addon_header_is_gpl(self):
        text = (ROOT / "third_party" / "blender_mcp" / "mcp" / "blmcp" / "__init__.py").read_text(encoding="utf-8")
        self.assertIn("GPL-3.0-or-later", text)
        self.assertIn("Blender Authors", text)


if __name__ == "__main__":
    unittest.main()
