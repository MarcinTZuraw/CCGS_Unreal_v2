#!/usr/bin/env python3
"""Sprawdza, czy kazdy Plugins/<nazwa>/ i Source/ThirdParty/<nazwa>/ ma plik licencji i wpis w docs/THIRD_PARTY_INVENTORY.md.
Uzycie: python tools/third_party_check.py [--root KATALOG]. Kod 0 = OK, 1 = naruszenia, 2 = blad uzycia.
Tylko stdlib; UTF-8."""
import os
import re
import sys

LIC = re.compile(r"^(license|licence|copying|unlicense|eula)", re.I)
SCAN_DIRS = (("Plugins",), ("Source", "ThirdParty"))


def _inventory(root):
    inv = os.path.join(root, "docs", "THIRD_PARTY_INVENTORY.md")
    if not os.path.isfile(inv):
        return None
    with open(inv, encoding="utf-8", errors="replace") as f:
        return f.read().lower()


def check(root):
    errs = []
    text = _inventory(root)
    found_any = False
    for parts in SCAN_DIRS:
        base = os.path.join(root, *parts)
        if not os.path.isdir(base):
            continue
        for name in sorted(os.listdir(base)):
            d = os.path.join(base, name)
            if not os.path.isdir(d) or name.startswith("."):
                continue
            found_any = True
            rel = "/".join(parts + (name,))
            if not any(LIC.match(f) for f in os.listdir(d)):
                errs.append("%s: brak pliku licencji (LICENSE*/COPYING*/EULA*)" % rel)
            if text is not None and not re.search(r"(?<![a-z0-9_-])%s(?![a-z0-9_-])" % re.escape(name.lower()), text):
                errs.append("%s: brak wpisu w docs/THIRD_PARTY_INVENTORY.md" % rel)
    if found_any and text is None:
        errs.append("brak docs/THIRD_PARTY_INVENTORY.md")
    return errs


def main(argv):
    root = os.getcwd()
    if "--root" in argv:
        i = argv.index("--root")
        if i + 1 >= len(argv):
            print("BLAD: --root wymaga katalogu", file=sys.stderr)
            return 2
        root = argv[i + 1]
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    if "--assets" in argv:
        if "--root" not in argv or not isinstance(root, str) or not root.strip():
            print("BLAD: --assets wymaga jawnego niepustego --root", file=sys.stderr)
            return 2
        from asset_provenance import main as asset_main
        return asset_main(["--root", root])
    errs = check(root)
    for e in errs:
        print("BLAD:", e)
    print("third_party_check: %s" % ("OK" if not errs else "%d naruszen" % len(errs)))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
