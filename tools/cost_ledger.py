#!/usr/bin/env python3
"""Owner-typed USD notebook. Does not scrape Claude or estimate tokens.

  python tools/cost_ledger.py add --usd N --by user --note "..."
  python tools/cost_ledger.py report [--root DIR] [--json]
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def find_root(arg=None):
    if arg:
        p = Path(arg).resolve()
        return p if (p / "project.yaml").is_file() or (p / ".claude").is_dir() else None
    return Path(__file__).resolve().parent.parent


def path(root):
    return root / "production" / "finance" / "cost-ledger.json"


def load(root):
    p = path(root)
    if not p.is_file():
        return {"entries": []}
    return json.loads(p.read_text(encoding="utf-8"))


def save(root, data):
    p = path(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("action", choices=("add", "report"))
    ap.add_argument("--usd", type=float)
    ap.add_argument("--by")
    ap.add_argument("--note", default="")
    ap.add_argument("--root")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    root = find_root(a.root)
    if root is None:
        return 2
    if a.action == "add":
        if a.by != "user":
            print("ERROR: --by user required", file=sys.stderr)
            return 3
        if a.usd is None:
            print("USAGE: --usd N", file=sys.stderr)
            return 2
        data = load(root)
        data.setdefault("entries", []).append({
            "usd": a.usd,
            "note": a.note,
            "by": "user",
            "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        })
        save(root, data)
        print("added %.2f usd (%d entries)" % (a.usd, len(data["entries"])))
        return 0
    data = load(root)
    total = sum(e.get("usd") or 0 for e in data.get("entries") or [])
    payload = {"ok": True, "entries": len(data.get("entries") or []), "usd": total}
    if a.json:
        print(json.dumps(payload))
    else:
        print("cost ledger: %d entries, %.2f usd (owner-typed, not estimated)" % (payload["entries"], total))
    return 0


if __name__ == "__main__":
    sys.exit(main())
