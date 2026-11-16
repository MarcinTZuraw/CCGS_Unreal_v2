#!/usr/bin/env python3
"""Require an existing measurement file before a performance number is used."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def find_root():
    here = Path(__file__).resolve()
    for p in [here, *here.parents]:
        if (p / "project.yaml").is_file() and (p / ".claude").is_dir():
            return p
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="Gate a world-optimization number on a file.")
    ap.add_argument("--source")
    args = ap.parse_args(argv)
    root = find_root()
    if root is None:
        print("budget: kit root not found", file=sys.stderr)
        return 2
    if not args.source:
        print("budget: no number without a measurement file", file=sys.stderr)
        return 2
    path = (root / args.source.replace("\\", "/")).resolve()
    try:
        rel = path.relative_to(root.resolve())
    except ValueError:
        print("budget: source is outside the kit", file=sys.stderr)
        return 1
    if not path.is_file():
        print("budget: measurement file is missing", file=sys.stderr)
        return 1
    print("budget: quote numbers only from %s" % rel.as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
