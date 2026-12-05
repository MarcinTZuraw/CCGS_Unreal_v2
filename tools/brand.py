#!/usr/bin/env python3
"""Product name switch. Reads branding.json (the single source of the name).

  python tools/brand.py show            current/sale names and where the old name occurs (counts)
  python tools/brand.py apply [--write] replace names listed in branding.json "files" (dry run unless --write)

Only files listed under "files" are touched; LICENSE, NOTICE, and THIRD_PARTY_NOTICES.md are never edited
(the MIT copyright notice must stay). Nothing is deleted.
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEVER = {"LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md"}


def load():
    with io.open(os.path.join(ROOT, "branding.json"), encoding="utf-8") as f:
        return json.load(f)


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "show"
    b = load()
    rep = {k: v.format(**b) for k, v in b["replace"].items()}
    write = "--write" in argv
    for rel in b["files"]:
        if rel in NEVER:
            continue
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p):
            continue
        with io.open(p, encoding="utf-8", newline="") as f:
            t = f.read()
        n = sum(t.count(k) for k in rep)
        print("%s: %d occurrence(s)" % (rel, n))
        if cmd == "apply" and write and n:
            for k, v in rep.items():
                t = t.replace(k, v)
            with io.open(p, "w", encoding="utf-8", newline="") as f:
                f.write(t)
    if cmd == "apply" and not write:
        print("dry run; add --write to modify files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
