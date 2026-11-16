#!/usr/bin/env python3
"""Sprawdza, czy kazdy addons/<nazwa>/ ma plik licencji i wpis w docs/THIRD_PARTY_INVENTORY.md.
Uzycie: python tools/third_party_check.py [--root KATALOG]. Kod 0 = OK, 1 = naruszenia."""
import os, sys, re

LIC = re.compile(r"^(license|licence|copying|unlicense)", re.I)

def check(root):
    errs = []
    inv = os.path.join(root, "docs", "THIRD_PARTY_INVENTORY.md")
    text = open(inv, encoding="utf-8").read().lower() if os.path.isfile(inv) else None
    addons = os.path.join(root, "addons")
    if not os.path.isdir(addons):
        return errs
    if text is None:
        errs.append("brak docs/THIRD_PARTY_INVENTORY.md")
    for name in sorted(os.listdir(addons)):
        d = os.path.join(addons, name)
        if not os.path.isdir(d) or name.startswith("."):
            continue
        if not any(LIC.match(f) for f in os.listdir(d)):
            errs.append("addons/%s: brak pliku licencji (LICENSE*/COPYING*)" % name)
        if text is not None and ("| " + name.lower()) not in text and name.lower() not in text:
            errs.append("addons/%s: brak wpisu w docs/THIRD_PARTY_INVENTORY.md" % name)
    return errs

def main(argv):
    root = os.getcwd()
    if "--root" in argv:
        root = argv[argv.index("--root") + 1]
    errs = check(root)
    for e in errs:
        print("BLAD:", e)
    print("third_party_check: %s" % ("OK" if not errs else "%d naruszen" % len(errs)))
    return 1 if errs else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
