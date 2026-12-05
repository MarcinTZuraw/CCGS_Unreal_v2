#!/usr/bin/env python3
"""Generic scan: the repository must not carry personal paths or machine-specific drive letters.
Flags (outside _wylaczone_agenci/, .git/): Windows drive paths other than the neutral examples C:, X:, Q:;
/mnt/<letter>/, /home/<user>/ and /Users/<user>/ with a concrete user name; and any extra term listed in the
environment variable CCGS_PERSONAL_TERMS (comma separated, case-insensitive) - use it locally to catch names of
your own projects without hard-coding them here. Run: python tests/lint/test_no_personal_refs.py"""
import os, re, subprocess, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SKIP_DIRS = {".git", "_wylaczone_agenci", "__pycache__", "_DO_USUNIECIA", "node_modules"}
TEXT_EXT = {".md", ".py", ".sh", ".ps1", ".json", ".yaml", ".yml", ".txt", ".cfg", ".gd", ".cs", ".tscn", ".tres", ".gitignore", ".gitattributes"}
NEUTRAL_DRIVES = {"C", "X", "Q"}
DRIVE = re.compile(r"(?:^|[\s\"'`(=,])([A-Z]):[\\/](?![\\/])[A-Za-z0-9_ .\-]")
UNIXHOME = re.compile(r"(/mnt/[a-z]/|/home/([a-z][\w.-]*)/|/Users/([A-Za-z][\w.-]*)/)")
GENERIC_USERS = {"user", "username", "you", "name", "me", "runner", "foo", "<user>", "<name>", "shared"}  # /Users/Shared is a macOS system folder


SKIP_REL = {
    "tests/lint/test_no_personal_refs.py",
    "tools/sanitize_for_github.py",
    "tools/test_sanitize_for_github.py",
    "tools/test_repo_integrity.py",
}


def files():
    git = os.path.join(ROOT, ".git")
    if os.path.isdir(git):
        out = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        for rel in out.split(b"\0"):
            if not rel:
                continue
            p = os.path.join(ROOT, rel.decode("utf-8", "replace").replace("/", os.sep))
            if os.path.splitext(p)[1].lower() in TEXT_EXT or os.path.basename(p) in (".gitignore", ".gitattributes"):
                yield p
        return
    for r, ds, fs in os.walk(ROOT):
        ds[:] = [d for d in ds if d not in SKIP_DIRS]
        for f in fs:
            if os.path.splitext(f)[1].lower() in TEXT_EXT or f in (".gitignore", ".gitattributes"):
                yield os.path.join(r, f)


def scan():
    bad = []
    terms = [t.strip().lower() for t in os.environ.get("CCGS_PERSONAL_TERMS", "").split(",") if t.strip()]
    me = os.path.abspath(__file__)
    for p in files():
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        if os.path.abspath(p) == me or rel in SKIP_REL:
            continue
        try:
            text = open(p, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            for m in DRIVE.finditer(line):
                if m.group(1) not in NEUTRAL_DRIVES:
                    bad.append("%s:%d drive %s:" % (rel, n, m.group(1)))
            for m in UNIXHOME.finditer(line):
                user = (m.group(2) or m.group(3) or "")
                if m.group(1).startswith("/mnt/") and not m.group(1).startswith(("/mnt/c/", "/mnt/x/")):
                    bad.append("%s:%d %s" % (rel, n, m.group(1)))
                elif user and user.lower() not in GENERIC_USERS and not user.startswith("<"):
                    bad.append("%s:%d home of %s" % (rel, n, user))
            low = line.lower()
            for t in terms:
                if t in low:
                    bad.append("%s:%d term %r" % (rel, n, t))
    return bad


class NoPersonalRefs(unittest.TestCase):
    def test_repo_has_no_personal_paths_or_terms(self):
        self.assertEqual(scan(), [])

    def test_history_authors_stay_impersonal(self):
        # The studio identity is the only mailbox that belongs in history headed for a public host.
        out = subprocess.check_output(
            ["git", "log", "--all", "--format=%ae%x00%ce"], cwd=ROOT, text=True)
        allowed = {"cursoragent@cursor.com"}
        bad = sorted({part for line in out.splitlines() for part in line.split("\0") if part and part not in allowed})
        self.assertEqual(bad, [])

    def test_scanner_detects_samples(self):
        self.assertTrue(DRIVE.search('x = "E:\\Projects"'))
        self.assertTrue(UNIXHOME.search("/home/jan/game"))
        self.assertIsNone(DRIVE.search("regex d:\\d\\d and e:\\n"))
        self.assertTrue(DRIVE.search("D:/data/x"))


if __name__ == "__main__":
    unittest.main()
