#!/usr/bin/env python3
"""Testy guard-paths (bez LLM). python tests/security/test_guard_paths.py"""
import json, os, shutil, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
SH = os.path.join(ROOT, ".claude", "hooks", "guard-paths.sh")

class G(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.t = tempfile.mkdtemp(); os.makedirs(c.t + "/.claude/security")
        open(c.t + "/.claude/security/protected-paths.txt", "w").write("# test\nX:\n/srv/private\n")
    @classmethod
    def tearDownClass(c): shutil.rmtree(c.t, ignore_errors=True)
    def g(self, tool, **ti):
        e = dict(os.environ, CLAUDE_PROJECT_DIR=self.t); e.pop("CCGS_GUARD", None)
        return subprocess.run(["bash", SH], input=json.dumps({"tool_name": tool, "tool_input": ti}), capture_output=True, text=True, env=e).returncode
    def blocked(self, c, t="Bash"): self.assertEqual(self.g(t, command=c), 2, c)
    def ok(self, c, t="Bash"): self.assertEqual(self.g(t, command=c), 0, c)
    def test_protected_drive_and_prefix(self):
        for c in [r"dir X:\x", "ls X:/x", "cat /x/x", "cat /mnt/x/x", r"type \\?\X:\x", "cp a x:/b", r"copy a X:\b", "ls 'X:'", "ls x:/", "cd X:", "X: && dir", "dir X:|more", "ls X:/a/../b",
                  "cat /srv/private/a.txt", "ls /srv/private", "cat /srv/other/../private/a"]:
            self.blocked(c)
        for tool in ("Read", "Write", "Edit"): self.assertEqual(self.g(tool, file_path=r"X:\proj\a.gd"), 2)
        self.assertEqual(self.g("Read", file_path="/mnt/x/a"), 2)
        self.assertEqual(self.g("Read", file_path="/srv/private/a"), 2)
    def test_default_list_is_empty(self):
        shipped = [l for l in open(ROOT + "/.claude/security/protected-paths.txt", encoding="utf-8") if l.strip() and not l.lstrip().startswith("#")]
        self.assertEqual(shipped, [], "domyślna lista chronionych lokalizacji musi być pusta (aplikacja bez powiązań z konkretnym komputerem)")
        t = tempfile.mkdtemp()
        try:
            os.makedirs(t + "/.claude/security"); shutil.copy(ROOT + "/.claude/security/protected-paths.txt", t + "/.claude/security/")
            e = dict(os.environ, CLAUDE_PROJECT_DIR=t); e.pop("CCGS_GUARD", None)
            for c in [r"dir Q:\x", "dir X:/x", "ls /srv/private"]:
                self.assertEqual(subprocess.run(["bash", SH], input=json.dumps({"tool_input": {"command": c}}), capture_output=True, text=True, env=e).returncode, 0, c)
        finally: shutil.rmtree(t, ignore_errors=True)
    def test_destructive(self):
        for c in ["Remove-Item a.txt", "ri a", "del a.txt", "erase a", "rd /s x", "rmdir x", "rimraf node_modules", "Clear-RecycleBin", "ls shell:RecycleBin",
                  "dir C:\\$Recycle.Bin", "robocopy a b /MIR", "robocopy a b /PURGE", "git clean -fd", "git -C x clean -n -f", "git checkout -- .", "git restore .",
                  "git branch -D x", "git branch -df x", "git branch --delete --force x", "git reset --hard HEAD", "rm -rf x", "rm -r x", "rm -f x", "echo hi; rm -fr x", "x && Remove-Item y", "git status | del z", "find . -name x -delete", "ls | xargs rm -f", "find . -exec rm {} ;", "cmd /c del x", "foreach($f in $a){Remove-Item $f}"]:
            self.blocked(c)
            self.blocked(c, "PowerShell")
    def test_allowed(self):
        for c in ["git status", "git diff --stat", "git log -5", "git branch -d merged", "git branch", "python tools/locks.py list", "godot --headless --version",
                  "mv a _DO_USUNIECIA/a", "ls src/x/", "echo 'file:/y'", "cat design/gdd/delete.md", "python tools/team.py status", "echo model:x", "python -c \"try: pass\nexcept Exception as e: print(e)\"", "echo x: done", "ls docs/del-notes", "git checkout main", "git restore --staged a.gd", "git commit -m 'del old rd notes'", "echo erase me", "git log --oneline -3 # rd"]:
            self.ok(c)
        self.assertEqual(self.g("Read", file_path="src/hero.gd"), 0)
    def test_log_and_failopen(self):
        self.g("Bash", command="del x")
        self.assertIn("BLOCK", open(self.t + "/production/session-state/security.log").read())
        e = dict(os.environ, CLAUDE_PROJECT_DIR=self.t)
        self.assertEqual(subprocess.run(["bash", SH], input="not json", capture_output=True, text=True, env=e).returncode, 0)
        e["CCGS_GUARD"] = "off"
        self.assertEqual(subprocess.run(["bash", SH], input=json.dumps({"tool_input": {"command": "del x"}}), capture_output=True, text=True, env=e).returncode, 0)
if __name__ == "__main__": unittest.main(verbosity=2)
