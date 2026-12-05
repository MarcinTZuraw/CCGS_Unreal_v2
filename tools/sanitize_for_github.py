#!/usr/bin/env python3
"""Scan and optional owner-only rewrite for a public GitHub tree.

Does not push and does not add a GitHub remote. Stdlib only. Kit English on stdout.

Scan (default, agents may run this):

  python tools/sanitize_for_github.py [--root DIR] [--mode staged|tracked|tree] [--json]

Rewrite (owner only; redacts personal paths in text files):

  python tools/sanitize_for_github.py --by user [--dry-run] [--root DIR]

Exit: 0 clean / rewrite finished, 1 scan findings, 2 usage,
3 kit root / git missing / ENV_BLOCKED (--by is not user).

Default scan --mode staged when the index has staged paths, otherwise tracked
(git ls-files). --mode tree walks the working copy minus skip directories.

Scan patterns match tools/test_repo_integrity.py (Hygiene) and
tests/lint/test_no_personal_refs.py. Local config names match .gitignore.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent

SKIP_DIR = re.compile(
    r"[\\/](\.git|_wylaczone[^\\/]*|_DO_USUNIECIA|third_party|Plugins|"
    r"__pycache__|node_modules|Binaries|Intermediate|DerivedDataCache|Saved)([\\/]|$)"
)

# Same intent as Hygiene.PERSONAL in tools/test_repo_integrity.py
PERSONAL = re.compile(
    r"(?-i:\bE:[\\/])|\\Desktop\\|"
    r"\b[A-Za-z]:\\Users\\(?![<%{$]|Public\\|Default\\)[\w.-]+\\|"
    r"(?<![\w.])/Users/(?![<%{$]|Shared/)[\w.-]+/",
    re.I,
)

NEUTRAL_DRIVES = {"C", "X", "Q"}
DRIVE = re.compile(r"(?:^|[\s\"'`(=,])([A-Z]):[\\/](?![\\/])[A-Za-z0-9_ .\-]")
UNIXHOME = re.compile(r"(/mnt/[a-z]/|/home/([a-z][\w.-]*)/|/Users/([A-Za-z][\w.-]*)/)")
GENERIC_USERS = {"user", "username", "you", "name", "me", "runner", "foo", "<user>", "<name>", "shared"}

SECRET_BODY = re.compile(
    r"sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
    r"AKIA[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|"
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
)

ASSIGN = re.compile(
    r"(?i)\b(api[_-]?key|secret|password|passwd|token|client_secret|private_key)"
    r"\s*[:=]\s*['\"]([^'\"\s]{8,})['\"]"
)
PLACEHOLDER = re.compile(
    r"(?i)^(x+|your_?|change.?me|todo|placeholder|example|dummy|none|null|"
    r".*\.\.\..*|<.*>|\$\{.*\}|%.*%?|\{.*\}|<[A-Z0-9_]+>)$"
)

LOCAL_BASENAMES = {
    "project.local.yaml",
    "settings.local.json",
    "claude.local.md",
    ".env",
    "credentials.json",
    "secrets.json",
    "ccgs-blender-52.json",
}
LOCAL_PATH_PREFIXES = (
    "production/session-state/",
    "production/session-logs/",
    "production/qa/truth/",
    ".claude/agent-memory/",
    ".scratch/",
)

KEY_SUFFIX = (".pem", ".p12", ".pfx", ".jks", ".keystore")
KEY_BASENAME_PREFIX = ("id_rsa", "id_dsa", "id_ecdsa", "id_ed25519")
SAFE_ENV = {".env.example", ".env.sample", ".env.template", ".env.dist"}

IGNORE_MUST = (
    "project.local.yaml",
    ".claude/settings.local.json",
    ".env",
    "credentials.json",
)

MAX_BYTES = 2_000_000

SKIP_REL = {
    "tools/sanitize_for_github.py",
    "tools/test_sanitize_for_github.py",
    "tools/test_sanitize.py",
    "tools/test_repo_integrity.py",
    "tests/lint/test_no_personal_refs.py",
}

REWRITE_SKIP_DIRS = {".git", "__pycache__", "node_modules", "_DO_USUNIECIA"}
REWRITE_SKIP_FILES = {"project.local.yaml", "sanitize-log.json"}
REWRITE_SKIP_SUFFIX = {
    ".exe", ".dll", ".so", ".png", ".jpg", ".jpeg", ".gif", ".webp",
    ".zip", ".tar", ".gz", ".7z", ".uasset", ".umap", ".bin", ".pyd",
}
REWRITE_PATTERNS = [
    (re.compile(r"(?i)([A-Z]:\\Users\\)[^\\\/\s]+"), r"\1<REDACTED_USER>"),
    (re.compile(r"(/(?:home|Users)/)[^\/\s]+"), r"\1<REDACTED_USER>"),
    (re.compile(r"(?i)([D-Z]:\\)(?!Users)[^\s]+"), r"\1<REDACTED_PATH>"),
    (re.compile(r"project\.local\.yaml"), "project.local.yaml (gitignored)"),
]


def should_skip(path: Path) -> bool:
    """True when rewrite must not open this path."""
    parts = Path(path).parts
    for skip_dir in REWRITE_SKIP_DIRS:
        if skip_dir in parts:
            return True
    if Path(path).name in REWRITE_SKIP_FILES:
        return True
    return False


def sanitize_content(content: str, file_path: Path):
    """Apply redaction patterns. Returns (new_content, list_of_changes)."""
    changes = []
    new_content = content
    for pattern, replacement in REWRITE_PATTERNS:
        matches = pattern.findall(new_content)
        if not matches:
            continue
        new_content = pattern.sub(replacement, new_content)
        for match in matches:
            if isinstance(match, tuple):
                match = "".join(match)
            changes.append("%s: '%s' -> '%s'" % (file_path, match, replacement))
    return new_content, changes


def rewrite_tree(root: Path, dry_run: bool):
    all_changes = []
    files_scanned = 0
    files_modified = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in REWRITE_SKIP_DIRS]
        for name in filenames:
            file_path = Path(dirpath) / name
            if should_skip(file_path):
                continue
            if file_path.suffix.lower() in REWRITE_SKIP_SUFFIX:
                continue
            try:
                rel = rel_posix(root, file_path)
            except ValueError:
                continue
            if rel in SKIP_REL:
                continue
            files_scanned += 1
            try:
                content = file_path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError, PermissionError):
                continue
            new_content, changes = sanitize_content(content, file_path)
            if not changes:
                continue
            all_changes.extend(changes)
            files_modified += 1
            if not dry_run:
                file_path.write_text(new_content, encoding="utf-8")
    log_entry = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dry_run": dry_run,
        "files_scanned": files_scanned,
        "files_modified": files_modified,
        "changes": all_changes[:100],
    }
    if not dry_run:
        log_dir = root / "production" / "session-state"
        log_dir.mkdir(parents=True, exist_ok=True)
        (log_dir / "sanitize-log.json").write_text(
            json.dumps(log_entry, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    return log_entry


def find_root(arg=None):
    if arg:
        p = Path(arg).resolve()
        if (p / "project.yaml").is_file() or (p / ".claude").is_dir() or (p / ".git").exists():
            return p
        return None
    env = os.environ.get("CCGS_ROOT") or os.environ.get("CLAUDE_PROJECT_DIR")
    if env and Path(env).is_dir():
        cand = Path(env).resolve()
        if (cand / "project.yaml").is_file() or (cand / ".claude").is_dir():
            return cand
    cur = Path.cwd().resolve()
    while True:
        if (cur / "project.yaml").is_file() or (cur / ".claude").is_dir():
            return cur
        if cur.parent == cur:
            return None
        cur = cur.parent


def rel_posix(root, path):
    return Path(path).resolve().relative_to(root.resolve()).as_posix()


def git(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def git_ok():
    return subprocess.run(
        ["git", "--version"], capture_output=True, text=True
    ).returncode == 0


def is_local_config(rel):
    base = Path(rel).name
    low = base.lower()
    if low in LOCAL_BASENAMES:
        return True
    if low in SAFE_ENV:
        return False
    if low.startswith(".env"):
        return True
    if any(rel.startswith(p) for p in LOCAL_PATH_PREFIXES):
        base = Path(rel).name
        if base in {".gitkeep", "README.md", "README"}:
            return False
        return True
    return False


def is_key_file(rel):
    base = Path(rel).name
    low = base.lower()
    if low.endswith(".pub"):
        return False
    if low.endswith(".key") or any(low.endswith(s) for s in KEY_SUFFIX):
        return True
    return any(low == p or low.startswith(p + ".") for p in KEY_BASENAME_PREFIX)


def skip_path(root, path):
    rel = rel_posix(root, path)
    if rel in SKIP_REL:
        return True
    if SKIP_DIR.search(str(path).replace("/", os.sep) + os.sep):
        return True
    return False


def finding(rel, line, kind, detail):
    return {"file": rel, "line": line, "kind": kind, "detail": detail}


def scan_line(rel, n, line, out):
    if PERSONAL.search(line):
        out.append(finding(rel, n, "personal_path", "machine or user profile path"))
    for m in DRIVE.finditer(line):
        if m.group(1) not in NEUTRAL_DRIVES:
            out.append(finding(rel, n, "drive_letter", "drive %s:" % m.group(1)))
    for m in UNIXHOME.finditer(line):
        user = m.group(2) or m.group(3) or ""
        if m.group(1).startswith("/mnt/") and not m.group(1).startswith(("/mnt/c/", "/mnt/x/")):
            out.append(finding(rel, n, "unix_home", m.group(1)))
        elif user and user.lower() not in GENERIC_USERS and not user.startswith("<"):
            out.append(finding(rel, n, "unix_home", "home of %s" % user))
    if SECRET_BODY.search(line):
        out.append(finding(rel, n, "secret", "token or private-key marker"))
    for m in ASSIGN.finditer(line):
        val = m.group(2)
        if PLACEHOLDER.match(val) or "%" in val or "{" in val:
            continue
        out.append(finding(rel, n, "secret_assign", "assigned %s" % m.group(1)))


def scan_file(root, path):
    rel = rel_posix(root, path)
    hits = []
    if is_local_config(rel):
        hits.append(finding(rel, 0, "local_config", "gitignored local config must not be committed"))
    if is_key_file(rel):
        hits.append(finding(rel, 0, "key_file", "key or certificate file"))
    try:
        size = os.path.getsize(path)
    except OSError:
        return hits
    if size > MAX_BYTES:
        return hits
    try:
        raw = Path(path).read_bytes()
    except OSError:
        return hits
    if b"\0" in raw[:4096]:
        return hits
    text = raw.decode("utf-8", "ignore")
    for n, line in enumerate(text.splitlines(), 1):
        scan_line(rel, n, line, hits)
    return hits


def walk_tree(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in dirnames
            if not SKIP_DIR.search(os.path.join(dirpath, d) + os.sep)
            and d not in {".git", "__pycache__", "node_modules"}
        ]
        for name in filenames:
            yield Path(dirpath) / name


def list_from_git(root, mode):
    if mode == "staged":
        r = git(root, "diff", "--cached", "--name-only", "-z")
    else:
        r = git(root, "ls-files", "-z")
    if r.returncode != 0:
        return None, (r.stderr or r.stdout or "git failed").strip()
    names = [n for n in r.stdout.split("\0") if n]
    paths = []
    for n in names:
        p = (root / n).resolve()
        if p.is_file():
            paths.append(p)
    return paths, None


def staged_names(root):
    r = git(root, "diff", "--cached", "--name-only", "-z")
    if r.returncode != 0:
        return []
    return [n for n in r.stdout.split("\0") if n]


def check_gitignore(root):
    gi = root / ".gitignore"
    hits = []
    if not gi.is_file():
        hits.append(finding(".gitignore", 0, "missing_ignore", "no .gitignore"))
        return hits
    text = gi.read_text(encoding="utf-8", errors="replace")
    for pat in IGNORE_MUST:
        if pat not in text:
            hits.append(finding(".gitignore", 0, "missing_ignore", "pattern %s is not in .gitignore" % pat))
    return hits


def scan(root, mode):
    findings = []
    findings.extend(check_gitignore(root))
    files = []
    if mode == "tree":
        files = [p for p in walk_tree(root) if not skip_path(root, p)]
    else:
        listed, err = list_from_git(root, mode)
        if err is not None:
            return None, err
        files = [p for p in listed if not skip_path(root, p)]
    scanned = 0
    for p in files:
        if skip_path(root, p):
            continue
        scanned += 1
        findings.extend(scan_file(root, p))
    # Dedup identical rows
    seen = set()
    uniq = []
    for f in findings:
        key = (f["file"], f["line"], f["kind"], f["detail"])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(f)
    return {"findings": uniq, "files_scanned": scanned}, None


def emit(payload, as_json, stream=None):
    if stream is None:
        stream = sys.stdout
    if as_json:
        stream.write(json.dumps(payload, ensure_ascii=True) + "\n")
        return
    findings = payload.get("findings") or []
    if not findings:
        stream.write("sanitize_for_github: OK (%s files)\n" % payload.get("files_scanned", 0))
        return
    stream.write("sanitize_for_github: %d finding(s)\n" % len(findings))
    for f in findings:
        loc = f["file"] if not f["line"] else "%s:%d" % (f["file"], f["line"])
        stream.write("%s  [%s] %s\n" % (loc, f["kind"], f["detail"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=None)
    ap.add_argument("--mode", choices=("staged", "tracked", "tree"), default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--by", default=None, help="Rewrite redaction: must be 'user'")
    ap.add_argument("--dry-run", action="store_true", help="With --by user: show redactions, do not write")
    try:
        args = ap.parse_args(argv)
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else 2
        return 2 if code else 0

    if args.by is not None or args.dry_run:
        if args.by != "user":
            msg = {"ok": False, "code": 3, "error": "ENV_BLOCKED: --by user is required for sanitization rewrite"}
            if args.json:
                print(json.dumps(msg))
            else:
                print("ERROR: --by user is required for sanitization rewrite", file=sys.stderr)
            return 3
        root = find_root(args.root)
        if root is None:
            if args.json:
                print(json.dumps({"ok": False, "code": 1, "error": "kit root not found"}))
            else:
                print("ERROR: Kit root not found", file=sys.stderr)
            return 1
        log_entry = rewrite_tree(root, args.dry_run)
        if args.json:
            print(json.dumps({"ok": True, "code": 0, **log_entry}, ensure_ascii=True))
        else:
            print("Sanitize %scomplete:" % ("(DRY RUN) " if args.dry_run else ""))
            print("  Files scanned: %s" % log_entry["files_scanned"])
            print("  Files modified: %s" % log_entry["files_modified"])
            print("  Changes: %s" % len(log_entry["changes"]))
            if log_entry["changes"]:
                print("\nFirst 10 changes:")
                for change in log_entry["changes"][:10]:
                    print("  %s" % change)
            if args.dry_run and log_entry["changes"]:
                print("\nRun without --dry-run to apply changes (requires --by user)")
        return 0

    root = find_root(args.root)
    if root is None:
        msg = {"ok": False, "code": 3, "error": "kit root not found"}
        if args.json:
            print(json.dumps(msg))
        else:
            print("ERROR: kit root not found (need project.yaml, .claude or --root)", file=sys.stderr)
        return 3

    mode = args.mode
    if mode is None:
        if git_ok() and (root / ".git").exists():
            mode = "staged" if staged_names(root) else "tracked"
        else:
            mode = "tree"

    if mode in ("staged", "tracked"):
        if not git_ok():
            if args.json:
                print(json.dumps({"ok": False, "code": 3, "error": "git not on PATH"}))
            else:
                print("ERROR: git not on PATH (use --mode tree)", file=sys.stderr)
            return 3
        if not (root / ".git").exists():
            if args.json:
                print(json.dumps({"ok": False, "code": 3, "error": "not a git repo"}))
            else:
                print("ERROR: not a git repo (use --mode tree)", file=sys.stderr)
            return 3

    data, err = scan(root, mode)
    if err is not None:
        if args.json:
            print(json.dumps({"ok": False, "code": 3, "error": err, "mode": mode}))
        else:
            print("ERROR:", err, file=sys.stderr)
        return 3

    code = 1 if data["findings"] else 0
    payload = {
        "ok": code == 0,
        "code": code,
        "mode": mode,
        "root": str(root),
        "files_scanned": data["files_scanned"],
        "findings": data["findings"],
    }
    emit(payload, args.json)
    return code


if __name__ == "__main__":
    sys.exit(main())
