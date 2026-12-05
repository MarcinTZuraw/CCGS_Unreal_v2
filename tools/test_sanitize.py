#!/usr/bin/env python3
"""Unit tests for rewrite helpers in sanitize_for_github.py."""
import io
import json
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

try:
    from tools.sanitize_for_github import sanitize_content, should_skip, main as sanitize_main
except ImportError:
    from sanitize_for_github import sanitize_content, should_skip, main as sanitize_main


class TestSanitize(unittest.TestCase):
    def test_windows_user_path(self):
        content = "Path: C:\\Users\\marci\\Desktop\\CCGS_Unreal_v2"
        new_content, changes = sanitize_content(content, Path("test.txt"))
        self.assertIn("<REDACTED_USER>", new_content)
        self.assertTrue(len(changes) > 0)

    def test_unix_home_path(self):
        content = "Path: /home/marci/projects/ccgs"
        new_content, changes = sanitize_content(content, Path("test.txt"))
        self.assertIn("<REDACTED_USER>", new_content)
        self.assertTrue(len(changes) > 0)

    def test_drive_letter_path(self):
        content = "Engine: D:\\Unreal\\UE_5.7"
        new_content, changes = sanitize_content(content, Path("test.txt"))
        self.assertIn("<REDACTED_PATH>", new_content)
        self.assertTrue(len(changes) > 0)

    def test_skip_git_dir(self):
        self.assertTrue(should_skip(Path(".git/config")))
        self.assertTrue(should_skip(Path("src/__pycache__/module.py")))

    def test_skip_local_config(self):
        self.assertTrue(should_skip(Path("project.local.yaml")))

    def test_no_false_positives(self):
        content = "This is a normal text without paths"
        new_content, changes = sanitize_content(content, Path("test.txt"))
        self.assertEqual(content, new_content)
        self.assertEqual(len(changes), 0)

    def test_rewrite_blocked_without_user(self):
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = sanitize_main(["--by", "agent", "--dry-run", "--json"])
        self.assertEqual(code, 3)
        payload = json.loads(out.getvalue() or "{}")
        self.assertEqual(payload.get("code"), 3)


if __name__ == "__main__":
    unittest.main()
