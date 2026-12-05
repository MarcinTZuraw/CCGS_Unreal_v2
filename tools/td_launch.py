#!/usr/bin/env python3
"""Technical Director launch gate: web research, optional CCGS structure update, then START.

Library, engine, plugin and kit-structure currency belongs to technical-director.
CCGS START (/start, desk START, other agents' work) waits until:

  1. python tools/td_launch.py research --by technical-director --notes "..." --source URL
  2. python tools/td_launch.py update --by technical-director --kind none|applied

Exit 0 allowed / recorded; 2 usage; 3 START blocked or not TD.
Does not invent plugins, pip packages or allowlist names. Does not store engine paths.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_REL = Path("production") / "session-state" / "td-launch.json"
OWNER = "technical-director"


def state_path(kit):
    return Path(kit) / STATE_REL


def load(kit):
    p = state_path(kit)
    empty = {
        "research": {"done": False, "by": None, "at": None, "notes": "", "sources": []},
        "update": {"done": False, "kind": None, "by": None, "at": None, "currency_verdict": None},
        "start_allowed": False,
        "message": "CCGS START is blocked until technical-director finishes web research and records update (or none).",
    }
    if not p.is_file():
        return empty
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return empty
    out = empty
    out["research"].update(raw.get("research") or {})
    out["update"].update(raw.get("update") or {})
    out["start_allowed"] = bool(out["research"].get("done") and out["update"].get("done"))
    if out["start_allowed"]:
        out["message"] = "Research and update recorded by technical-director. CCGS START is allowed."
    elif out["research"].get("done"):
        out["message"] = "Research is recorded. technical-director must still record update --kind none|applied."
    return out


def save(kit, data):
    p = state_path(kit)
    p.parent.mkdir(parents=True, exist_ok=True)
    data["start_allowed"] = bool(
        (data.get("research") or {}).get("done") and (data.get("update") or {}).get("done")
    )
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return load(kit)


def require_td(by):
    if by != OWNER:
        raise ValueError("only technical-director may record research or update")


def stamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def record_research(kit, by, notes, sources):
    require_td(by)
    notes = (notes or "").strip()
    src = [s.strip() for s in (sources or []) if str(s).strip()]
    if not notes:
        raise ValueError("research notes are required")
    if not src:
        raise ValueError("at least one --source (URL or named Epic doc) is required")
    data = load(kit)
    data["research"] = {
        "done": True,
        "by": OWNER,
        "at": stamp(),
        "notes": notes,
        "sources": src,
    }
    # a new research cycle clears a previous update until TD records it again
    data["update"] = {
        "done": False, "kind": None, "by": None, "at": None, "currency_verdict": None,
    }
    return save(kit, data)


def record_update(kit, by, kind, run_currency=True):
    require_td(by)
    if kind not in ("none", "applied"):
        raise ValueError("update --kind must be none or applied")
    data = load(kit)
    if not data["research"].get("done"):
        raise ValueError("research first: python tools/td_launch.py research --by technical-director ...")
    verdict = None
    if kind == "applied" and run_currency:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ccgs_currency
        code, cur = ccgs_currency.report(write_status=True, fingerprints=True)
        verdict = cur.get("verdict")
        data["update"] = {
            "done": True,
            "kind": "applied",
            "by": OWNER,
            "at": stamp(),
            "currency_verdict": verdict,
            "currency_exit": code,
        }
    else:
        data["update"] = {
            "done": True,
            "kind": kind,
            "by": OWNER,
            "at": stamp(),
            "currency_verdict": None,
        }
    return save(kit, data)


def allow_start(kit):
    data = load(kit)
    return (0 if data["start_allowed"] else 3), data


def kit_root(arg=None):
    if arg:
        p = Path(arg).resolve()
        if (p / "project.yaml").is_file() or (p / ".claude").is_dir():
            return p
        return None
    if (ROOT / "project.yaml").is_file():
        return ROOT
    return None


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root")
    p.add_argument("--json", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="show the launch gate")
    sub.add_parser("allow-start", help="exit 0 only if START is allowed")
    r = sub.add_parser("research", help="record web research (technical-director only)")
    r.add_argument("--by", required=True)
    r.add_argument("--notes", required=True)
    r.add_argument("--source", action="append", dest="sources")
    u = sub.add_parser("update", help="record optional structure update (technical-director only)")
    u.add_argument("--by", required=True)
    u.add_argument("--kind", required=True, choices=("none", "applied"))
    u.add_argument("--skip-currency", action="store_true")
    args = p.parse_args(argv)
    kit = kit_root(args.root)
    if kit is None:
        print(json.dumps({"ok": False, "message": "kit root not found"}))
        return 3
    try:
        if args.cmd == "status":
            data = load(kit)
            print(json.dumps(data, indent=2))
            return 0 if data["start_allowed"] else 3
        if args.cmd == "allow-start":
            code, data = allow_start(kit)
            print(json.dumps(data, indent=2))
            return code
        if args.cmd == "research":
            data = record_research(kit, args.by, args.notes, args.sources)
            print(json.dumps(data, indent=2))
            return 0
        if args.cmd == "update":
            data = record_update(kit, args.by, args.kind, run_currency=not args.skip_currency)
            print(json.dumps(data, indent=2))
            return 0
    except ValueError as exc:
        print(json.dumps({"ok": False, "message": str(exc)}))
        return 3
    return 2


if __name__ == "__main__":
    sys.exit(main())
