#!/usr/bin/env python3
"""Blender 4.10 and 5.1 stay untouched. Only 5.2 receives the MCP add-on."""
import os
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import configure_blender_52 as C  # noqa: E402


FAKE = """#!/usr/bin/env python3
import sys
print("Blender %s")
if "--python" in sys.argv or "--background" in sys.argv:
    sys.stderr.write("INSTALLED\\n")
    raise SystemExit(9)
"""


def fake_blender(tmp, label):
    """A fake `blender` that prints its version. Windows cannot run a shebang script, so it gets a .cmd wrapper."""
    path = Path(tmp) / ("blender-" + label)
    path.write_text(FAKE % label, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    if os.name != "nt":
        return path
    wrapper = Path(tmp) / ("blender-" + label + ".cmd")
    wrapper.write_text('@"%s" "%s" %%*\r\n' % (sys.executable, path), encoding="utf-8")
    return wrapper


class ConfigureBlender52Tests(unittest.TestCase):
    def test_only_52_is_the_ccgs_version(self):
        self.assertTrue(C.is_ccgs_blender((5, 2, 0)))
        self.assertTrue(C.is_ccgs_blender((5, 2, 1)))
        self.assertFalse(C.is_ccgs_blender((4, 10, 0)))
        self.assertFalse(C.is_ccgs_blender((5, 1, 0)))
        self.assertFalse(C.is_ccgs_blender((5, 20, 0)))
        self.assertEqual(C.parse_blender_version("Blender 4.10.0\n"), (4, 10, 0))
        self.assertEqual(C.parse_blender_version("Blender 5.2.1\n"), (5, 2, 1))

    def test_partition_keeps_410_and_51(self):
        found = [
            {"path": "b410", "version": (4, 10, 0)},
            {"path": "b51", "version": (5, 1, 0)},
            {"path": "b52", "version": (5, 2, 1)},
        ]
        targets, skipped, unread = C.partition(found)
        self.assertEqual([item["path"] for item in targets], ["b52"])
        self.assertEqual([item["path"] for item in skipped], ["b410", "b51"])
        self.assertEqual(unread, [])

    def test_dry_run_does_not_install_into_the_other_versions(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for label in ("4.10.0", "5.1.0", "5.2.1"):
                paths.append(str(fake_blender(tmp, label)))
            env = dict(os.environ)
            env["CCGS_BLENDER_CANDIDATES"] = os.pathsep.join(paths)
            env["PYTHONIOENCODING"] = "utf-8"
            proc = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "configure_blender_52.py"), "--dry-run"],
                cwd=str(ROOT), env=env, capture_output=True, encoding="utf-8", errors="replace",
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("zostawiam Blender 4.10.0", proc.stdout)
            self.assertIn("zostawiam Blender 5.1.0", proc.stdout)
            self.assertIn("5.2.1", proc.stdout)
            self.assertIn("konfigurowałbym tylko tę binarkę", proc.stdout)
            self.assertNotIn("INSTALLED", proc.stdout + proc.stderr)

    def test_missing_52_exits_without_install(self):
        calls = []

        def refuse(*_args, **_kwargs):
            calls.append(True)
            return 0

        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for label in ("4.10.0", "5.1.0"):
                paths.append(fake_blender(tmp, label))
            previous = os.environ.get("CCGS_BLENDER_CANDIDATES")
            os.environ["CCGS_BLENDER_CANDIDATES"] = os.pathsep.join(str(p) for p in paths)
            try:
                code = C.main(["--dry-run"], install_fn=refuse)
            finally:
                if previous is None:
                    os.environ.pop("CCGS_BLENDER_CANDIDATES", None)
                else:
                    os.environ["CCGS_BLENDER_CANDIDATES"] = previous
            self.assertEqual(code, 1)
            self.assertEqual(calls, [])

    def test_addon_zip_has_the_manifest_at_the_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "addon.zip"
            C.addon_zip(dest)
            with zipfile.ZipFile(dest) as archive:
                names = archive.namelist()
            self.assertIn("blender_manifest.toml", names)
            self.assertIn("__init__.py", names)
            text = (ROOT / "tools" / "blender_52_ccgs_setup.py").read_text(encoding="utf-8")
            self.assertIn("use_online_access", text)
            self.assertIn("9876", text)
            self.assertIn("(5, 2)", text)
            self.assertNotIn("login-confirm", text)


if __name__ == "__main__":
    unittest.main()
