#!/usr/bin/env python3
"""tools/sanitize_for_github.py — read-only leak scan."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sanitize_for_github as S  # noqa: E402

GITIGNORE = "\n".join(
    [
        "project.local.yaml",
        ".claude/settings.local.json",
        ".env",
        "credentials.json",
        "",
    ]
)


def _kit(tmp, gitignore=GITIGNORE):
    root = Path(tmp) / "kit"
    (root / ".claude").mkdir(parents=True)
    (root / "docs").mkdir()
    (root / "project.yaml").write_text("name: T\nengine:\n  version: \"5.7\"\n", encoding="utf-8")
    (root / ".gitignore").write_text(gitignore, encoding="utf-8")
    (root / "docs" / "ok.md").write_text("No machine path here.\n", encoding="utf-8")
    return root


def _run(args):
    out = io.StringIO()
    err = io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = S.main(args)
    return code, out.getvalue(), err.getvalue()


def _git(root, *args):
    env = os.environ.copy()
    env.setdefault("GIT_AUTHOR_NAME", "kit")
    env.setdefault("GIT_AUTHOR_EMAIL", "kit@example.invalid")
    env.setdefault("GIT_COMMITTER_NAME", "kit")
    env.setdefault("GIT_COMMITTER_EMAIL", "kit@example.invalid")
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        env=env,
        encoding="utf-8",
    )


def _git_init(root):
    r = _git(root, "init")
    if r.returncode != 0:
        return False
    _git(root, "config", "user.email", "kit@example.invalid")
    _git(root, "config", "user.name", "kit")
    _git(root, "add", "project.yaml", ".gitignore", "docs/ok.md")
    return True


class SanitizeForGithub(unittest.TestCase):
    def test_missing_root_is_exit_3(self):
        with tempfile.TemporaryDirectory() as t:
            code, out, _ = _run(["--root", t, "--json", "--mode", "tree"])
            self.assertEqual(code, 3)
            self.assertEqual(json.loads(out)["code"], 3)

    def test_clean_tree_is_exit_0(self):
        with tempfile.TemporaryDirectory() as t:
            root = _kit(t)
            code, out, _ = _run(["--root", str(root), "--json", "--mode", "tree"])
            self.assertEqual(code, 0)
            obj = json.loads(out)
            self.assertTrue(obj["ok"])
            self.assertEqual(obj["findings"], [])

    def test_openai_key_is_finding(self):
        with tempfile.TemporaryDirectory() as t:
            root = _kit(t)
            (root / "docs" / "leak.md").write_text("sk-" + ("a" * 24) + "\n", encoding="utf-8")
            code, out, _ = _run(["--root", str(root), "--json", "--mode", "tree"])
            self.assertEqual(code, 1)
            kinds = {f["kind"] for f in json.loads(out)["findings"]}
            self.assertIn("secret", kinds)

    def test_user_profile_path_is_finding(self):
        with tempfile.TemporaryDirectory() as t:
            root = _kit(t)
            (root / "docs" / "path.md").write_text(
                r"Copy to C:\Users\someone\Desktop\game" + "\n", encoding="utf-8"
            )
            code, out, _ = _run(["--root", str(root), "--json", "--mode", "tree"])
            self.assertEqual(code, 1)
            kinds = {f["kind"] for f in json.loads(out)["findings"]}
            self.assertTrue({"personal_path"} & kinds)

    def test_placeholder_assign_is_clean(self):
        with tempfile.TemporaryDirectory() as t:
            root = _kit(t)
            (root / "docs" / "ex.md").write_text(
                'api_key = "<PLAYFAB_DEV_SECRET>"\npassword = "CHANGE_ME"\n',
                encoding="utf-8",
            )
            code, out, _ = _run(["--root", str(root), "--json", "--mode", "tree"])
            self.assertEqual(code, 0, out)

    def test_tracked_local_yaml_is_finding(self):
        with tempfile.TemporaryDirectory() as t:
            root = _kit(t)
            (root / "project.local.yaml").write_text("engine:\n  path_5_7: x\n", encoding="utf-8")
            if not _git_init(root):
                self.skipTest("git init failed")
            add = _git(root, "add", "-f", "project.local.yaml")
            if add.returncode != 0:
                self.skipTest("git add failed")
            code, out, _ = _run(["--root", str(root), "--json", "--mode", "staged"])
            self.assertEqual(code, 1)
            kinds = {f["kind"] for f in json.loads(out)["findings"]}
            self.assertIn("local_config", kinds)

    def test_missing_gitignore_pattern_is_finding(self):
        with tempfile.TemporaryDirectory() as t:
            root = _kit(t, gitignore=".env\n")
            code, out, _ = _run(["--root", str(root), "--json", "--mode", "tree"])
            self.assertEqual(code, 1)
            details = [f["detail"] for f in json.loads(out)["findings"]]
            self.assertTrue(any("project.local.yaml" in d for d in details))

    def test_rewrite_requires_by_user(self):
        code, out, err = _run(["--dry-run", "--json"])
        self.assertEqual(code, 3)
        self.assertIn("ENV_BLOCKED", out + err)

    def test_scanner_samples_match_integrity(self):
        self.assertTrue(S.SECRET_BODY.search("ghp_" + "b" * 24))
        self.assertTrue(S.PERSONAL.search(r"C:\Users\pat\work\x"))
        self.assertTrue(S.DRIVE.search(r'x = "E:\Projects"'))
        self.assertIsNone(S.DRIVE.search("regex d:\\d\\d and e:\\n"))


if __name__ == "__main__":
    unittest.main()
