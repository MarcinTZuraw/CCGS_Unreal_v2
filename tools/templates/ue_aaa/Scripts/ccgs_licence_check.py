#!/usr/bin/env python3
"""Licence gate for packaging (stdlib). Reads Provenance/fx_provenance.csv and Scripts/fx_slots.json (+ fx_overrides.json).

  python Scripts/ccgs_licence_check.py --config Shipping [--project .]

Shipping: any asset or FX row tagged licencja_nieznana (or an unknown tag) -> exit 1 with the list.
Development: prints the same list as a warning and exits 0. Tags: wlasny_PP, producent_1_1, pochodny_od_producenta,
licencja_nieznana, cc0, mit.
"""
import argparse
import csv
import json
import os
import sys

KNOWN = {"wlasny_PP", "producent_1_1", "pochodny_od_producenta", "licencja_nieznana", "cc0", "mit"}
BLOCKED = {"licencja_nieznana"}


def collect(project):
    bad, counts = [], {}
    prov = os.path.join(project, "Provenance", "fx_provenance.csv")
    if os.path.isfile(prov):
        with open(prov, encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                tag = (row.get("licence") or "").strip()
                counts[tag] = counts.get(tag, 0) + 1
                if tag in BLOCKED or tag not in KNOWN:
                    bad.append("%s (%s) from %s" % (row.get("asset"), tag or "no tag", row.get("source")))
    for name in ("fx_slots.json", "fx_overrides.json"):
        p = os.path.join(project, "Scripts", name)
        if not os.path.isfile(p):
            continue
        data = json.load(open(p, encoding="utf-8"))
        for r in (data.get("rows", []) if isinstance(data, dict) else data):
            tag = r.get("Licence", "wlasny_PP")
            if tag in BLOCKED or tag not in KNOWN:
                bad.append("FX row %s (%s)" % (r.get("Name") or r.get("Event"), tag))
    return bad, counts


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="Development")
    ap.add_argument("--project", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args(argv)
    bad, counts = collect(a.project)
    print("licences: " + ", ".join("%s=%d" % kv for kv in sorted(counts.items())))
    if bad and a.config.lower() == "shipping":
        print("BLOCKED: %d asset(s) without a confirmed licence cannot ship:" % len(bad))
        for b in bad:
            print("  " + b)
        return 1
    if bad:
        print("WARNING (allowed in %s, blocked in Shipping): %d asset(s) tagged licencja_nieznana" % (a.config, len(bad)))
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
