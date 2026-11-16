#!/usr/bin/env python3
"""Require exactly four WuGieL proposals. --write records them through team.py."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def find_root():
    here = Path(__file__).resolve()
    for p in [here, *here.parents]:
        if (p / "project.yaml").is_file() and (p / ".claude").is_dir():
            return p
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a WuGieL report before it is filed.")
    ap.add_argument("--scenario")
    ap.add_argument("--defect")
    ap.add_argument("--proposal", action="append", default=[])
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    if not args.scenario or not args.defect:
        print("proposals: scenario and defect are required", file=sys.stderr)
        return 2
    proposals = [p.strip() for p in args.proposal]
    if len(proposals) != 4 or any(not p for p in proposals):
        print("proposals: exactly four non-empty proposals are required", file=sys.stderr)
        return 1
    if not args.write:
        print("proposals: four proposals, not written")
        return 0
    root = find_root()
    if root is None:
        print("proposals: kit root not found", file=sys.stderr)
        return 2
    cmd = [
        sys.executable, str(root / "tools" / "team.py"), "--root", str(root),
        "wugiel", "report", "--scenario", args.scenario, "--defect", args.defect,
    ]
    for p in proposals:
        cmd.extend(["--proposal", p])
    proc = subprocess.run(cmd)
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
