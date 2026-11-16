#!/usr/bin/env python3
"""Print the world-department scope. Refuses to invent a sector list."""
from __future__ import annotations

import json
import sys
from pathlib import Path


def find_root():
    here = Path(__file__).resolve()
    for p in [here, *here.parents]:
        if (p / "project.yaml").is_file() and (p / ".claude").is_dir():
            return p
    return None


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--list-sectors" in argv:
        print("scope: refusing to invent a sector list", file=sys.stderr)
        return 1
    root = find_root()
    if root is None:
        print("scope: kit root not found", file=sys.stderr)
        return 2
    org_path = root / "production" / "team" / "departments.json"
    with open(org_path, encoding="utf-8") as fh:
        org = json.load(fh)
    mission = org["departments"]["world"]["mission"]
    print(mission)
    truth = (root / "PROJECT_TRUTH.md").read_text(encoding="utf-8")
    if "Osiem sektorów" in truth:
        print("PROJECT_TRUTH: osiem sektorów jest zakresem, nie zatwierdzoną listą")
    return 0


if __name__ == "__main__":
    sys.exit(main())
