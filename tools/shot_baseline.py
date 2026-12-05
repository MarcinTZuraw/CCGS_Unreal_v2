#!/usr/bin/env python3
"""Pin and compare HighResShot PNGs by SHA-256 + IHDR. No SSIM.

  python tools/shot_baseline.py pin --file PNG --map /Game/... --engine 5.7|5.8 --by user
  python tools/shot_baseline.py compare --file PNG [--root DIR]

Manifest: production/qa/baselines/manifest.json (gitignored).
Exit: 0 PASS, 1 REGRESSION_DETECTED, 2 USAGE, 3 NOT ASSESSED / --by not user.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from datetime import datetime, timezone
from pathlib import Path


def find_root(arg=None):
    if arg:
        p = Path(arg).resolve()
        if (p / "project.yaml").is_file() or (p / ".claude").is_dir():
            return p
        return None
    cur = Path(__file__).resolve().parent.parent
    return cur if (cur / "project.yaml").is_file() else None


def ihdr(path):
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    # IHDR is the first chunk
    length = struct.unpack(">I", data[8:12])[0]
    if data[12:16] != b"IHDR" or length < 8:
        raise ValueError("no IHDR")
    w, h = struct.unpack(">II", data[16:24])
    return hashlib.sha256(data).hexdigest(), w, h


def manifest_path(root):
    return root / "production" / "qa" / "baselines" / "manifest.json"


def load_manifest(root):
    p = manifest_path(root)
    if not p.is_file():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def save_manifest(root, rows):
    p = manifest_path(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rows, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def rel_posix(root, path):
    path = Path(path).resolve()
    try:
        return path.relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.name


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("action", choices=("pin", "compare"))
    ap.add_argument("--file", required=True)
    ap.add_argument("--map", default="")
    ap.add_argument("--engine", choices=("5.7", "5.8"), default="5.7")
    ap.add_argument("--by")
    ap.add_argument("--root")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    root = find_root(a.root)
    if root is None:
        print("ERROR: kit root not found", file=sys.stderr)
        return 3
    png = Path(a.file)
    if not png.is_file():
        print("USAGE: PNG not found", file=sys.stderr)
        return 2
    try:
        digest, w, h = ihdr(png)
    except ValueError as e:
        print("USAGE: %s" % e, file=sys.stderr)
        return 2
    rel = rel_posix(root, png)
    if a.action == "pin":
        if a.by != "user":
            print("ERROR: pin requires --by user", file=sys.stderr)
            return 3
        rows = [r for r in load_manifest(root) if r.get("path") != rel]
        rows.append({
            "path": rel, "sha256": digest, "width": w, "height": h,
            "map": a.map, "engine": a.engine, "by": "user",
            "date": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        })
        save_manifest(root, rows)
        payload = {"ok": True, "code": 0, "verdict": "PINNED", "sha256": digest, "width": w, "height": h}
        print(json.dumps(payload) if a.json else "PINNED %s %dx%d %s" % (rel, w, h, digest[:12]))
        return 0
    rows = [r for r in load_manifest(root) if r.get("path") == rel]
    if not rows:
        payload = {"ok": False, "code": 3, "verdict": "NOT_ASSESSED", "message": "no manifest row"}
        print(json.dumps(payload) if a.json else "NOT ASSESSED: no baseline for %s" % rel)
        return 3
    row = rows[-1]
    match = row["sha256"] == digest and row["width"] == w and row["height"] == h
    if match:
        payload = {"ok": True, "code": 0, "verdict": "PASS", "sha256": digest}
        print(json.dumps(payload) if a.json else "PASS")
        return 0
    payload = {
        "ok": False, "code": 1, "verdict": "REGRESSION_DETECTED",
        "expected": row, "got": {"sha256": digest, "width": w, "height": h},
    }
    print(json.dumps(payload) if a.json else "FAIL REGRESSION_DETECTED")
    return 1


if __name__ == "__main__":
    sys.exit(main())
