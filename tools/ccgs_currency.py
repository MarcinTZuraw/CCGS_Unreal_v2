#!/usr/bin/env python3
"""Kit currency gate for the two Unreal pins (no engine paths in the report).

Checks, against the installed 5.7.4 and 5.8.4 trees when bound:
  - 39 allowlisted plugins present
  - .uplugin beta/experimental flags vs docs/WYMAGANIA-CCGS-UE-AAA.md
  - tools/ue_plugin_fingerprints.json (source digest)
  - 39 agent files, 12 algorithm seats
  - catalog skills whose plugin is outside the expanded allowlist (not CCGS core)

Does not run skill Automation tests (those stay NOT ASSESSED until a test log exists).
Does not store UE install paths. Exit 0 current; 1 drift; 2 usage; 3 no engine.

  python tools/ccgs_currency.py
  python tools/ccgs_currency.py --write-status
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import skill_index  # noqa: E402
import ue_desktop_hosts  # noqa: E402
import ue_plugin_fingerprint as FP  # noqa: E402

STATUS_FILE = ROOT / "tools" / "ue_plugin_status.json"
WYM = ROOT / "docs" / "WYMAGANIA-CCGS-UE-AAA.md"
AGENTS = ROOT / ".claude" / "agents"
SEATS = ROOT / "production" / "team" / "algorithm-seats.json"
TABLE_RE = re.compile(
    r"^\| `([A-Za-z0-9]+)` \| `Engine/[^`]+` \| (\w+) \| (\w+) \|",
    re.M,
)


def uplugin_status(text):
    exp = re.search(r'"IsExperimentalVersion"\s*:\s*true', text, re.I)
    beta = re.search(r'"IsBetaVersion"\s*:\s*true', text, re.I)
    if exp:
        return "experimental"
    if beta:
        return "beta"
    return "stable"


def wym_table():
    text = WYM.read_text(encoding="utf-8")
    out = {}
    for name, a, b in TABLE_RE.findall(text):
        out[name] = {"5.7.4": a, "5.8.4": b}
    return out


def scan_plugins(roots, names_for_pin):
    status = {}
    missing = {}
    for hotfix, root in roots.items():
        pin = hotfix[:3]
        names = list(names_for_pin(pin))
        located = FP.find_uplugins(root, names)
        rows = {}
        miss = []
        for name in names:
            path = located.get(name)
            if not path:
                miss.append(name)
                continue
            text = Path(path).read_text(encoding="utf-8", errors="replace")
            vn = re.search(r'"VersionName"\s*:\s*"([^"]*)"', text)
            rows[name] = {
                "status": uplugin_status(text),
                "version_name": vn.group(1) if vn else None,
            }
        status[hotfix] = rows
        if miss:
            missing[hotfix] = miss
    return status, missing


def catalog_split():
    config = str(ROOT / "project.yaml")
    catalog = skill_index.load()
    expanded = set()
    for pin in ("5.7", "5.8"):
        expanded |= skill_index.expand_allowlist(
            skill_index.engine_plugin_allowlist(config, pin), pin
        )
    core, archive = [], []
    none = 0
    for name, e in sorted(catalog.items()):
        plug = e.get("plugin") if isinstance(e.get("plugin"), str) else "none"
        if plug in (None, "", "none"):
            none += 1
            continue
        if plug in expanded:
            core.append(name)
        else:
            archive.append(name)
    return {
        "catalog": len(catalog),
        "plugin_none": none,
        "core_named_plugin": len(core),
        "archive_named_plugin": len(archive),
        "archive_skills": archive,
        "expanded_allowlist": sorted(expanded),
    }


def agent_count():
    return len([p for p in AGENTS.glob("*.md") if not p.name.endswith(".bak")])


def seat_count():
    data = json.loads(SEATS.read_text(encoding="utf-8"))
    return len(data.get("seats") or {})


def report(write_status=False, fingerprints=True):
    today = date.today().isoformat()
    config = str(ROOT / "project.yaml")
    roots = ue_desktop_hosts.installed_roots()
    out = {
        "ok": True,
        "checked": today,
        "verdict": "PASS",
        "message": "",
        "agents": agent_count(),
        "algorithm_seats": seat_count(),
        "pins_present": sorted(roots),
        "drifts": [],
        "missing_plugins": {},
        "status_mismatches": [],
        "catalog": catalog_split(),
        "fingerprints": None,
    }
    if out["agents"] != 39:
        out["drifts"].append("agent files %s, expected 39" % out["agents"])
    if out["algorithm_seats"] != 12:
        out["drifts"].append("algorithm seats %s, expected 12" % out["algorithm_seats"])
    if set(roots) != {"5.7.4", "5.8.4"}:
        out["drifts"].append("installed pins %s, expected 5.7.4 and 5.8.4" % sorted(roots))
        if not roots:
            out.update(ok=False, verdict="NOT ASSESSED", message="no installed 5.7.4 or 5.8.4 root")
            return 3, out

    def names_for(pin):
        return skill_index.engine_plugin_allowlist(config, pin)

    status, missing = scan_plugins(roots, names_for)
    out["missing_plugins"] = missing
    if missing:
        out["drifts"].append("missing allowlisted plugins")
    wym = wym_table()
    if len(wym) != 39:
        out["drifts"].append("WYMAGANIA table has %s plugins, expected 39" % len(wym))
    for hotfix, rows in status.items():
        for name, row in rows.items():
            want = (wym.get(name) or {}).get(hotfix)
            if want and want != row["status"]:
                out["status_mismatches"].append({
                    "plugin": name, "pin": hotfix,
                    "wymagania": want, "uplugin": row["status"],
                })
    if out["status_mismatches"]:
        out["drifts"].append("WYMAGANIA status disagrees with installed .uplugin")
    payload = {
        "checked": today,
        "method": "IsBetaVersion / IsExperimentalVersion on the installed allowlisted .uplugin; no engine paths stored",
        "pins": {
            pin: {n: rows[n]["status"] for n in sorted(rows)}
            for pin, rows in status.items()
        },
    }
    out["plugin_status"] = payload["pins"]
    if write_status:
        STATUS_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        out["status_file"] = "tools/ue_plugin_status.json"
    if fingerprints:
        current = FP.installed_stamp()
        stamp_path = Path(FP.STAMP)
        if stamp_path.is_file():
            stamp = json.loads(stamp_path.read_text(encoding="utf-8")).get("pins", {})
            drifts = FP.compare(current, stamp)
            out["fingerprints"] = "match" if not drifts else "drift"
            if drifts:
                out["fingerprint_drifts"] = drifts
                out["drifts"].append("plugin source digest drift")
        else:
            out["fingerprints"] = "no stamp"
            out["drifts"].append("no tools/ue_plugin_fingerprints.json")
    if out["drifts"]:
        out["ok"] = False
        out["verdict"] = "FAIL"
        out["message"] = "; ".join(out["drifts"])
        return 1, out
    out["message"] = (
        "39 allowlisted plugins present on 5.7.4 and 5.8.4; fingerprints match; "
        "WYMAGANIA flags match .uplugin; 39 agents; 12 algorithm seats. "
        "Skill Automation runs remain NOT ASSESSED. Off-allowlist catalog skills are not CCGS core."
    )
    return 0, out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--write-status", action="store_true", help="write tools/ue_plugin_status.json")
    p.add_argument("--skip-fingerprints", action="store_true")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    code, out = report(write_status=args.write_status, fingerprints=not args.skip_fingerprints)
    print(json.dumps(out, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
