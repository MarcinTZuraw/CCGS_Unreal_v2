#!/usr/bin/env python3
"""Skill index: resolve a task description to the skills whose catalog keywords match.

Agents consult this index first and read only the matching SKILL.md files.
Usage: python tools/skill_index.py "add a smart object bench for NPCs" [--pin 5.7] [--role programming] [--top 5]
Fields per skill in CCGS Skill Testing Framework/catalog.yaml: plugin, role, engine, content_kind, keywords.
No third-party dependencies (the catalog is parsed with a small line reader).
"""
import argparse, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, "CCGS Skill Testing Framework", "catalog.yaml")
FIELDS = ("plugin", "role", "engine", "content_kind", "keywords", "aliases")


def _list(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        return [x.strip().strip('"') for x in v[1:-1].split(",") if x.strip()]
    return v.strip('"')


def load(path=CAT):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    part = text.split("\nagents:", 1)[0]
    out, cur = {}, None
    for line in part.splitlines():
        m = re.match(r"^  - name: (\S+)\s*$", line)
        if m:
            cur = out.setdefault(m.group(1), {})
            continue
        m = re.match(r"^    (\w+): (.*)$", line)
        if cur is not None and m and m.group(1) in FIELDS:
            cur[m.group(1)] = _list(m.group(2))
    return out


FOLD = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")


def _norm(s):
    """Lower case, Polish diacritics folded to ASCII (catalog keywords are stored folded), other symbols to spaces."""
    return " " + re.sub(r"[^a-z0-9+.]+", " ", s.translate(FOLD).lower()).strip() + " "


def _df(idx):
    df = {}
    for e in idx.values():
        for k in set(_norm(k) for k in e.get("keywords", [])):
            df[k] = df.get(k, 0) + 1
    return df


def score(task, entry, df=None, n=1):
    """Sum of matched keyword weights: rarer keywords (inverse document frequency) and phrases weigh more."""
    t = _norm(task)
    s = 0.0
    for k in entry.get("keywords", []):
        k2 = _norm(k)
        if k2.strip() and k2 in t:
            w = math.log(1.0 + n / float((df or {}).get(k2, 1)))
            s += w * (2.0 if " " in k2.strip() else 1.0)
    return s


def canonical(name, index=None):
    """Old skill name (merged into another skill) -> the skill that now holds it; unknown names come back unchanged."""
    idx = index or load()
    if name in idx:
        return name
    for n, e in idx.items():
        if name in (e.get("aliases") or []):
            return n
    return name


def resolve(task, pin=None, role=None, top=5, index=None):
    idx = index or load()
    df, n = _df(idx), len(idx)
    ranked = []
    for name, e in idx.items():
        if pin and pin not in e.get("engine", []):
            continue
        if role and role not in e.get("role", []):
            continue
        sc = score(task, e, df, n)
        if sc > 0:
            ranked.append((-sc, name))
    ranked.sort()
    return [n for _, n in ranked[:top]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("task")
    ap.add_argument("--pin", choices=["5.7", "5.8"])
    ap.add_argument("--role")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--canonical", action="store_true", help="treat TASK as a skill name and print the skill that holds it now (merged names)")
    a = ap.parse_args(argv)
    if a.canonical:
        print(".claude/skills/%s/SKILL.md" % canonical(a.task))
        return 0
    hits = resolve(a.task, a.pin, a.role, a.top)
    for h in hits:
        print(".claude/skills/%s/SKILL.md" % h)
    return 0 if hits else 1


if __name__ == "__main__":
    sys.exit(main())
