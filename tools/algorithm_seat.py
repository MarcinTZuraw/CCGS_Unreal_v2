#!/usr/bin/env python3
"""Print the multi-task algorithm checklist for one of the 12 switchable seats.

  python tools/algorithm_seat.py <agent-id> [--root DIR] [--json]

Exit 0 printed; 2 usage/unknown id; 3 id is not an algorithm seat.
Source: production/team/algorithm-seats.json (same list as the studio GUI).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def find_root(arg=None):
    if arg:
        p = Path(arg).resolve()
        if (p / "production" / "team" / "algorithm-seats.json").is_file():
            return p
    cur = Path(__file__).resolve().parent.parent
    if (cur / "production" / "team" / "algorithm-seats.json").is_file():
        return cur
    return None


def load_seats(root):
    p = Path(root) / "production" / "team" / "algorithm-seats.json"
    return json.loads(p.read_text(encoding="utf-8"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("agent")
    ap.add_argument("--root")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    root = find_root(a.root)
    if root is None:
        print("ERROR: algorithm-seats.json not found", file=sys.stderr)
        return 3
    blob = load_seats(root)
    seats = blob.get("seats") or blob
    if a.agent not in seats:
        known = sorted(seats)
        if a.agent.replace("_", "-") in seats:
            a.agent = a.agent.replace("_", "-")
        else:
            print("ERROR: unknown id %s (not an algorithm seat). Known: %s" % (a.agent, ", ".join(known)), file=sys.stderr)
            return 2 if a.agent in known else 3
    spec = seats[a.agent]
    payload = {"ok": True, "code": 0, "id": a.agent, "owns": spec.get("owns"), "purpose": spec.get("purpose"), "steps": spec.get("steps") or []}
    if a.json:
        print(json.dumps(payload, ensure_ascii=True))
        return 0
    print("%s  %s" % (a.agent, spec.get("owns", "")))
    print(spec.get("purpose") or "")
    for i, step in enumerate(spec.get("steps") or [], 1):
        print("%d. %s — %s" % (i, step.get("title"), step.get("detail")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
