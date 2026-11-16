#!/usr/bin/env python3
"""Block a lore write that has no source. Does not write the lore file."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

NARRATIVE = "design/narrative/"


def find_root():
    here = Path(__file__).resolve()
    for p in [here, *here.parents]:
        if (p / "project.yaml").is_file() and (p / ".claude").is_dir():
            return p
    return None


def norm(path):
    return path.replace("\\", "/").lstrip("./")


def is_lore(path):
    low = norm(path).lower()
    name = Path(low).name
    return low.startswith(NARRATIVE) or "kanon" in name or "proteus" in name or "lore" in name


def main(argv=None):
    ap = argparse.ArgumentParser(description="Require a source before a lore write.")
    ap.add_argument("--path", required=True)
    ap.add_argument("--source")
    args = ap.parse_args(argv)
    root = find_root()
    if root is None:
        print("guard: kit root not found", file=sys.stderr)
        return 2
    if not is_lore(args.path):
        print("guard: %s is not a lore path" % args.path)
        return 0
    if not args.source:
        print("guard: no lore write without a source. File a gap. Do not invent kanon text.", file=sys.stderr)
        return 1
    if args.source == "user":
        print("guard: source is the user. Do not add facts beyond what they gave.")
        return 0
    path = (root / norm(args.source)).resolve()
    try:
        rel = path.relative_to(root.resolve())
    except ValueError:
        print("guard: source is outside the kit", file=sys.stderr)
        return 1
    if not path.is_file():
        print("guard: source file is missing", file=sys.stderr)
        return 1
    print("guard: source %s. Do not add facts beyond that file." % rel.as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
