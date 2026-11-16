#!/usr/bin/env python3
"""Refuse an NPC edit of an audio path unless an agreement file exists."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def find_root():
    here = Path(__file__).resolve()
    for p in [here, *here.parents]:
        if (p / "project.yaml").is_file() and (p / ".claude").is_dir():
            return p
    return None


def norm(path):
    return path.replace("\\", "/").lstrip("./")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the NPC audio boundary.")
    ap.add_argument("--path", required=True)
    ap.add_argument("--agreement")
    args = ap.parse_args(argv)
    root = find_root()
    if root is None:
        print("audio: kit root not found", file=sys.stderr)
        return 2
    with open(root / "production" / "team" / "boundaries.json", encoding="utf-8") as fh:
        rules = json.load(fh)["rules"]
    rule = next(r for r in rules if r["id"] == "npc-audio-agreement")
    target = norm(args.path).lower()
    hit = next((p for p in rule["paths"] if target.startswith(p.lower())), None)
    if hit is None:
        print("audio: %s is outside the audio prefixes" % args.path)
        return 0
    if not args.agreement:
        print("audio: %s" % rule["reason"], file=sys.stderr)
        return 1
    if not norm(args.agreement).lower().startswith("production/agreements/"):
        print("audio: agreement must be a file under production/agreements/", file=sys.stderr)
        return 1
    agreement = (root / norm(args.agreement)).resolve()
    try:
        agreement.relative_to(root.resolve())
    except ValueError:
        print("audio: agreement is outside the kit", file=sys.stderr)
        return 1
    if not agreement.is_file():
        print("audio: agreement file is missing", file=sys.stderr)
        return 1
    print("audio: agreement file %s" % agreement.relative_to(root.resolve()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
