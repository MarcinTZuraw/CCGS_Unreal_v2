#!/usr/bin/env python3
"""Build one release zip + SHA256SUMS into dist/ (gitignored) or --out DIR.

  python tools/build_release.py [--out DIR] [--verify]

Excludes: .git, dist, caches, local/personal files, _wylaczone_* folders, runtime state (locks, journal days, session logs),
*.bak-team-init, Markdown files marked `kit: exclude`. --verify unpacks the zip into a clean temp dir, runs team-init there twice (second run must change nothing)
and runs `team.py validate` inside the unpacked release itself. Deterministic file order and timestamps (same input => same zip).
"""
import argparse
import hashlib
import io
import os
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "dist", "__pycache__", "node_modules", ".scratch", "session-logs", "session-state", "locks", "agent-memory", "sandbox", "sandboxes"}
SKIP_PREFIX = ("_wylaczone",)
SKIP_FILES = {"project.local.yaml", "CLAUDE.local.md", "settings.local.json", "previous-day.md"}
SKIP_SUFFIX = (".pyc", ".bak-team-init", ".lck", ".tmp", ".takeover")
# A Markdown file carrying a `kit: exclude` line (gap frontmatter, or an HTML comment) belongs to this studio's own
# project state (framework gaps, the P.P. canon) and is not copied into the template a new game starts from.
KIT_EXCLUDE = re.compile(r"^(?:<!--\s*)?kit: exclude\b", re.M)


def kit_excluded(path):
    if not path.endswith(".md"):
        return False
    with io.open(path, encoding="utf-8", errors="replace") as fh:
        return bool(KIT_EXCLUDE.search(fh.read()))


def files():
    out = []
    for r, ds, fs in os.walk(ROOT):
        ds[:] = sorted(d for d in ds if d not in SKIP_DIRS and not d.startswith(SKIP_PREFIX))
        for f in sorted(fs):
            if f in SKIP_FILES or f.endswith(SKIP_SUFFIX) or kit_excluded(os.path.join(r, f)):
                continue
            out.append(os.path.join(r, f))
    return out


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def build(out):
    ver = io.open(os.path.join(ROOT, "VERSION"), encoding="utf-8").read().strip()
    os.makedirs(out, exist_ok=True)
    name = "game-studio-ue-%s.zip" % ver
    zp = os.path.join(out, name)
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files():
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            zi = zipfile.ZipInfo(name[:-4] + "/" + rel, (2026, 1, 1, 0, 0, 0))
            zi.external_attr = 0o644 << 16
            zi.compress_type = zipfile.ZIP_DEFLATED
            with open(p, "rb") as fh:
                z.writestr(zi, fh.read())
    with open(os.path.join(out, "SHA256SUMS"), "w", newline="\n") as f:
        f.write("%s  %s\n" % (sha(zp), name))
    return zp


def verify(zp):
    with tempfile.TemporaryDirectory(prefix="release check ") as tmp:
        with zipfile.ZipFile(zp) as z:
            z.extractall(tmp)
            top = os.path.join(tmp, z.namelist()[0].split("/")[0])
        target = os.path.join(tmp, "empty project")
        os.makedirs(target)
        init = os.path.join(top, "tools", "team-init.py")
        for i in (1, 2):
            r = subprocess.run([sys.executable, init, "--target", target], capture_output=True, text=True)
            if r.returncode != 0:
                print("verify FAILED (team-init run %d): %s" % (i, r.stderr or r.stdout))
                return 1
            if i == 1:
                snap = snapshot(target)
        if snap != snapshot(target):
            print("verify FAILED: second team-init run changed files")
            return 1
        r = subprocess.run([sys.executable, os.path.join(top, "tools", "team.py"), "validate"], cwd=top, capture_output=True, text=True)
        if r.returncode != 0:
            print("verify FAILED (validate): %s" % (r.stdout + r.stderr))
            return 1
    print("verify OK")
    return 0


def snapshot(root):
    res = {}
    for r, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(r, f)
            res[os.path.relpath(p, root)] = sha(p)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args()
    zp = build(a.out)
    print("%s\n  sha256 %s" % (zp, sha(zp)))
    return verify(zp) if a.verify else 0


if __name__ == "__main__":
    sys.exit(main())
