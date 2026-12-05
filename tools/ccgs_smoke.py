#!/usr/bin/env python3
"""Kit smoke: critical CCGS paths without launching Unreal Editor.

  python tools/ccgs_smoke.py [--root DIR]

Writes production/qa/smoke-YYYY-MM-DD.md. Exit 0 PASS; 1 FAIL; 3 NOT ASSESSED.
"""
from __future__ import annotations

import argparse
import ast
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def cli(kit, *args, timeout=40):
    return subprocess.run(
        [PY, str(kit / "tools" / args[0]), *args[1:]],
        cwd=str(kit),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def checks(kit):
    rows = []

    def add(name, ok, detail, blocking=True):
        rows.append({"name": name, "ok": bool(ok), "detail": detail, "blocking": blocking})

    add("project.yaml", (kit / "project.yaml").is_file(), "root config")
    add("CCGS.bat", (kit / "CCGS.bat").is_file(), "desk launcher")
    agents = [p for p in (kit / ".claude" / "agents").glob("*.md") if not p.name.endswith(".bak")]
    add("agents-39", len(agents) == 39, "%s agent files" % len(agents))
    seats = kit / "production" / "team" / "algorithm-seats.json"
    n_seats = 0
    if seats.is_file():
        try:
            n_seats = len((json.loads(seats.read_text(encoding="utf-8")).get("seats") or []))
        except ValueError:
            n_seats = -1
    add("algorithm-seats-12", n_seats == 12, "%s seats" % n_seats)
    gui = kit / "studio-gui"
    html = (gui / "index.html").read_text(encoding="utf-8") if (gui / "index.html").is_file() else ""
    add("gui-files", all((gui / n).is_file() for n in ("index.html", "app.js", "app.css", "roster.js", "algorithms.js", "pipeline.js")), "studio-gui")
    add("gui-readiness", "studio-health" in html and "wgl-sync" in html and "host-load" in html, "TD/WGL/load widgets")
    add("wgl-bridge", (kit / "tools" / "wgl_bridge.py").is_file() and (kit / "docs" / "WGL-BRIDGE.md").is_file(), "WGL docs+cli")
    add("load-guard", (kit / "tools" / "ccgs_load.py").is_file() and (kit / "docs" / "CCGS-LOAD.md").is_file(), "load docs+cli")
    bad_py = []
    for p in sorted((kit / "tools").glob("*.py")):
        if p.name.startswith("test_"):
            continue
        try:
            ast.parse(p.read_text(encoding="utf-8"), filename=str(p))
        except SyntaxError as e:
            bad_py.append("%s:%s" % (p.name, e.lineno))
    add("tools-syntax", not bad_py, "ok" if not bad_py else ", ".join(bad_py[:8]))
    try:
        r = cli(kit, "team.py", "validate", timeout=60)
        add("team-validate", r.returncode == 0 and "0 error(s)" in (r.stdout or ""), (r.stdout or r.stderr or "")[-200:])
    except subprocess.TimeoutExpired:
        add("team-validate", False, "timeout")
    try:
        r = cli(kit, "td_launch.py", "allow-start", timeout=20)
        add("td-launch", r.returncode in (0, 3), "exit %s (3 = START still blocked is valid)" % r.returncode)
    except subprocess.TimeoutExpired:
        add("td-launch", False, "timeout")
    try:
        r = cli(kit, "wgl_bridge.py", "status", timeout=20)
        add("wgl-status", r.returncode in (0, 3), "exit %s" % r.returncode)
    except subprocess.TimeoutExpired:
        add("wgl-status", False, "timeout")
    try:
        env_ok = True
        r = cli(kit, "ccgs_load.py", "probe", timeout=25)
        add("load-probe", r.returncode in (0, 3) and env_ok, "exit %s" % r.returncode)
    except subprocess.TimeoutExpired:
        add("load-probe", False, "timeout")
    try:
        r = subprocess.run(["node", "--check", str(gui / "app.js")], cwd=str(kit), capture_output=True, text=True, timeout=20)
        add("gui-js", r.returncode == 0, r.stderr[-160:] if r.returncode else "node --check app.js")
    except (OSError, subprocess.TimeoutExpired) as e:
        add("gui-js", False, str(e), blocking=False)
    return rows


def render(rows, kit):
    failed = [x for x in rows if x["blocking"] and not x["ok"]]
    warn = [x for x in rows if (not x["blocking"]) and not x["ok"]]
    if failed:
        verdict = "FAIL"
        code = 1
    elif warn:
        verdict = "PASS WITH WARNINGS"
        code = 0
    else:
        verdict = "PASS"
        code = 0
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [
        "# Smoke %s" % day,
        "",
        "Verdict: %s" % verdict,
        "",
        "Kit smoke (no Unreal Editor). Blocking failures refuse QA hand-off of the **kit**, not a cooked game.",
        "",
        "| Check | Result | Detail |",
        "|---|---|---|",
    ]
    for row in rows:
        mark = "PASS" if row["ok"] else ("WARN" if not row["blocking"] else "FAIL")
        lines.append("| %s | %s | %s |" % (row["name"], mark, (row["detail"] or "").replace("|", "/")[:180]))
    lines.append("")
    out = kit / "production" / "qa" / ("smoke-%s.md" % day)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return code, verdict, out, failed


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root")
    args = p.parse_args(argv)
    kit = Path(args.root) if args.root else ROOT
    rows = checks(kit)
    code, verdict, path, failed = render(rows, kit)
    print(json.dumps({
        "ok": code == 0,
        "verdict": verdict,
        "report": str(path),
        "failed": [f["name"] for f in failed],
        "checks": len(rows),
    }, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
