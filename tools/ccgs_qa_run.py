#!/usr/bin/env python3
"""Run CCGS kit QA: full integration, smoke, optional 6-minute load sim.

  python tools/ccgs_qa_run.py
  python tools/ccgs_qa_run.py --all          # integration + smoke + 6 min load
  python tools/ccgs_qa_run.py --load         # 6 min only (2+2+2 at 50/70/90)

Exit 0 all selected parts PASS; 1 any FAIL.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def run_part(name, argv, timeout):
    t0 = datetime.now(timezone.utc)
    r = subprocess.run(
        argv,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    return {
        "name": name,
        "ok": r.returncode == 0,
        "exit": r.returncode,
        "seconds": (datetime.now(timezone.utc) - t0).total_seconds(),
        "tail": ((r.stdout or "") + (r.stderr or ""))[-2500:],
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--all", action="store_true")
    p.add_argument("--load", action="store_true")
    p.add_argument("--seconds", type=int, default=120)
    args = p.parse_args(argv)
    parts = [
        run_part(
            "integration",
            [PY, str(ROOT / "tools" / "test_ccgs_full_integration.py")],
            240,
        ),
        run_part("smoke", [PY, str(ROOT / "tools" / "ccgs_smoke.py")], 120),
    ]
    if args.all or args.load:
        parts.append(run_part(
            "load-sim",
            [PY, str(ROOT / "tools" / "ccgs_load_sim.py"), "--seconds", str(args.seconds)],
            args.seconds * 3 + 90,
        ))
    ok = all(x["ok"] for x in parts)
    out = {
        "ok": ok,
        "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "parts": [{"name": x["name"], "ok": x["ok"], "exit": x["exit"], "seconds": round(x["seconds"], 1)} for x in parts],
        "tails": {x["name"]: x["tail"] for x in parts if not x["ok"]},
    }
    print(json.dumps(out, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
