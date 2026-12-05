#!/usr/bin/env python3
"""Skill index: resolve a task description to the skills whose catalog keywords match.

Agents consult this index first and read only the matching SKILL.md files.
Usage: python tools/skill_index.py "add a smart object bench for NPCs" [--pin 5.7] [--role programming] [--top 2] [--allowlist] [--uproject Game.uproject]
Fields per skill in CCGS Skill Testing Framework/catalog.yaml: plugin, role, engine, content_kind, keywords.
Agents MUST pass --allowlist so a skill whose catalog plugin is not none is returned only
when that plugin is on engine_plugins for the pin, or is a required dependency
(tools/engine_plugin_deps.json). Off-allowlist catalog rows are not CCGS core.
--uproject drops plugins that file sets to Enabled: false. It does not drop a plugin the file never mentions.
No third-party dependencies (the catalog and project.yaml are parsed with a small line reader).
"""
import argparse, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, "CCGS Skill Testing Framework", "catalog.yaml")
DEPS = os.path.join(ROOT, "tools", "engine_plugin_deps.json")
PIN_KEYS = {"5.7": "ue_5_7_4", "5.8": "ue_5_8_4"}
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


FOLD = {}


def _norm(s):
    """Lower case, other symbols to spaces. Catalog keywords are English."""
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


def engine_plugin_allowlist(config, pin):
    """Names under project.yaml engine_plugins for the pin. Missing block or pin returns []."""
    key = PIN_KEYS.get(pin)
    if not key:
        return []
    try:
        with open(config, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        return []
    in_block = False
    in_pin = False
    out = []
    for line in lines:
        if not in_block:
            if line.startswith("engine_plugins:"):
                in_block = True
            continue
        if line and not line[0].isspace():
            break
        m = re.match(r"^  (ue_5_[78]_4):\s*$", line)
        if m:
            in_pin = m.group(1) == key
            continue
        if in_pin:
            m = re.match(r"^    - ([A-Za-z0-9_]+)\s*$", line)
            if m:
                out.append(m.group(1))
    return out


def engine_version(config):
    """engine.version from project.yaml, or None. Only the literal values 5.7 and 5.8."""
    try:
        with open(config, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        return None
    in_engine = False
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            in_engine = line.startswith("engine:")
            continue
        if in_engine:
            m = re.match(r'^  version:\s*"(5\.[78])"', line)
            if m:
                return m.group(1)
    return None


def load_deps(path=DEPS):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in data.items() if k in PIN_KEYS}


def expand_allowlist(names, pin, deps=None):
    """Allowlist plus required .uplugin dependencies recorded for that pin."""
    graph = (deps if deps is not None else load_deps()).get(pin, {})
    seen = set(names)
    stack = list(names)
    while stack:
        cur = stack.pop()
        for dep in graph.get(cur, []):
            if dep not in seen:
                seen.add(dep)
                stack.append(dep)
    return seen


def disabled_plugins(uproject):
    """Plugin names a .uproject sets to Enabled: false. A plugin the file does not mention is not disabled."""
    with open(uproject, encoding="utf-8-sig") as f:
        data = json.load(f)
    off = set()
    for entry in data.get("Plugins") or []:
        if isinstance(entry, dict) and entry.get("Enabled") is False and entry.get("Name"):
            off.add(entry["Name"])
    return off


def resolve(task, pin=None, role=None, top=2, index=None, plugins=None):
    idx = index or load()
    df, n = _df(idx), len(idx)
    ranked = []
    for name, e in idx.items():
        if pin and pin not in e.get("engine", []):
            continue
        if role and role not in e.get("role", []):
            continue
        if plugins is not None:
            plug = e.get("plugin") or "none"
            if plug != "none" and plug not in plugins:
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
    ap.add_argument("--top", type=int, default=2)
    ap.add_argument("--allowlist", action="store_true",
                    help="keep plugin skills only when the plugin is on engine_plugins for the pin or a required dependency of one")
    ap.add_argument("--uproject", help="with --allowlist, also drop plugins this file sets to Enabled: false")
    ap.add_argument("--config", default=os.path.join(ROOT, "project.yaml"))
    ap.add_argument("--gate", help="optional api_truth JSON from tools/ue_api_truth.py merge; print STATUS after each path")
    ap.add_argument("--canonical", action="store_true", help="treat TASK as a skill name and print the skill that holds it now (merged names)")
    a = ap.parse_args(argv)
    if re.search(r"[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]", a.task or ""):
        print("INDEX_QUERY_NOT_ENGLISH", file=sys.stderr)
    if a.canonical:
        print(".claude/skills/%s/SKILL.md" % canonical(a.task))
        return 0
    if a.uproject and not a.allowlist:
        print("--uproject requires --allowlist", file=sys.stderr)
        return 2
    plugins = None
    if a.allowlist:
        pin = a.pin or engine_version(a.config)
        if pin not in PIN_KEYS:
            print("engine.version must be 5.7 or 5.8, or pass --pin", file=sys.stderr)
            return 2
        plugins = expand_allowlist(engine_plugin_allowlist(a.config, pin), pin)
        if a.uproject:
            if not (a.uproject.lower().endswith(".uproject") and os.path.isfile(a.uproject)):
                print("--uproject must name an existing .uproject", file=sys.stderr)
                return 2
            plugins -= disabled_plugins(a.uproject)
    hits = resolve(a.task, a.pin, a.role, a.top, plugins=plugins)
    truth = None
    if a.gate:
        if not os.path.isfile(a.gate):
            print("--gate file not found", file=sys.stderr)
            return 2
        try:
            truth = json.loads(open(a.gate, encoding="utf-8").read())
        except (OSError, ValueError):
            print("--gate is not JSON", file=sys.stderr)
            return 2
    for h in hits:
        line = ".claude/skills/%s/SKILL.md" % h
        if a.gate:
            import ue_api_truth as T
            pin = a.pin or engine_version(a.config)
            st = T.gate_status(h, pin=pin, truth=truth, plugins=plugins)
            line = "%s\t%s" % (line, st)
        print(line)
    return 0 if hits else 1


if __name__ == "__main__":
    sys.exit(main())
