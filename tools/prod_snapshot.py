#!/usr/bin/env python3
"""Snapshot gitignored production folders. Restore extracts to _DO_USUNIECIA only.

  python tools/prod_snapshot.py snapshot --by user [--root DIR]
  python tools/prod_snapshot.py restore --id STAMP --by user [--root DIR]

Exit 0 packed/extracted; 1 missing/hash mismatch; 2 usage; 3 --by not user.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

INCLUDE = (
    "production/journal",
    "production/locks",
    "production/gaps",
    "production/handoffs",
    "production/session-state",
    "production/qa/truth",
    "production/qa/baselines",
    "production/questions",
)


def find_root(arg=None):
    if arg:
        p = Path(arg).resolve()
        return p if (p / "project.yaml").is_file() or (p / ".claude").is_dir() else None
    return Path(__file__).resolve().parent.parent


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def rotate(root, backups):
    tars = sorted(backups.glob("prod-*.tar"), reverse=True)
    for old in tars[7:]:
        park = root / "_DO_USUNIECIA" / "backups"
        park.mkdir(parents=True, exist_ok=True)
        shutil.move(str(old), str(park / old.name))
        side = old.with_suffix(".json")
        if side.is_file():
            shutil.move(str(side), str(park / side.name))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("action", choices=("snapshot", "restore"))
    ap.add_argument("--by")
    ap.add_argument("--id")
    ap.add_argument("--root")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.by != "user":
        print("ERROR: --by user required", file=sys.stderr)
        return 3
    root = find_root(a.root)
    if root is None:
        return 2
    backups = root / "backups"
    if a.action == "snapshot":
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%MZ")
        backups.mkdir(parents=True, exist_ok=True)
        tar_path = backups / ("prod-%s.tar" % stamp)
        included = []
        with tarfile.open(tar_path, "w") as tar:
            for rel in INCLUDE:
                src = root / rel
                if src.exists():
                    tar.add(src, arcname=rel)
                    included.append(rel)
        digest = sha256_file(tar_path)
        meta = {"stamp": stamp, "sha256": digest, "included": included, "file": tar_path.name}
        tar_path.with_suffix(".json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        rotate(root, backups)
        print(json.dumps(meta) if a.json else "snapshot %s %s" % (tar_path.name, digest[:12]))
        return 0
    if not a.id:
        print("USAGE: restore needs --id STAMP", file=sys.stderr)
        return 2
    tar_path = backups / ("prod-%s.tar" % a.id)
    if not tar_path.is_file():
        # allow full filename
        tar_path = backups / a.id
        if not tar_path.is_file():
            print("ERROR: archive missing", file=sys.stderr)
            return 1
    meta_p = tar_path.with_suffix(".json")
    if meta_p.is_file():
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        if sha256_file(tar_path) != meta.get("sha256"):
            print("ERROR: hash mismatch", file=sys.stderr)
            return 1
    dest = root / "_DO_USUNIECIA" / ("restore-%s" % tar_path.stem)
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tar_path, "r") as tar:
        tar.extractall(dest)
    print("extracted to %s" % dest.as_posix())
    print("Owner copies back. Agents do not replace live production/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
