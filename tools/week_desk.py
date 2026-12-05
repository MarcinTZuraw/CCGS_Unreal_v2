#!/usr/bin/env python3
"""One English week snapshot from existing kit files. Stdlib only. Read-only.

  python tools/week_desk.py [--out FILE] [--root DIR] [--json]

Writes production/session-state/week-desk.txt (gitignored). Missing sources are
NOT ASSESSED. Exit 0 if the report was written; 2 usage; 3 kit root not found.
Does not STOP on a red project. Spec: docs/STUDIO-WEEK-PRO.md function 1.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT_TOOLS = HERE
PY = sys.executable
MAX_LINES = 40


def find_root(arg=None):
    if arg:
        p = Path(arg).resolve()
        if (p / "project.yaml").is_file() or (p / ".claude").is_dir():
            return p
        return None
    env = os.environ.get("CCGS_ROOT") or os.environ.get("CLAUDE_PROJECT_DIR")
    if env and Path(env).is_dir():
        cand = Path(env).resolve()
        if (cand / "project.yaml").is_file() or (cand / ".claude").is_dir():
            return cand
    cur = Path.cwd().resolve()
    while True:
        if (cur / "project.yaml").is_file() or (cur / ".claude").is_dir():
            return cur
        if cur.parent == cur:
            return None
        cur = cur.parent


def local_engine_value(root, key):
    p = root / "project.local.yaml"
    try:
        text = p.read_text(encoding="utf-8-sig")
    except OSError:
        return None
    blk = re.search(r"(?m)^engine:[ \t]*(?:#.*)?$\n((?:^(?:[ \t]+.*|[ \t]*)$\n?)*)", text)
    if not blk:
        return None
    m = re.search(
        r"(?m)^  %s:[ ]*(?:'([^']*)'|\"([^\"]*)\"|([^#\s][^#]*?))[ ]*(?:#.*)?$" % re.escape(key),
        blk.group(1),
    )
    if not m:
        return None
    return next(g for g in m.groups() if g is not None).strip() or None


def run_tool(root, script, *args):
    cmd = [PY, str(KIT_TOOLS / script), "--root", str(root), *args]
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def na(reason):
    return "NOT ASSESSED — %s" % reason


def step_line(root):
    r = run_tool(root, "step.py", "--json", "status", "--strict")
    if r.returncode not in (0, 1, 2, 3) and not (r.stdout or "").strip():
        return na("step.py did not run"), {"code": r.returncode, "stderr": (r.stderr or "").strip()[:200]}
    try:
        obj = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        msg = (r.stdout or r.stderr or "").strip().splitlines()
        return (msg[0] if msg else na("step.py produced no JSON")), {"code": r.returncode}
    data = obj.get("data") or {}
    stop = data.get("stop")
    n = len(data.get("checkpoints") or [])
    bit = "STOP active" if stop else "STOP not active"
    return "step status exit %s: %s; %d checkpoint(s). %s" % (
        obj.get("code", r.returncode), bit, n, obj.get("message") or "",
    ), {"code": obj.get("code", r.returncode), "stop": bool(stop), "checkpoints": n}


def gap_line(root):
    r = run_tool(root, "team.py", "gap", "list", "--status", "open")
    if r.returncode != 0:
        return na("gap list exit %s" % r.returncode), {"code": r.returncode}
    rows = [ln.strip() for ln in (r.stdout or "").splitlines() if ln.strip()]
    if not rows:
        return "open gaps: none (or production/gaps missing).", {"count": 0, "ids": []}
    ids = []
    for ln in rows:
        parts = ln.split()
        ids.append(parts[-1] if parts else ln)
    shown = ids[:8]
    extra = "" if len(ids) <= 8 else " (+%d)" % (len(ids) - 8)
    return "open gaps: %d. %s%s" % (len(ids), ", ".join(shown), extra), {"count": len(ids), "ids": ids}


def stop_line(root):
    p = root / "production" / "STOP"
    if p.is_file():
        return "production/STOP: present.", {"present": True}
    return "production/STOP: absent.", {"present": False}


def sprint_line(root):
    d = root / "production" / "sprints"
    if not d.is_dir():
        return na("production/sprints/ missing"), {"name": None}
    files = [p for p in d.iterdir() if p.is_file()]
    if not files:
        return na("production/sprints/ empty"), {"name": None}
    newest = max(files, key=lambda p: p.stat().st_mtime)
    ts = datetime.datetime.fromtimestamp(newest.stat().st_mtime, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    return "sprint file: %s (%s)" % (newest.name, ts), {"name": newest.name, "mtime": ts}


def saved_ccgs_line(root):
    up = None
    for key in ("project_5_7", "project_5_8", "project"):
        up = local_engine_value(root, key)
        if up:
            break
    if not up:
        return na("no .uproject in project.local.yaml"), {"log": None}
    upath = Path(up)
    if not upath.is_file():
        return na("named .uproject is not on disk"), {"log": None}
    ccgs = upath.parent / "Saved" / "CCGS"
    if not ccgs.is_dir():
        return na("Saved/CCGS missing under the game project"), {"log": None}
    logs = [p for p in ccgs.rglob("*") if p.is_file()]
    if not logs:
        return na("Saved/CCGS empty"), {"log": None}
    newest = max(logs, key=lambda p: p.stat().st_mtime)
    try:
        rel = newest.relative_to(upath.parent)
    except ValueError:
        rel = Path(newest.name)
    ts = datetime.datetime.fromtimestamp(newest.stat().st_mtime, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    return "last Saved/CCGS file: %s (%s)" % (rel.as_posix(), ts), {"log": rel.as_posix(), "mtime": ts}


def scenario_line(root):
    r = run_tool(root, "team.py", "scenario", "check")
    text = ((r.stdout or "") + "\n" + (r.stderr or "")).strip()
    first = text.splitlines()[0] if text else na("scenario check produced no output")
    if len(first) > 120:
        first = first[:117] + "..."
    state = "INCOMPLETE" if r.returncode != 0 else "complete"
    return "scenario check: %s. %s" % (state, first), {"code": r.returncode, "state": state}


def build_report(root):
    data = {}
    lines = [
        "CCGS week desk",
        "root: %s" % root.as_posix(),
        "written: %s" % datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "",
    ]
    for key, fn in (
        ("stop_file", stop_line),
        ("step", step_line),
        ("gaps", gap_line),
        ("sprint", sprint_line),
        ("saved_ccgs", saved_ccgs_line),
        ("scenario", scenario_line),
    ):
        text, payload = fn(root)
        data[key] = payload
        lines.append(text)
    ledger = root / "production" / "finance" / "cost-ledger.json"
    if ledger.is_file():
        try:
            blob = json.loads(ledger.read_text(encoding="utf-8"))
            total = sum(e.get("usd") or 0 for e in blob.get("entries") or [])
            lines.append("cost ledger: %d entries, %.2f usd (owner-typed)" % (len(blob.get("entries") or []), total))
            data["cost_ledger"] = {"entries": len(blob.get("entries") or []), "usd": total}
        except (OSError, ValueError):
            lines.append("cost ledger: NOT ASSESSED — unreadable")
    lines.append("")
    lines.append("Resume with production/session-state/active.md if it exists. This desk does not approve truth.")
    if len(lines) > MAX_LINES:
        lines = lines[: MAX_LINES - 1] + ["(truncated)"]
    return "\n".join(lines) + "\n", data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root")
    ap.add_argument("--out")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    root = find_root(a.root)
    if root is None:
        msg = "kit root not found (need project.yaml or .claude/)"
        if a.json:
            print(json.dumps({"ok": False, "code": 3, "message": msg, "data": {}}, ensure_ascii=False, sort_keys=True))
        else:
            print(msg, file=sys.stderr)
        return 3
    text, data = build_report(root)
    out = Path(a.out) if a.out else root / "production" / "session-state" / "week-desk.txt"
    if a.out:
        out = out if out.is_absolute() else (Path.cwd() / out)
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    except OSError as e:
        msg = "could not write %s: %s" % (out, e)
        if a.json:
            print(json.dumps({"ok": False, "code": 2, "message": msg, "data": {}}, ensure_ascii=False, sort_keys=True))
        else:
            print(msg, file=sys.stderr)
        return 2
    msg = "wrote %s (%d lines)" % (out.as_posix(), text.count("\n"))
    payload = {"ok": True, "code": 0, "message": msg, "data": {"path": out.as_posix(), "lines": text.count("\n"), **data}}
    if a.json:
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str))
    else:
        print(msg)
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
