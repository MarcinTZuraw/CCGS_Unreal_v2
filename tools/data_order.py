#!/usr/bin/env python3
"""data_order.py - runtime enforcement of data ownership, stage order and the author's scenario version (stdlib only).

Design data (owned by the design side, not by this module): .claude/docs/scenario/scenario-pipeline.yaml
(schema ccgs.scenario-pipeline/1, JSON-compatible YAML: '#' lines dropped, then JSON). It holds the author's scenario
spec (file, approval record, scenario_version format SV-YYYYMMDD-NN, stamps), artifacts (path globs minus exclude,
exactly one owner, readers, producing stage), stages (order, one owner, input and output artifact ids, handoff) and the
agent -> data map. This module reads it and refuses what it forbids:

  locks.py acquire / guard / guard-bash  a write to a game-data path whose artifact owner is another agent, a write by
                                         any agent to the scenario or its approval, a write to an artifact whose
                                         producing stage is still closed
  step.py begin                          a step of a stage whose gate is closed (out of order)
  team.py validate                       real paths matched by two artifacts, unowned game-data paths, unknown owners,
                                         stages without one owner, inputs produced by a later stage
  team.py owner | stage | scenario       the CLI; team.py handoff new --stage writes the four pipeline fields

A stage opens when: the caller owns the stage or one of its output artifacts; design/scenario/scenario.md matches the
author's approval record (sha256); PROJECT_TRUTH.md matches its approval (requires_truth, default on); and every input
artifact produced by an earlier stage has a 'done' team.py handoff card for that stage whose Scenario version is the
approved one - or an older one when no approved change since then touches the card's Scenario ids (changed_ids).

Pipeline file: CCGS_PIPELINE_FILE, else PIPELINE_CANDIDATES, else a scan of production/team/ and .claude/docs/ (two
levels) for a file with schema ccgs.scenario-pipeline/* or stages + artifacts. Without one, ownership falls back to the
'owns' lists of production/team/hierarchy.json, marked legacy: overlaps are warnings, writes advisory, no stage gates.
Modes: CCGS_OWNERSHIP_MODE = enforce | warn | off (default: enforce with a pipeline file, warn on legacy);
(no stage switch: the scenario-first and stage gates cannot be turned off by the caller).
"""
import contextlib
import datetime as dt
import fnmatch
import glob
import hashlib
import json
import os
import re

import governance as G

ENC = "utf-8"
PIPELINE_CANDIDATES = (
    ".claude/docs/scenario/scenario-pipeline.yaml",
    ".claude/docs/scenario/scenario-pipeline.json",
    "production/team/scenario-pipeline.yaml",
    "production/team/pipeline.json",
)
SCAN_DIRS = (".claude/docs", "production/team")
DEFAULT_SCENARIO = "design/scenario/scenario.md"
DEFAULT_APPROVAL = "production/truth/scenario-approval.json"
HISTORY = "production/truth/scenario-history.jsonl"
DEFAULT_AUTHORS = ("user",)
VERSION_RE = re.compile(r"^SV-\d{8}-\d{2}$")
DRAFT = "SV-DRAFT"
HANDOFF_DIR = "production/handoffs"
HANDOFF_DONE = ("done",)
WHOLE = "whole"
AGENT_SEG = "{agent}"
# Team records written through the kit tools (team.py, locks.py, step.py) - never ownership-checked here.
EXEMPT_PREFIXES = (
    "production/locks/", "production/team/", "production/journal/",
    "production/handoffs/", "production/reviews/", "production/gaps/", "production/questions/",
    "production/memory/", "production/session-state/", "production/session-logs/", "production/impacts/",
    "production/checkpoints/", ".claude/agent-memory/", ".git/",
)
# Game-data roots: a write there needs exactly one owner. Other paths are enforced only when an artifact maps them.
PRODUCTION_ROOTS = tuple(G.PRODUCT_PREFIXES)
TEXT_EXT = (".md", ".txt", ".json", ".yaml", ".yml", ".ini", ".csv", ".py", ".cs", ".h", ".hpp", ".cpp", ".uproject",
            ".uplugin", ".xml", ".html", ".toml", ".cfg")
YAML_EXT = (".yaml", ".yml")
MD_STAMP_RE = re.compile(r"<!--\s*scenario_version:\s*([A-Za-z0-9-]+)\s*-->")
MD_IDS_RE = re.compile(r"<!--\s*scenario_ids:\s*([^>]*?)\s*-->")
LINE_KEY_RE = re.compile(r"^\s*[#;/]*\s*\"?scenario_(version|ids)\"?\s*:\s*(.+?)\s*,?\s*$", re.M)
SKIP_DIRS = (".git", "Intermediate", "Saved", "DerivedDataCache", "Binaries", "node_modules", "__pycache__")
MAX_WALK = 20000


# ---------------------------------------------------------------- helpers
def utcnow():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def _read(fp):
    with open(fp, encoding=ENC) as f:
        return f.read().lstrip("\ufeff")


def _write(fp, text):
    os.makedirs(os.path.dirname(fp) or ".", exist_ok=True)
    tmp = fp + ".tmp"
    with open(tmp, "w", encoding=ENC, newline="\n") as f:
        f.write(text)
    os.replace(tmp, fp)


def _get(d, *keys, default=None):
    if not isinstance(d, dict):
        return default
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return default


def _list(x):
    if x is None:
        return []
    if isinstance(x, str):
        return [x.strip()] if x.strip() else []
    if isinstance(x, (list, tuple)):
        out = []
        for v in x:
            if isinstance(v, dict):
                v = _get(v, "path", "pattern", "glob", "id", "stage", "file")
            if isinstance(v, str) and v.strip():
                out.append(v.strip())
        return out
    if isinstance(x, dict):
        return [k for k in x if isinstance(k, str)]
    return []


def rel_of(rel):
    return G.norm_rel(rel)


def norm_pattern(p):
    p = str(p).strip().replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    p = p.lstrip("/")
    is_dir = p.endswith("/")
    segs = [s for s in p.split("/") if s not in ("", ".")]
    if is_dir and segs:
        segs.append("**")  # 'dir/' = everything below (hierarchy.json owns style)
    return "/".join(segs)


def _segs(p):
    return [s for s in p.split("/") if s]


def _wild(s):
    return s == "**" or s == AGENT_SEG or any(c in s for c in "*?[")


AGENT_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
HOUSEKEEPING = (".gitkeep", ".gitignore", "CLAUDE.md", "README.md")  # kit files inside game folders, not game data
_RX_CACHE = {}


def glob_regex(pattern, agents=None):
    """The pipeline's glob semantics, built exactly like glob_regex in tools/test_scenario_pipeline.py (the design side's
    reference): '**/' = zero or more whole segments, '**' = anything, '{agent}' = one agent id, '*' = inside one segment.
    Two differences, both for run time: the regex ignores case (one file on Windows) and '{agent}' is a capture group.
    agents=None accepts any agent-shaped id."""
    key = (pattern, tuple(sorted(agents)) if agents else None)
    rx = _RX_CACHE.get(key)
    if rx is not None:
        return rx
    alt = "(" + "|".join(re.escape(x) for x in sorted(agents)) + ")" if agents else "([a-z0-9][a-z0-9-]{0,63})"
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out += "(?:[^/]+/)*"
            i += 3
        elif pattern.startswith("**", i):
            out += ".*"
            i += 2
        elif pattern.startswith(AGENT_SEG, i):
            out += alt
            i += len(AGENT_SEG)
        elif pattern[i] == "*":
            out += "[^/]*"
            i += 1
        else:
            out += re.escape(pattern[i])
            i += 1
    rx = _RX_CACHE[key] = re.compile("^" + out + "$", re.I)
    return rx


def glob_match(pattern, rel, cap=None, agents=None):
    """True when the repo-relative rel is covered by pattern; '{agent}' segments are appended to cap."""
    p = norm_pattern(pattern)
    if not p:
        return False
    m = glob_regex(p, agents).match(rel_of(rel))
    if m and cap is not None:
        cap.extend(g for g in m.groups() if g)
    return bool(m)


def specificity(pattern):
    ss = _segs(norm_pattern(pattern))
    return (len([s for s in ss if s != "**"]), len([s for s in ss if not _wild(s)]), 0 if ss and ss[-1] == "**" else 1)


# ---------------------------------------------------------------- loading
def load_doc(fp):
    text = _read(fp)
    try:
        return json.loads(text)
    except ValueError:
        pass
    stripped = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("#"))
    try:
        return json.loads(stripped)
    except ValueError as e:
        raise ValueError("%s is not JSON-compatible YAML ('#' lines dropped, then JSON): %s" % (fp.replace("\\", "/"), e))


def _looks_like_pipeline(doc):
    if not isinstance(doc, dict):
        return False
    if str(doc.get("schema", "")).startswith("ccgs.scenario-pipeline"):
        return True
    return isinstance(doc.get("stages"), list) and isinstance(doc.get("artifacts"), list)


def find_pipeline(root):
    env = os.environ.get("CCGS_PIPELINE_FILE")
    if env:
        fp = env if os.path.isabs(env) else os.path.join(root, env)
        return fp if os.path.isfile(fp) else None
    for c in PIPELINE_CANDIDATES:
        fp = os.path.join(root, c)
        if os.path.isfile(fp):
            return fp
    for d in SCAN_DIRS:
        base = os.path.join(root, d)
        if not os.path.isdir(base):
            continue
        for pat in ("*.yaml", "*.json", "*/*.yaml", "*/*.json"):
            for fp in sorted(glob.glob(os.path.join(base, pat))):
                try:
                    if os.path.getsize(fp) <= 8 << 20 and _looks_like_pipeline(load_doc(fp)):
                        return fp
                except (OSError, ValueError):
                    continue
    return None


def _artifact(raw, i):
    pats = [norm_pattern(p) for p in _list(_get(raw, "paths", "path", "patterns", "glob")) if norm_pattern(p)]
    owners = _list(_get(raw, "owner", "owners"))
    readers = _get(raw, "readers", "reads", default=[])
    return {"id": str(_get(raw, "id", default="artifact-%d" % (i + 1))), "patterns": pats,
            "exclude": [norm_pattern(p) for p in _list(_get(raw, "exclude", "excludes")) if norm_pattern(p)],
            "owners": owners, "owner": owners[0] if len(owners) == 1 else None,
            "readers": ["*"] if readers == "all" else _list(readers), "produced_by": _get(raw, "produced_by", "stage"),
            "kind": _get(raw, "kind", default=""), "samples": _list(_get(raw, "samples")),
            "proposers": _list(_get(raw, "proposers", default=[]))}


def _stage(raw, i):
    owners = _list(_get(raw, "owner", "owners"))
    order = _get(raw, "order", default=i + 1)
    try:
        order = float(order)
    except (TypeError, ValueError):
        order = float(i + 1)
    ho = _get(raw, "handoff", default={})
    return {"id": str(_get(raw, "id", "stage", default="stage-%02d" % (i + 1))), "order": order, "owners": owners,
            "owner": owners[0] if len(owners) == 1 else None, "inputs": _list(_get(raw, "inputs")),
            "outputs": _list(_get(raw, "outputs")), "required": _get(raw, "required", default=True) is not False,
            "handoff_to": _list(_get(ho, "to")) if isinstance(ho, dict) else [], "scope": _get(raw, "scenario_scope"),
            "phase": _get(raw, "phase"), "milestone": _get(raw, "milestone"),
            "starts_only_after": _list(_get(raw, "starts_only_after", default=[])), "work_unit": _get(raw, "work_unit")}


def _from_simple(doc, pipe):
    """Older/simple shape: stages whose inputs/outputs are paths + an 'ownership' list. Converted to artifacts."""
    arts = []
    for i, e in enumerate(doc.get("ownership") or []):
        if isinstance(e, dict):
            arts.append(_artifact({"id": "own-%d" % (i + 1), "paths": _get(e, "path", "paths", "pattern"),
                                   "owner": _get(e, "owner", "owners"), "readers": _get(e, "readers", default=[])}, i))
    stages = []
    for i, s in enumerate(doc.get("stages") or []):
        st = _stage(s, i)
        outs = []
        for j, p in enumerate(st["outputs"]):
            if any(a["id"] == p for a in arts):
                outs.append(p)
                continue
            aid = "%s:%d" % (st["id"], j + 1)
            arts.append(_artifact({"id": aid, "paths": [p], "owner": st["owners"], "produced_by": st["id"]}, len(arts)))
            outs.append(aid)
        st["outputs"] = outs
        stages.append(st)
    return arts, stages


def load_pipeline(root):
    """Normalised design data; never raises (problems land in 'errors', which validate shows and the guards refuse on)."""
    pipe = {"source": None, "authoritative": False, "errors": [], "stages": [], "artifacts": [], "raw": {},
            "scenario": {"path": DEFAULT_SCENARIO, "authors": list(DEFAULT_AUTHORS), "approval": DEFAULT_APPROVAL},
            "requires_truth": True, "enforced_roots": list(PRODUCTION_ROOTS), "agents": sorted(known_agents(root))}
    try:
        fp = find_pipeline(root)
    except OSError as e:
        fp = None
        pipe["errors"].append("pipeline lookup failed: %s" % e)
    if not fp:
        pipe["source"] = "production/team/hierarchy.json (legacy owns)"
        pipe["artifacts"] = _legacy(root)
        _add_scenario_artifacts(pipe)
        return pipe
    pipe["source"] = os.path.relpath(fp, root).replace("\\", "/")
    pipe["authoritative"] = True
    try:
        doc = load_doc(fp)
        if not isinstance(doc, dict):
            raise ValueError("%s: top level must be an object" % pipe["source"])
    except (OSError, ValueError) as e:
        pipe["errors"].append(str(e))
        return pipe
    pipe["raw"] = doc
    sc = _get(doc, "scenario_spec", "scenario", default={})
    if isinstance(sc, dict):
        if _get(sc, "file", "path"):
            pipe["scenario"]["path"] = norm_pattern(_get(sc, "file", "path"))
        a = _list(_get(sc, "owner", "author", "authors"))
        if a:
            pipe["scenario"]["authors"] = a
        if _get(sc, "approval_record", "approval"):
            pipe["scenario"]["approval"] = norm_pattern(_get(sc, "approval_record", "approval"))
    if isinstance(doc.get("requires_truth"), bool):
        pipe["requires_truth"] = doc["requires_truth"]
    if isinstance(doc.get("artifacts"), list):
        pipe["artifacts"] = [_artifact(a, i) for i, a in enumerate(doc["artifacts"]) if isinstance(a, dict)]
        pipe["stages"] = [_stage(s, i) for i, s in enumerate(doc.get("stages") or []) if isinstance(s, (dict, str))]
    else:
        pipe["artifacts"], pipe["stages"] = _from_simple(doc, pipe)
    pipe["stages"].sort(key=lambda s: s["order"])
    _add_scenario_artifacts(pipe)
    return pipe


def _legacy(root):
    fp = os.path.join(root, "production", "team", "hierarchy.json")
    try:
        agents = json.loads(_read(fp)).get("agents") or {}
    except (OSError, ValueError, AttributeError):
        agents = {}
    out = []
    for n, v in sorted(agents.items()):
        for j, p in enumerate((v or {}).get("owns") or []):
            out.append(_artifact({"id": "legacy:%s:%d" % (n, j + 1), "paths": [p], "owner": n}, len(out)))
    return out


def _add_scenario_artifacts(pipe):
    """The scenario and its approval record always belong to the author, whatever the data says."""
    for pth in (pipe["scenario"]["path"], pipe["scenario"]["approval"]):
        if not any(pth.lower() in [p.lower() for p in a["patterns"]] for a in pipe["artifacts"]):
            pipe["artifacts"].append(_artifact({"id": "author:" + pth, "paths": [pth], "owner": pipe["scenario"]["authors"],
                                                "kind": "author", "readers": "all"}, 0))


def ownership_mode(pipe):
    m = (os.environ.get("CCGS_OWNERSHIP_MODE") or "").lower()
    if m in ("enforce", "warn", "off"):
        return m
    return "enforce" if pipe["authoritative"] else "warn"


def stage_mode(pipe):
    """'enforce' whenever the design file has stages. There is deliberately no environment switch: an agent could set it
    (the author's rule: work runs in the system, in the scenario's order)."""
    if not pipe["authoritative"] or not pipe["stages"]:
        return "off"
    return "enforce"


def authors(pipe):
    return list(pipe["scenario"]["authors"])


# ---------------------------------------------------------------- ownership queries
def artifact_covers(a, rel, agents=None):
    """(covered, owner) - owner resolves '{agent}' from the path."""
    for p in a["patterns"]:
        cap = []
        if glob_match(p, rel, cap, agents):
            for ex in a["exclude"]:
                if glob_match(ex, rel, [], agents):
                    return False, None
            owner = a["owner"]
            if owner == AGENT_SEG:
                owner = cap[0] if cap else None
            return True, (owner, p)
    return False, None


def matching_artifacts(pipe, rel):
    out = []
    for a in pipe["artifacts"]:
        ok, info = artifact_covers(a, rel, pipe.get("agents"))
        if ok:
            out.append((a, info[0], info[1]))
    return out


def owner_of(pipe, rel):
    """(owner or None, artifact or None, conflicting artifacts). Each real path must match at most one artifact; when
    several match, the most specific pattern wins and a tie between different owners is a conflict."""
    ms = matching_artifacts(pipe, rel)
    if not ms:
        return None, None, []
    best = max(specificity(p) for _a, _o, p in ms)
    top = [(a, o) for a, o, p in ms if specificity(p) == best]
    owners = sorted({o or "?" for a, o in top if True} | {x for a, _o in top for x in (a["owners"] if a["owner"] is None else [])})
    if len(owners) != 1 or owners == ["?"]:
        return None, top[0][0], [a for a, _o in top]
    return owners[0], top[0][0], []


def artifact_by_id(pipe, aid):
    return next((a for a in pipe["artifacts"] if a["id"] == aid), None)


def stage_by_id(pipe, sid):
    return next((s for s in pipe["stages"] if s["id"] == sid), None)


def producer_of(pipe, aid):
    a = artifact_by_id(pipe, aid)
    sid = a and a.get("produced_by")
    if sid and stage_by_id(pipe, sid):
        return stage_by_id(pipe, sid)
    return next((s for s in pipe["stages"] if aid in s["outputs"]), None)


def stage_of(pipe, rel):
    _o, a, conflict = owner_of(pipe, rel)
    if not a or conflict:
        return None
    return producer_of(pipe, a["id"])


def readers_of(pipe, rel):
    _o, a, _c = owner_of(pipe, rel)
    if not a:
        return []
    out = set(a["readers"])
    for s in pipe["stages"]:
        if a["id"] in s["inputs"]:
            out |= set(s["owners"])
    return sorted(out)


def owned_patterns(pipe, agent):
    out = []
    for a in pipe["artifacts"]:
        if agent in a["owners"]:
            out += a["patterns"]
        elif a["owner"] == AGENT_SEG:
            out += [p.replace(AGENT_SEG, agent) for p in a["patterns"]]
    return out


def is_exempt(rel):
    low = rel_of(rel).lower()
    return any(low.startswith(x.lower()) for x in EXEMPT_PREFIXES)


def is_enforced(pipe, rel):
    r = rel_of(rel)
    if not r or is_exempt(r):
        return False
    low = r.lower()
    if any(low == p.lower().rstrip("/") or low.startswith(p.lower()) for p in pipe["enforced_roots"]):
        return True
    sc_dir = os.path.dirname(pipe["scenario"]["path"]).lower()
    if r.lower() == pipe["scenario"]["approval"].lower() or (sc_dir and (low + "/").startswith(sc_dir + "/")):
        return True
    return pipe["authoritative"] and bool(matching_artifacts(pipe, r))


# ---------------------------------------------------------------- scenario: approval, history, stamps
def known_agents(root):
    names = set()
    d = os.path.join(root, ".claude", "agents")
    if os.path.isdir(d):
        names |= {f[:-3] for f in os.listdir(d) if f.endswith(".md")}
    names |= set(G.load_agents(root))
    return names


def read_json(fp):
    if not os.path.isfile(fp):
        return None
    try:
        doc = json.loads(_read(fp))
    except (OSError, ValueError):
        return {"_unreadable": True}
    return doc if isinstance(doc, dict) else {"_unreadable": True}


def history(root):
    fp = os.path.join(root, HISTORY)
    out = []
    if os.path.isfile(fp):
        for line in _read(fp).splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if isinstance(d, dict) and d.get("scenario_version"):
                out.append(d)
    return out


def scenario_status(root, pipe=None):
    pipe = pipe or load_pipeline(root)
    fp = os.path.join(root, pipe["scenario"]["path"])
    st = {"path": pipe["scenario"]["path"], "exists": os.path.isfile(fp), "current_sha": None, "approved": False,
          "approved_sha": None, "version": None, "approved_by": None, "approved_at": None, "changed_ids": [],
          "previous": None, "problem": None, "complete": False, "completeness": [], "stamp": None}
    if st["exists"]:
        st["current_sha"] = scenario_sha(fp)
        st["completeness"] = scenario_completeness(root, pipe)["problems"]
        st["complete"] = not st["completeness"]
        st["stamp"] = read_stamp(fp)["version"]
    ap = read_json(os.path.join(root, pipe["scenario"]["approval"]))
    if ap and not ap.get("_unreadable"):
        st.update(approved_sha=ap.get("sha256"), version=ap.get("scenario_version"), approved_by=ap.get("approved_by"),
                  approved_at=ap.get("approved_at"), changed_ids=_list(ap.get("changed_ids")), previous=ap.get("previous"))
    if not st["exists"]:
        st["problem"] = "scenario_missing"
    elif ap is None:
        st["problem"] = "scenario_not_approved"
    elif ap.get("_unreadable") or not VERSION_RE.match(str(st["version"] or "")):
        st["problem"] = "scenario_approval_invalid"
    elif st["approved_sha"] != st["current_sha"]:
        st["problem"] = "scenario_changed"
    elif st["approved_by"] not in authors(pipe) or st["approved_by"] in known_agents(root):
        st["problem"] = "scenario_approval_invalid"
    elif not st["complete"]:
        st["problem"] = "scenario_incomplete"
    elif st["stamp"] != st["version"]:
        st["problem"] = "scenario_stamp_mismatch"
    else:
        st["approved"] = True
    return st


def can_approve_scenario(root, pipe, who):
    """Only the human author approves the scenario; an agent never does, even when the data names it."""
    return bool(who) and who not in known_agents(root) and who in authors(pipe)


def next_version(root, prev_version, today=None):
    day = (today or utcnow()).strftime("%Y%m%d")
    used = [h["scenario_version"] for h in history(root)] + ([prev_version] if prev_version else [])
    n = max([int(v[-2:]) for v in used if isinstance(v, str) and VERSION_RE.match(v) and v[3:11] == day] or [0]) + 1
    if n > 99:
        raise ValueError("more than 99 scenario approvals on %s" % day)
    return "SV-%s-%02d" % (day, n)


def approve_scenario(root, who, changed_ids=None, proposals=None):
    """Record the author's approval (scenario_version, sha256, approved_by, approved_at, changed_ids, proposals, previous)
    and append it to the history. A changed scenario after an earlier approval needs explicit changed_ids."""
    pipe = load_pipeline(root)
    if not can_approve_scenario(root, pipe, who):
        return 1, ("only the game author approves the scenario (%s); agents propose (production/team/<agent>/proposals/scenario/"
                   "SP-<NNNN>-<slug>.md) and ask (python tools/ask.py)" % ", ".join(authors(pipe))), None
    fp = os.path.join(root, pipe["scenario"]["path"])
    if not os.path.isfile(fp):
        return 1, "scenario %s is missing (template: .claude/docs/templates/author-scenario.md)" % pipe["scenario"]["path"], None
    prev = read_json(os.path.join(root, pipe["scenario"]["approval"])) or {}
    if prev.get("_unreadable"):
        prev = {}
    sha = scenario_sha(fp)
    if prev.get("sha256") == sha and VERSION_RE.match(str(prev.get("scenario_version") or "")):
        return 0, "scenario %s unchanged since %s; nothing to approve" % (pipe["scenario"]["path"], prev["scenario_version"]), prev
    if prev.get("scenario_version") and changed_ids is None:
        return 2, "the scenario changed since %s: name the changed ids (--changed-ids A01.C02,A02.C01.S01 or --changed-ids whole)" % (
            prev["scenario_version"]), None
    comp = scenario_completeness(root, pipe, ignore_version=True)
    if comp["problems"]:
        return 1, "the scenario is not complete - work starts only from the whole scenario:\n  " + "\n  ".join(
            "%s: %s" % (x["code"], x["detail"]) for x in comp["problems"]), None
    ver = next_version(root, prev.get("scenario_version"))
    with open(fp, "rb") as f:
        original = f.read()
    stamp_scenario(fp, ver)
    comp = scenario_completeness(root, pipe)
    if comp["problems"]:
        with open(fp, "wb") as f:
            f.write(original)
        return 1, "after writing %s the scenario still fails: %s" % (ver, "; ".join(
            "%s: %s" % (x["code"], x["detail"]) for x in comp["problems"])), None
    sha = scenario_sha(fp)
    meta = {"document": pipe["scenario"]["path"], "scenario_version": ver, "sha256": sha, "approved_by": who,
            "approved_at": utcnow().isoformat(), "changed_ids": list(changed_ids or []), "proposals": list(proposals or []),
            "previous": prev.get("scenario_version") or None}
    _write(os.path.join(root, pipe["scenario"]["approval"]), json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    hp = os.path.join(root, HISTORY)
    os.makedirs(os.path.dirname(hp), exist_ok=True)
    with open(hp, "a", encoding=ENC, newline="\n") as f:
        f.write(json.dumps(meta, ensure_ascii=False) + "\n")
    return 0, "approved scenario %s as %s by %s (changed ids: %s)" % (
        pipe["scenario"]["path"], ver, who, ", ".join(meta["changed_ids"]) or "-"), meta


def ids_touch(a_ids, b_ids):
    """True when two id lists overlap: 'whole' touches everything, A01 touches A01.C02 and A01.C02.S03 (and back)."""
    a_ids, b_ids = [x.strip() for x in a_ids if x.strip()], [x.strip() for x in b_ids if x.strip()]
    if not a_ids or not b_ids:
        return False
    for a in a_ids:
        for b in b_ids:
            if WHOLE in (a, b) or a == b or a.startswith(b + ".") or b.startswith(a + "."):
                return True
    return False


def changes_since(root, version, st):
    """changed_ids of every approval after 'version' up to the current one, or None when the chain is unknown."""
    if version == st["version"]:
        return []
    hist = history(root)
    vers = [h["scenario_version"] for h in hist]
    if version not in vers or st["version"] not in vers:
        return None
    i, j = vers.index(version), len(vers) - 1 - vers[::-1].index(st["version"])
    if i >= j:
        return None
    out = []
    for h in hist[i + 1:j + 1]:
        out += _list(h.get("changed_ids")) or []
    return out


def freshness(root, version, ids, st):
    """ok | stale | unstamped | draft for a stamp (version, scenario ids) against the approved scenario."""
    if not version:
        return "unstamped"
    if version == DRAFT:
        return "draft"
    if version == st["version"]:
        return "ok"
    ch = changes_since(root, version, st)
    if ch is None:
        return "stale"
    if not ch:
        return "ok"
    if not ids:
        return "stale"
    return "stale" if ids_touch(ids, ch) else "ok"


def _split_ids(v):
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    return [x.strip().strip("'\"") for x in re.split(r"[,\s\[\]]+", str(v or "")) if x.strip().strip("'\"")]


def sidecar(fp):
    return fp + ".scenario.json"


def read_stamp(fp):
    """{'version', 'ids'} from the formats of scenario_spec.scenario_version.stamp: markdown first-line comment, YAML or
    JSON top-level key, or the sidecar <file>.scenario.json (binary assets and anything else)."""
    out = {"version": None, "ids": []}
    sc = sidecar(fp)
    if os.path.isfile(sc):
        d = read_json(sc) or {}
        out["version"], out["ids"] = d.get("scenario_version"), _split_ids(d.get("scenario_ids"))
        return out
    ext = os.path.splitext(fp)[1].lower()
    if ext not in TEXT_EXT or not os.path.isfile(fp):
        return out
    try:
        with open(fp, encoding=ENC, errors="replace") as f:
            text = f.read(65536)
    except OSError:
        return out
    if ext == ".json":
        try:
            d = json.loads(text)
            if isinstance(d, dict):
                out["version"], out["ids"] = d.get("scenario_version"), _split_ids(d.get("scenario_ids"))
                return out
        except ValueError:
            pass
    head = "\n".join(text.splitlines()[:40])
    m = MD_STAMP_RE.search(head)
    if m:
        out["version"] = m.group(1)
        mi = MD_IDS_RE.search(head)
        out["ids"] = _split_ids(mi.group(1)) if mi else []
        return out
    for k, v in LINE_KEY_RE.findall(head):
        if k == "version":
            out["version"] = v.strip().strip("'\"")
        else:
            out["ids"] = _split_ids(v)
    return out


def apply_stamp(fp, version, ids=None):
    """Write or refresh the stamp in the format the pipeline names for this file type."""
    if not version or not (VERSION_RE.match(version) or version == DRAFT):
        raise ValueError("not a scenario_version: %r" % version)
    ids = list(ids or [])
    ext = os.path.splitext(fp)[1].lower()
    if ext == ".json":
        doc = json.loads(_read(fp) or "{}") if os.path.isfile(fp) else {}
        if isinstance(doc, dict):
            doc["scenario_version"] = version
            if ids:
                doc["scenario_ids"] = ids
            _write(fp, json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
            return fp
    if ext in (".md", ".html", ".xml"):
        text = _read(fp) if os.path.isfile(fp) else ""
        lines = [l for l in text.split("\n") if not (MD_STAMP_RE.search(l) or MD_IDS_RE.search(l))] if text else []
        head = ["<!-- scenario_version: %s -->" % version] + (["<!-- scenario_ids: %s -->" % ", ".join(ids)] if ids else [])
        _write(fp, "\n".join(head + lines) + ("" if (lines and lines[-1] == "") or not lines else ""))
        return fp
    if ext in YAML_EXT:
        text = _read(fp) if os.path.isfile(fp) else ""
        lines = [l for l in text.split("\n") if not re.match(r"^scenario_(version|ids)\s*:", l)]
        head = ["scenario_version: %s" % version] + (["scenario_ids: [%s]" % ", ".join(ids)] if ids else [])
        _write(fp, "\n".join(head + lines))
        return fp
    sc = sidecar(fp)
    _write(sc, json.dumps({"scenario_version": version, "scenario_ids": ids}, indent=2, ensure_ascii=False) + "\n")
    return sc


def _walk_pattern(root, pattern):
    segs = _segs(norm_pattern(pattern))
    lit = []
    for s in segs:
        if _wild(s):
            break
        lit.append(s)
    base = os.path.join(root, *lit) if lit else root
    if os.path.isfile(base):
        yield "/".join(lit)
        return
    if not os.path.isdir(base):
        return
    n = 0
    for dp, dns, fns in os.walk(base):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith(".scenario.json"):
                continue
            n += 1
            if n > MAX_WALK:
                return
            rel = os.path.relpath(os.path.join(dp, fn), root).replace("\\", "/")
            if glob_match(pattern, rel):
                yield rel


def stale_artifacts(root, pipe=None):
    """Outputs of stages (artifacts with a producing stage, not the author's own) checked against the approval."""
    pipe = pipe or load_pipeline(root)
    st = scenario_status(root, pipe)
    rows, seen = [], set()
    for a in pipe["artifacts"]:
        stg = producer_of(pipe, a["id"])
        if not stg or a["kind"] in ("author", "tool", "process", "workspace", "proposal") or set(a["owners"]) & set(authors(pipe)):
            continue
        for p in a["patterns"]:
            for rel in _walk_pattern(root, p):
                if rel in seen or not artifact_covers(a, rel)[0]:
                    continue
                seen.add(rel)
                stamp = read_stamp(os.path.join(root, rel))
                rows.append({"path": rel, "artifact": a["id"], "stage": stg["id"], "owner": a["owner"],
                             "version": stamp["version"], "ids": stamp["ids"],
                             "verdict": freshness(root, stamp["version"], stamp["ids"], st) if st["version"] else "no_scenario"})
    return st, rows


# ---------------------------------------------------------------- handoff cards (team.py) and stage gates
CTX_KEYS = {"stage": "stage", "etap": "stage", "scenario version": "version", "wersja scenariusza": "version",
            "scenario ids": "ids", "id scenariusza": "ids", "artifacts": "artifacts", "artefakty": "artifacts"}
CTX_RE = re.compile(r"^\s*[-*]?\s*([A-Za-zżźćńółęąśŻŹĆĄŚĘŁÓŃ ]+?)(?:\s*/\s*[A-Za-zżźćńółęąśŻŹĆĄŚĘŁÓŃ ]+?)?\s*:\s*(.+?)\s*$")


def parse_fm(text):
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    out = {}
    for line in (text[3:end] if end > 0 else "").splitlines():
        k, sep, v = line.partition(":")
        if sep:
            out[k.strip().lower()] = v.strip().strip("'\"")
    return out


def card_pipeline_fields(text):
    """The four pipeline fields (Stage, Scenario version, Scenario ids, Artifacts) from a handoff card body."""
    out = {}
    m0 = re.search(r"(?m)^##\s*Context\b.*$", text)
    if m0:
        nxt = re.search(r"(?m)^##\s", text[m0.end():])
        text = text[m0.end():m0.end() + nxt.start()] if nxt else text[m0.end():]
    for line in text.splitlines():
        m = CTX_RE.match(line)
        if not m:
            continue
        key = CTX_KEYS.get(m.group(1).strip().lower())
        if key and key not in out:
            out[key] = m.group(2).strip().strip("`")
    if "ids" in out:
        out["ids"] = _split_ids(out["ids"])
    if "artifacts" in out:
        out["artifacts"] = _split_ids(out["artifacts"])
    return out


def handoff_cards(root):
    d = os.path.join(root, HANDOFF_DIR)
    out = []
    if not os.path.isdir(d):
        return out
    for fn in sorted(os.listdir(d)):
        if not (fn.startswith("HO-") and fn.endswith(".md")):
            continue
        try:
            text = _read(os.path.join(d, fn))
        except OSError:
            continue
        fm = parse_fm(text)
        f = card_pipeline_fields(text)
        if f.get("stage"):
            out.append({"id": fn[:-3], "status": (fm.get("status") or "").lower(), "from": fm.get("from"), "to": fm.get("to"),
                        "stage": f["stage"], "version": f.get("version"), "ids": f.get("ids") or [],
                        "artifacts": f.get("artifacts") or []})
    return out


def stale_cards(root, st, cards=None):
    """Done stage handoffs made before an approved change touching their ids, unless a fresh done card of the same stage
    has since carried the same artifacts."""
    cards = handoff_cards(root) if cards is None else cards
    done = [c for c in cards if c["status"] in HANDOFF_DONE]
    fresh = [c for c in done if freshness(root, c["version"], c["ids"], st) == "ok"]
    out = []
    for c in done:
        if c in fresh:
            continue
        if any(f["stage"] == c["stage"] and (not f["artifacts"] or set(c["artifacts"]) <= set(f["artifacts"])) for f in fresh):
            continue
        out.append(c)
    return out


def delivery(root, pipe, stage, aid, st, cards=None):
    """('ok'|reason, detail) - is input artifact aid of 'stage' delivered by its producing stage?"""
    prod = producer_of(pipe, aid)
    if prod is None or prod["id"] == stage["id"]:
        return "ok", None
    if prod["order"] >= stage["order"]:
        return "input_from_later_stage", "input %s is produced by %s (order %g), not before %s (order %g)" % (
            aid, prod["id"], prod["order"], stage["id"], stage["order"])
    a = artifact_by_id(pipe, aid)
    if a and set(a["owners"]) & set(authors(pipe)):
        if aid == "project-truth" or (a and any(p.lower() == "project_truth.md" for p in a["patterns"])):
            rc, msg = G.truth_check(root)
            return ("ok", None) if rc == 0 else ("truth_not_approved", msg)
        return ("ok", None) if st["approved"] else (st["problem"] or "scenario_not_approved", "the author's scenario is not approved")
    cards = handoff_cards(root) if cards is None else cards
    mine = [c for c in cards if c["stage"] == prod["id"] and (not c["artifacts"] or aid in c["artifacts"])]
    if not mine:
        return "handoff_missing", "no handoff card for stage %s carrying %s (python tools/team.py handoff new ... --stage %s)" % (
            prod["id"], aid, prod["id"])
    done = [c for c in mine if c["status"] in HANDOFF_DONE]
    if not done:
        return "handoff_not_done", "%s for stage %s is %s, needs done (receiver: python tools/team.py handoff set <id> done --by <receiver>)" % (
            mine[-1]["id"], prod["id"], mine[-1]["status"] or "-")
    fresh = [c for c in done if freshness(root, c["version"], c["ids"], st) == "ok"]
    if not fresh:
        c = done[-1]
        return "handoff_stale", "%s for stage %s was made against %s; scenario %s changed ids %s" % (
            c["id"], prod["id"], c["version"] or "(no version)", st["version"], ",".join(changes_since(root, c["version"], st) or ["?"]))
    return "ok", None


GATE_CHECKS = ("scenario_completeness",)
# enforcement_spec_for_technical_side keys the tools implement (where: team.py validate / step.py begin / locks.py)
IMPLEMENTED_SPEC = ("team_py_validate", "step_py_scenario_gate", "step_py_milestone_gate", "approval_chains", "step_py_begin_gate",
                    "locks_py_guard", "stamp", "tests")


def gates(pipe):
    """Gates of the design data ('gates': [{id, after_stage, check, applies_to, rule}])."""
    out = []
    for g in _norm_list_or_dict((pipe.get("raw") or {}).get("gates")):
        out.append({"id": str(g.get("id")), "check": g.get("check") or "scenario_completeness", "after_stage": g.get("after_stage"),
                    "rule": g.get("rule") or ""})
    return out


def starts_after_problems(root, pipe, stage, st):
    """starts_only_after: a gate id (its check must pass) or a stage id (that stage must be done)."""
    probs = []
    gmap = {g["id"]: g for g in gates(pipe)}
    for ref in stage.get("starts_only_after") or []:
        if ref in gmap:
            if gmap[ref]["check"] == "scenario_completeness":
                if st["problem"]:
                    probs.append({"reason": "gate_closed", "detail": "%s: %s" % (ref, gmap[ref]["rule"] or "whole scenario first")})
            else:
                probs.append({"reason": "gate_unknown_check", "detail": "%s: check %r is not implemented" % (ref, gmap[ref]["check"])})
        elif stage_by_id(pipe, ref):
            ok, why = criterion_state(root, pipe, {"id": "starts_only_after"}, {"id": "starts_only_after", "type": "stage_done", "stage": ref},
                                      _ctx(root, pipe, st))
            if not ok:
                probs.append({"reason": "starts_only_after", "detail": why})
        else:
            probs.append({"reason": "starts_only_after", "detail": "unknown gate or stage %s" % ref})
    return probs


def stage_gate(root, stage_id, agent=None, pipe=None):
    """(open, problems [{reason, detail}]) - see the module docstring."""
    pipe = pipe or load_pipeline(root)
    probs = [{"reason": "pipeline_unreadable", "detail": e} for e in pipe["errors"]]
    stage = stage_by_id(pipe, stage_id)
    if not stage:
        probs.append({"reason": "unknown_stage", "detail": "stage %r is not in %s" % (stage_id, pipe["source"])})
        return False, probs
    if agent and agent not in authors(pipe):
        out_owners = {o for aid in stage["outputs"] for o in ((artifact_by_id(pipe, aid) or {}).get("owners") or [])}
        if agent not in stage["owners"] and agent not in out_owners:
            probs.append({"reason": "stage_owner", "detail": "stage %s belongs to %s (outputs: %s), not %s" % (
                stage_id, ",".join(stage["owners"]) or "-", ",".join(sorted(out_owners)) or "-", agent)})
    st = scenario_status(root, pipe)
    if st["problem"]:
        probs.append({"reason": st["problem"], "detail": {
            "scenario_missing": "the author's scenario %s does not exist yet" % st["path"],
            "scenario_not_approved": "the author has not approved %s (python tools/team.py scenario approve --by <author>)" % st["path"],
            "scenario_changed": "%s changed after approval %s; only the author approves the new text" % (st["path"], st["version"]),
            "scenario_approval_invalid": "%s is unreadable, has no SV-YYYYMMDD-NN version or was not approved by the author" % pipe["scenario"]["approval"],
            "scenario_incomplete": "%s is not complete (%s); work starts only from the whole scenario" % (
                st["path"], "; ".join(x["code"] for x in st["completeness"][:6])),
            "scenario_stamp_mismatch": "%s carries scenario_version %s, the approval says %s" % (st["path"], st["stamp"], st["version"]),
        }[st["problem"]]})
    if not (set(stage["owners"]) & set(authors(pipe))):
        probs.extend(starts_after_problems(root, pipe, stage, st))
    for p in milestone_problems(root, pipe, stage, st):
        probs.append(p)
    if pipe["requires_truth"]:
        rc, msg = G.truth_check(root)
        if rc:
            probs.append({"reason": "truth_not_approved", "detail": msg})
    cards = handoff_cards(root)
    seen = set(p["reason"] for p in probs)
    for aid in stage["inputs"]:
        state, detail = delivery(root, pipe, stage, aid, st, cards)
        if state != "ok" and not (state in seen and state.startswith(("scenario", "truth"))):
            probs.append({"reason": state, "detail": detail})
    return not probs, probs


def explain_gate(stage_id, probs):
    return "STAGE %s CLOSED: %s" % (stage_id, "; ".join("%s: %s" % (p["reason"], p["detail"]) for p in probs))


# ---------------------------------------------------------------- write decision (locks.py guard / acquire)
def decide_write(root, agent, rel, pipe=None):
    """{'verdict': allow|forbid|warn, 'rule', 'detail', 'owner', 'stage', 'path'}. An unidentified caller and the author
    are allowed (the guard cannot attribute the write / the author owns the project). warn = advisory mode."""
    rel = rel_of(rel)
    pipe = pipe or load_pipeline(root)
    mode = ownership_mode(pipe)
    res = {"verdict": "allow", "rule": None, "detail": "", "owner": None, "stage": None, "path": rel}
    if not agent or agent in authors(pipe) or agent == "user" or not rel or not is_enforced(pipe, rel):
        return res
    out = _decide_soft(root, agent, rel, pipe, mode, res)
    if out["verdict"] == "forbid":
        return out
    hard = scenario_hard_rule(root, pipe, agent, rel)  # never softened by CCGS_OWNERSHIP_MODE
    if hard:
        out = dict(out)
        out.update(hard)
    return out


def _decide_soft(root, agent, rel, pipe, mode, res):
    """Ownership rules and the stage gate; CCGS_OWNERSHIP_MODE=warn|off softens these (not the scenario-first rule)."""
    if mode == "off":
        return res
    if pipe["errors"] and pipe["authoritative"]:
        res.update(verdict="forbid", rule="pipeline-unreadable",
                   detail="design data %s is unreadable (%s); fix it before writing game data" % (pipe["source"], "; ".join(pipe["errors"])))
        return _soften(res, mode)
    sc_dir = os.path.dirname(pipe["scenario"]["path"]).lower()
    if (sc_dir and (rel.lower() + "/").startswith(sc_dir + "/")) or rel.lower() == pipe["scenario"]["approval"].lower():
        res.update(verdict="forbid", rule="scenario-author-only", owner=",".join(authors(pipe)),
                   detail="%s is the author's scenario area (%s/**, %s); agents read it and propose changes in production/team/%s/proposals/scenario/SP-<NNNN>-<slug>.md" % (
                       rel, sc_dir, pipe["scenario"]["approval"], agent))
        return _soften(res, mode)
    owner, art, conflict = owner_of(pipe, rel)
    res["owner"] = owner
    if conflict:
        res.update(verdict="forbid", rule="ownership-conflict", detail="%s matches %d artifacts (%s) with different owners; the design data must give it one owner" % (
            rel, len(conflict), ", ".join("%s:%s" % (a["id"], ",".join(a["owners"])) for a in conflict)))
        return _soften(res, mode)
    if owner is None:
        res.update(verdict="forbid", rule="unowned-path", detail="%s has no owner in %s; ask the producer (python tools/team.py gap add --owner producer --by %s --title \"owner for %s\")" % (
            rel, pipe["source"], agent, rel))
        return _soften(res, mode)
    if owner in authors(pipe):
        res.update(verdict="forbid", rule="scenario-author-only", detail="%s belongs to the author (%s); agents read it and propose changes in production/team/%s/proposals/scenario/SP-<NNNN>-<slug>.md" % (
            rel, owner, agent))
        return _soften(res, mode)
    if owner != agent:
        res.update(verdict="forbid", rule="not-owner", detail="%s belongs to %s (artifact %s); send the change to the owner: python tools/team.py msg --from %s --to %s --subject ..." % (
            rel, owner, art["id"] if art else "-", agent, owner))
        return _soften(res, mode)
    if stage_mode(pipe) == "enforce":
        stg = producer_of(pipe, art["id"]) if art else None
        if stg:
            res["stage"] = stg["id"]
            ok, probs = stage_gate(root, stg["id"], agent, pipe)
            if not ok:
                res.update(verdict="forbid", rule="stage-gate", detail=explain_gate(stg["id"], probs))
                return _soften(res, mode)
    return res


def _soften(res, mode):
    if mode == "warn" and res["verdict"] == "forbid":
        res["verdict"] = "warn"
    return res


def explain(res, agent=None):
    if res["verdict"] == "allow":
        return "ALLOW %s" % res["path"]
    return "%s %s: %s%s" % ("OWNERSHIP" if res["verdict"] == "forbid" else "OWNERSHIP (advisory)", res["rule"], res["detail"],
                            (" [caller %s]" % agent) if agent else "")


# ---------------------------------------------------------------- validate (team.py validate)
def _real_files(root, pipe):
    """Existing files that are game data: below the production roots or covered by an artifact pattern (bounded)."""
    seen = set()
    roots = [p.rstrip("/") for p in pipe["enforced_roots"]]
    for a in pipe["artifacts"]:
        for p in a["patterns"]:
            lit = []
            for s in _segs(p):
                if _wild(s):
                    break
                lit.append(s)
            roots.append("/".join(lit))
    for r in sorted(set(x for x in roots if x)):
        base = os.path.join(root, r)
        if os.path.isfile(base):
            seen.add(r)
            continue
        n = 0
        for dp, dns, fns in os.walk(base):
            dns[:] = [d for d in dns if d not in SKIP_DIRS and not d.startswith(".")]
            for fn in fns:
                n += 1
                if n > MAX_WALK:
                    break
                if not fn.endswith(".scenario.json"):
                    seen.add(os.path.relpath(os.path.join(dp, fn), root).replace("\\", "/"))
    return sorted(x for x in seen if not is_exempt(x))


def validate(root, agents=None):
    """(errors, warnings). With a pipeline file these are errors: a real path (existing file or artifact sample) matched by
    two artifacts, an existing game-data file without an owner, an owner that is not an agent / the author / {agent}, a
    stage without exactly one owner, an input artifact produced by a later stage, the author being an agent.
    Legacy fallback: overlapping 'owns' are warnings."""
    pipe = load_pipeline(root)
    err, warn = ["data order: %s" % e for e in pipe["errors"]], []
    known = set(agents or ()) | known_agents(root)
    if not pipe["authoritative"]:
        by_pat = {}
        for a in pipe["artifacts"]:
            for p in a["patterns"]:
                by_pat.setdefault(p.lower(), set()).update(a["owners"])
        for p, owners in sorted(by_pat.items()):
            if len(owners) > 1:
                warn.append("ownership (legacy hierarchy owns, no pipeline file): %s has %d owners (%s)" % (p, len(owners), ", ".join(sorted(owners))))
        return sorted(set(err)), warn
    if pipe["errors"]:
        return sorted(set(err)), warn
    for a in authors(pipe):
        if a in known:
            err.append("data order: scenario author %r is an agent; only the human author approves the scenario" % a)
    for a in pipe["artifacts"]:
        if len(a["owners"]) != 1:
            err.append("artifact %s: needs exactly one owner (has %d)" % (a["id"], len(a["owners"])))
        for o in a["owners"]:
            if o not in known and o not in authors(pipe) and o != AGENT_SEG:
                err.append("artifact %s: owner %r is not an agent" % (a["id"], o))
    probes = set(_real_files(root, pipe))
    for a in pipe["artifacts"]:
        probes |= set(s for s in a["samples"] if "*" not in s)
    unowned = {}
    for rel in sorted(probes):
        ms = matching_artifacts(pipe, rel)
        ids = sorted({a["id"] for a, _o, _p in ms})
        if len(ids) > 1:
            err.append("ownership: %s matches %d artifacts (%s)" % (rel, len(ids), ", ".join(ids)))
        elif not ids and is_enforced(pipe, rel) and os.path.basename(rel) not in HOUSEKEEPING:
            unowned.setdefault(os.path.dirname(rel) or rel, []).append(rel)
    for d, files in sorted(unowned.items()):
        err.append("ownership: %d file(s) in %s/ have no owner in %s (e.g. %s)" % (len(files), d, pipe["source"], files[0]))
    for r in reconcile(root, pipe, detail=True):
        if not r["resolved"]:  # a proposer entry is decided by the design data (superseded, see owner reconcile)
            warn.append("hierarchy.json: %s owns %s, %s gives it to %s and no role to %s (design decision; python tools/team.py owner reconcile)" % (
                r["agent"], r["pattern"], pipe["source"], r["owner"], r["agent"]))
    gate_ids = {g["id"] for g in gates(pipe)}
    stage_ids = {s["id"] for s in pipe["stages"]}
    for g in gates(pipe):
        if g["check"] not in GATE_CHECKS:
            err.append("gate %s: check %r is not implemented (known: %s)" % (g["id"], g["check"], ", ".join(GATE_CHECKS)))
    for s in pipe["stages"]:
        for ref in s["starts_only_after"]:
            if ref not in gate_ids and ref not in stage_ids:
                err.append("stage %s: starts_only_after %s is neither a gate nor a stage" % (s["id"], ref))
            elif ref in stage_ids and stage_by_id(pipe, ref)["order"] >= s["order"]:
                err.append("stage %s: starts_only_after the later stage %s" % (s["id"], ref))
        if gate_ids and not s["starts_only_after"] and not (set(s["owners"]) & set(authors(pipe))):
            warn.append("stage %s: no starts_only_after (the whole-scenario gate applies anyway)" % s["id"])
    ids = [s["id"] for s in pipe["stages"]]
    for sid in sorted({x for x in ids if ids.count(x) > 1}):
        err.append("stage %s: id is used more than once" % sid)
    for s in pipe["stages"]:
        if len(s["owners"]) != 1:
            err.append("stage %s: needs exactly one owner (has %d)" % (s["id"], len(s["owners"])))
        elif s["owner"] not in known and s["owner"] not in authors(pipe):
            err.append("stage %s: owner %r is not an agent" % (s["id"], s["owner"]))
        for aid in s["inputs"] + s["outputs"]:
            if not artifact_by_id(pipe, aid):
                err.append("stage %s: unknown artifact %s" % (s["id"], aid))
        for aid in s["inputs"]:
            prod = producer_of(pipe, aid)
            if prod and prod["id"] != s["id"] and prod["order"] >= s["order"]:
                err.append("stage %s: input %s comes from the later stage %s" % (s["id"], aid, prod["id"]))
    return sorted(set(err)), warn


def reconcile(root, pipe=None, detail=False):
    """hierarchy.json 'owns' entries that the pipeline gives to another agent (the pipeline wins for game data).
    detail=True: dicts {agent, pattern, owner, artifact, resolved}. resolved=True when the design data itself names that
    agent as a proposer of the artifact (the role is decided there: it writes proposals to the owner), so the entry is
    superseded, not a conflict. resolved=False = the design data gives the agent no role on that path (a design decision)."""
    pipe = pipe or load_pipeline(root)
    out = []
    if not pipe["authoritative"]:
        return out
    for a in _legacy(root):
        agent = a["owner"]
        for p in a["patterns"]:
            for tail in ("x.md", "x/x.md", "x"):
                probe = p.replace("**", tail).replace("*", "x")
                o, art, _c = owner_of(pipe, probe)
                if o:
                    if o != agent:
                        out.append({"agent": agent, "pattern": p, "owner": o, "artifact": art["id"] if art else None,
                                    "resolved": bool(art and agent in (art.get("proposers") or []))})
                    break
    return out if detail else [(r["agent"], r["pattern"], r["owner"]) for r in out]


def reconcile_apply(root, who, pipe=None):
    """Bring production/team/hierarchy.json 'owns' in line with the pipeline: every entry the pipeline gives to another
    agent leaves 'owns' and is kept under 'owns_superseded' (pattern, owner, artifact, why) - nothing is deleted.
    Only the author or the owner of hierarchy.json in the pipeline may run it, and the write guard must allow it.
    (rc, message)."""
    pipe = pipe or load_pipeline(root)
    rel = "production/team/hierarchy.json"
    if not pipe["authoritative"]:
        return 2, "no authoritative pipeline - nothing to reconcile"
    owner, _art, _c = owner_of(pipe, rel)
    if who not in authors(pipe) and who != owner:
        return 1, "only the author (%s) or the owner of %s (%s) applies the reconcile, not %s" % (
            ", ".join(authors(pipe)), rel, owner or "-", who)
    res = decide_write(root, who, rel, pipe)
    if res["verdict"] == "forbid":
        return 1, explain(res, who)
    rows = reconcile(root, pipe, detail=True)
    if not rows:
        return 0, "hierarchy.json already agrees with %s" % pipe["source"]
    fp = os.path.join(root, *rel.split("/"))
    raw = _read(fp)
    doc = json.loads(raw)
    agents = doc.get("agents") or {}
    now = utcnow().isoformat()
    for r in rows:
        v = agents.get(r["agent"]) or {}
        owns = v.get("owns") or []
        keep = [p for p in owns if norm_pattern(p) != r["pattern"]]
        if len(keep) == len(owns):
            continue
        v["owns"] = keep
        v.setdefault("owns_superseded", []).append({
            "pattern": r["pattern"], "owner": r["owner"], "artifact": r["artifact"], "source": pipe["source"], "at": now,
            "why": "proposer of %s in the pipeline" % r["artifact"] if r["resolved"] else "the pipeline gives this path to %s" % r["owner"]})
    nl = "\r\n" if "\r\n" in raw else "\n"
    text = json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    with open(fp, "wb") as f:
        f.write(text.replace("\n", nl).encode(ENC))
    return 0, "hierarchy.json: %d 'owns' entr%s moved to owns_superseded (the pipeline owns them)" % (len(rows), "y" if len(rows) == 1 else "ies")


# ---------------------------------------------------------------- agent brief (SubagentStart hook)
def brief(root, agent):
    pipe = load_pipeline(root)
    st = scenario_status(root, pipe)
    lines = ["Data order (%s, %s):" % (pipe["source"], ownership_mode(pipe)),
             "Read first: %s (%s, %s)%s, .claude/rules/author-scenario.md." % (
                 st["path"], st["version"] or "no approved version", "approved" if st["approved"] else st["problem"],
                 ", PROJECT_TRUTH.md" if pipe["requires_truth"] else ""),
             "You write only: %s." % (", ".join(owned_patterns(pipe, agent)) or "nothing mapped - ask the producer"),
             "Everything else is read only for you: ask its owner (team.py msg) or log a gap (team.py gap add). "
             "Never change or approve the scenario; propose and ask the author."]
    if pipe["authoritative"] and not st["approved"]:
        lines.append("SCENARIO FIRST: no production work until the author approves the whole scenario (%s). Read, propose, ask." % st["problem"])
    for s in pipe["stages"]:
        outs = {o for aid in s["outputs"] for o in ((artifact_by_id(pipe, aid) or {}).get("owners") or [])}
        if agent in s["owners"] or agent in outs:
            ok, probs = stage_gate(root, s["id"], agent, pipe)
            lines.append("Stage %s: %s%s" % (s["id"], "OPEN" if ok else "closed (%s)" % ", ".join(sorted({p["reason"] for p in probs})),
                                             " - work unit: %s" % s["work_unit"] if s.get("work_unit") else ""))
    return "\n".join(lines)


# ---------------------------------------------------------------- scenario first: completeness and the hard gate
SCENE_DEFAULTS = {"act": r"^A\d{2}$", "chapter": r"^A\d{2}\.C\d{2}$", "scene": r"^A\d{2}\.C\d{2}\.S\d{2}$"}
HEADING_DEFAULT = "^#{2,4} (SC-[A-Z]+|A\\d{2}(\\.C\\d{2}(\\.S\\d{2})?)?) [-\u2014] "
PLACEHOLDER_DEFAULT = r"\[(?![ xX]\])[^\]\n]+\](?!\()"
NONE_WORDS = ("none", "none.", "brak", "brak.", "nie ma", "nie ma.", "-", "n/a", "(none)", "(brak)")
OPEN_SECTION = "SC-OPEN"


def _scenario_rules(pipe):
    """Completeness rules from scenario_spec, tolerant of the keys the design side adds later:
    scenario_spec.completeness.{required_sections, open_question_marker, placeholder_regex} or the same keys directly
    under scenario_spec. Without required_sections: section_ids.fixed_sections. Missing keys are reported as gaps."""
    sc = _get(pipe.get("raw") or {}, "scenario_spec", "scenario", default={})
    sc = sc if isinstance(sc, dict) else {}
    comp = sc.get("completeness") if isinstance(sc.get("completeness"), dict) else {}
    sid = sc.get("section_ids") if isinstance(sc.get("section_ids"), dict) else {}
    gaps = []
    req = _list(_get(comp, "required_sections", default=None) or _get(sc, "required_sections", default=None))
    if not req:
        req = _list(sid.get("fixed_sections"))
        gaps.append("scenario_spec.completeness.required_sections (now taken from section_ids.fixed_sections)" if req else
                    "scenario_spec.completeness.required_sections (no list of required scenario sections at all)")
    marker = _get(comp, "open_question_marker", default=None) or _get(sc, "open_question_marker", default=None)
    if not marker:
        gaps.append("scenario_spec.completeness.open_question_marker (now: every non-empty line under %s other than "
                    "'None'/'Brak' counts as an open question)" % OPEN_SECTION)
    ids = {}
    for k in ("act", "chapter", "scene"):
        rx = (sid.get(k) or {}).get("regex") if isinstance(sid.get(k), dict) else None
        ids[k] = re.compile(rx or SCENE_DEFAULTS[k])
    try:
        heading = re.compile(sid.get("heading_regex") or HEADING_DEFAULT)
    except re.error:
        heading = re.compile(HEADING_DEFAULT)
    ph = _get(comp, "placeholder_regex", default=None) or _get(sc, "placeholder_regex", default=None) or PLACEHOLDER_DEFAULT
    try:
        ph = re.compile(ph)
    except re.error:
        ph = re.compile(PLACEHOLDER_DEFAULT)
    return {"required": [str(x) for x in req], "marker": marker, "ids": ids, "heading": heading, "placeholder": ph, "gaps": gaps}


def _sections(text, heading):
    """[(id, level, title, [body lines])] for the scenario headings; other headings close the previous body."""
    out, cur = [], None
    for line in text.splitlines():
        m = heading.match(line)
        if m:
            cur = (m.group(1), len(line) - len(line.lstrip("#")), line, [])
            out.append(cur)
            continue
        if re.match(r"^#{1,4} ", line):
            cur = None
            continue
        if cur is not None:
            cur[3].append(line)
    return out


def _content(lines):
    body = re.sub(r"<!--.*?-->", "", "\n".join(lines), flags=re.S)
    return [x.strip() for x in body.splitlines() if x.strip() and not re.match(r"^\|?[\s|:-]+\|?$", x.strip())]


def _completeness_fallback(root, pipe=None):
    """{'problems': [{code, detail}], 'gaps': [...], 'counts': {...}} - the whole scenario or nothing: every required
    section present and filled, at least one act, every act with chapters, every chapter with scenes, every act/chapter/
    scene filled, no template placeholder left, no open question, a scenario_version stamp in the first line."""
    pipe = pipe or load_pipeline(root)
    rules = _scenario_rules(pipe)
    fp = os.path.join(root, pipe["scenario"]["path"])
    res = {"problems": [], "gaps": rules["gaps"], "counts": {"acts": 0, "chapters": 0, "scenes": 0}}
    prob = lambda code, detail: res["problems"].append({"code": code, "detail": detail})
    try:
        text = _read(fp)
    except OSError:
        prob("scenario_missing", "%s does not exist (template: .claude/docs/templates/author-scenario.md)" % pipe["scenario"]["path"])
        return res
    first = text.splitlines()[0] if text.strip() else ""
    if not MD_STAMP_RE.search(first):
        prob("stamp_missing", "first line must be <!-- scenario_version: SV-DRAFT --> (the approval writes the version)")
    secs = _sections(text, rules["heading"])
    seen = {}
    for sid_, _lvl, _t, _b in secs:
        seen[sid_] = seen.get(sid_, 0) + 1
    for sid_, n in sorted(seen.items()):
        if n > 1:
            prob("duplicate_id", "%s appears %d times" % (sid_, n))
    by_id = {x[0]: x for x in secs}
    for r in rules["required"]:
        if r not in by_id:
            prob("section_missing", "required section %s is missing" % r)
    acts = [x for x in by_id if rules["ids"]["act"].match(x)]
    chapters = [x for x in by_id if rules["ids"]["chapter"].match(x)]
    scenes = [x for x in by_id if rules["ids"]["scene"].match(x)]
    res["counts"] = {"acts": len(acts), "chapters": len(chapters), "scenes": len(scenes)}
    if not acts:
        prob("no_acts", "no act (A01 ...) - the structure is empty")
    for c in chapters:
        if c.rsplit(".", 1)[0] not in by_id:
            prob("orphan_chapter", "%s has no act %s" % (c, c.rsplit(".", 1)[0]))
    for sc_ in scenes:
        if sc_.rsplit(".", 1)[0] not in by_id:
            prob("orphan_scene", "%s has no chapter %s" % (sc_, sc_.rsplit(".", 1)[0]))
    for a in acts:
        if not any(c.startswith(a + ".") for c in chapters):
            prob("act_without_chapters", "%s has no chapter" % a)
    for c in chapters:
        if not any(x.startswith(c + ".") for x in scenes):
            prob("chapter_without_scenes", "%s has no scene" % c)
    for sid_, _lvl, _t, body in secs:
        lines = _content(body)
        if sid_ != OPEN_SECTION and not lines:
            prob("section_empty", "%s is empty" % sid_)
        hits = [x for x in lines if rules["placeholder"].search(x.replace(rules["marker"], "") if rules["marker"] else x)]
        if hits:
            prob("placeholder", "%s still has template placeholders (%s)" % (sid_, hits[0][:60]))
    if rules["marker"]:
        opens = [x.strip() for x in text.splitlines() if rules["marker"] in x]
    else:
        opens = [x for x in _content(by_id[OPEN_SECTION][3]) if x.lower().lstrip("-* ").strip() not in NONE_WORDS] if OPEN_SECTION in by_id else []
    if opens:
        prob("open_questions", "%d open question(s) of the author (%s) - all must be decided first" % (len(opens), opens[0][:60]))
    return res


def scenario_text(fp):
    """The scenario normalised as scenario_completeness.normalise says: UTF-8, CRLF -> LF."""
    with open(fp, "rb") as f:
        return f.read().decode(ENC, "replace").replace("\r\n", "\n")


def scenario_sha(fp):
    """sha256 of the normalised scenario text (the approval compares this)."""
    return hashlib.sha256(scenario_text(fp).encode(ENC)).hexdigest()


def completeness_spec(pipe):
    sc = (pipe.get("raw") or {}).get("scenario_completeness")
    return sc if isinstance(sc, dict) else None


def scenario_completeness(root, pipe=None, ignore_version=False):
    """{'problems': [{code, detail}], 'gaps': [...], 'counts': {...}}. The design file's scenario_completeness block
    (checks SCN-01..SCN-11; SCN-12, the approval, is scenario_status) when present, else a fallback from scenario_spec.
    ignore_version=True skips the version checks (SCN-11 and the SV-DRAFT marker) - only for `scenario approve`,
    which writes the version and then re-checks everything."""
    pipe = pipe or load_pipeline(root)
    spec = completeness_spec(pipe)
    if spec is None:
        return _completeness_fallback(root, pipe)
    res = {"problems": [], "gaps": [], "counts": {"acts": 0, "chapters": 0, "scenes": 0, "endings": 0}}
    prob = lambda code, detail: res["problems"].append({"code": code, "detail": detail})
    fp = os.path.join(root, pipe["scenario"]["path"])
    try:
        text = scenario_text(fp)
    except OSError:
        prob("scenario_missing", "%s does not exist (template: .claude/docs/templates/author-scenario.md)" % pipe["scenario"]["path"])
        return res

    def rx(key, default):
        try:
            return re.compile(spec.get(key) or default)
        except re.error:
            res["gaps"].append("scenario_completeness.%s is not a valid regex" % key)
            return re.compile(default)
    heading = rx("heading_regex", r"^(#{2,4}) (SC-[A-Z]+|A\d{2}(?:\.C\d{2}(?:\.S\d{2})?)?) [-\u2014] (.+)$")
    field_re = rx("field_regex", r"^- ([A-Za-z][A-Za-z0-9_ ]*): (.+)$")
    ending_re = rx("ending_regex", r"^- (E\d{2}) [-\u2014] (.+)$")
    ph_re = rx("placeholder_regex", r"\[[A-Za-z][^\]\n]+\](?!\()")
    ver = spec.get("version") if isinstance(spec.get("version"), dict) else {}
    stamp_re = re.compile(ver.get("stamp_line_regex") or r"^<!-- scenario_version: (SV-\d{8}-\d{2}) -->$")
    lines = text.split("\n")
    secs, cur = [], None
    for line in lines:
        m = heading.match(line)
        if m:
            sid_ = m.group(2) if heading.groups >= 2 else m.group(1)
            cur = {"id": sid_, "body": []}
            secs.append(cur)
        elif cur is not None:  # a body runs to the next scenario heading (as the design-side reference does)
            cur["body"].append(line)
    by_id, dup = {}, set()
    for s in secs:
        if s["id"] in by_id:
            dup.add(s["id"])
        by_id.setdefault(s["id"], s)
    has_body = lambda sid_: any(x.strip() for x in by_id[sid_]["body"])
    fields = lambda sid_: {m.group(1).strip(): m.group(2).strip() for m in (field_re.match(x) for x in by_id[sid_]["body"]) if m}
    # SCN-01 / SCN-02
    for r in _list(spec.get("required_fixed_sections")):
        n = sum(1 for s in secs if s["id"] == r)
        if n != 1:
            prob("SCN-01", "section %s appears %d times (exactly once)" % (r, n))
    for r in _list(spec.get("sections_need_body")):
        if r in by_id and not has_body(r):
            prob("SCN-02", "section %s has no body" % r)
    for d in sorted(dup):
        if not d.startswith("SC-"):
            prob("SCN-04", "id %s appears more than once" % d)
    # SCN-03
    if "SC-META" in by_id:
        mf = fields("SC-META")
        for k in _list(spec.get("meta_required_fields")):
            if not mf.get(k):
                prob("SCN-03", "SC-META has no '%s'" % k)
        sv = _list(spec.get("meta_status_values"))
        if sv and mf.get("Status") and mf.get("Status") not in sv:
            prob("SCN-03", "SC-META Status is '%s', must be one of %s" % (mf.get("Status"), ", ".join(sv)))
    # SCN-04 / SCN-05
    act_re, ch_re, sc_re = re.compile(r"^A\d{2}$"), re.compile(r"^A\d{2}\.C\d{2}$"), re.compile(r"^A\d{2}\.C\d{2}\.S\d{2}$")
    acts = [s["id"] for s in secs if act_re.match(s["id"])]
    chapters = [s["id"] for s in secs if ch_re.match(s["id"])]
    scenes = [s["id"] for s in secs if sc_re.match(s["id"])]
    rs = spec.get("required_structure") if isinstance(spec.get("required_structure"), dict) else {}
    if len(set(acts)) < int(rs.get("acts_min", 1)):
        prob("SCN-04", "%d act(s), at least %s" % (len(set(acts)), rs.get("acts_min", 1)))
    for a in sorted(set(acts)):
        n = len({c for c in chapters if c.startswith(a + ".")})
        if n < int(rs.get("chapters_per_act_min", 1)):
            prob("SCN-04", "act %s has %d chapter(s), at least %s" % (a, n, rs.get("chapters_per_act_min", 1)))
    for c in sorted(set(chapters)):
        if c.rsplit(".", 1)[0] not in by_id:
            prob("SCN-04", "chapter %s has no act" % c)
        n = len({x for x in scenes if x.startswith(c + ".")})
        if n < int(rs.get("scenes_per_chapter_min", 1)):
            prob("SCN-04", "chapter %s has %d scene(s), at least %s" % (c, n, rs.get("scenes_per_chapter_min", 1)))
    for x in sorted(set(scenes)):
        if x.rsplit(".", 1)[0] not in by_id:
            prob("SCN-04", "scene %s has no chapter" % x)
    if spec.get("acts_need_body", True):
        for a in sorted(set(acts)):
            if not has_body(a):
                prob("SCN-05", "act %s has no body" % a)
    if spec.get("chapters_need_body", True):
        for c in sorted(set(chapters)):
            if not has_body(c):
                prob("SCN-05", "chapter %s has no body" % c)
    # SCN-06
    status_vals = _list(spec.get("scene_status_values")) or ["planned", "cut"]
    live, leads = set(), {}
    for x in sorted(set(scenes)):
        f = fields(x)
        st_ = f.get("Status", "")
        cut = st_ == "cut"
        need = _list(spec.get("cut_scene_required_fields")) if cut else _list(spec.get("scene_required_fields"))
        for k in need:
            if not f.get(k):
                prob("SCN-06", "scene %s has no '%s'" % (x, k))
        if st_ and st_ not in status_vals:
            prob("SCN-06", "scene %s Status '%s' is not one of %s" % (x, st_, ", ".join(status_vals)))
        if not cut:
            live.add(x)
            leads[x] = [y.strip() for y in f.get("Leads to", "").split(",") if y.strip()]
    # SCN-08 endings
    endings = []
    if "SC-ENDINGS" in by_id:
        endings = [m.group(1) for m in (ending_re.match(x) for x in by_id["SC-ENDINGS"]["body"]) if m]
    res["counts"] = {"acts": len(set(acts)), "chapters": len(set(chapters)), "scenes": len(set(scenes)), "endings": len(endings)}
    # SCN-07
    targets = live | set(endings)
    for x, ys in sorted(leads.items()):
        for y in ys:
            if y not in targets:
                prob("SCN-07", "scene %s leads to %s, which is not a non-cut scene or an ending" % (x, y))
    if len(endings) < int(rs.get("endings_min", 0) or 0):
        prob("SCN-08", "%d ending(s) in SC-ENDINGS, at least %s" % (len(endings), rs.get("endings_min")))
    reached = {y for ys in leads.values() for y in ys}
    for e in endings:
        if e not in reached:
            prob("SCN-08", "ending %s is not reached by any 'Leads to'" % e)
    # SCN-09 markers (case-sensitive substrings, comments included)
    draft = _get(_get(pipe.get("raw") or {}, "scenario_spec", default={}) or {}, "scenario_version", default={}) or {}
    draft_value = draft.get("draft_value", DRAFT) if isinstance(draft, dict) else DRAFT
    for mk in _list(spec.get("blocking_markers")):
        if ignore_version and mk == draft_value:
            continue
        hit = next((i for i, x in enumerate(lines, 1) if mk in x), None)
        if hit:
            prob("SCN-09", "blocking marker '%s' on line %d" % (mk, hit))
    for mk in _list(spec.get("open_question_markers")):
        hit = next((i for i, x in enumerate(lines, 1) if mk in x), None)
        if hit:
            prob("SCN-09", "open question '%s' on line %d - the author decides it first" % (mk, hit))
    # SCN-10 placeholders
    for i, x in enumerate(lines, 1):
        if ph_re.search(x):
            prob("SCN-10", "template placeholder on line %d (%s)" % (i, x.strip()[:60]))
            break
    # SCN-11 version
    if not ignore_version:
        m = stamp_re.match(lines[0] if lines else "")
        meta_v = fields("SC-META").get("scenario_version") if "SC-META" in by_id else None
        if not m:
            prob("SCN-11", "line 1 is not a stamp <!-- scenario_version: SV-YYYYMMDD-NN --> (draft or missing)")
        elif meta_v != m.group(1):
            prob("SCN-11", "line-1 stamp %s differs from SC-META scenario_version %s" % (m.group(1), meta_v or "-"))
    return res


def stamp_scenario(fp, version):
    """Write the approved version into the scenario's first-line stamp and the SC-META 'scenario_version:' line."""
    with open(fp, "rb") as f:
        raw = f.read().decode(ENC)
    lines = raw.splitlines(True)  # keep each line's own ending (files may mix LF and CRLF)
    nl = "\r\n" if "\r\n" in raw else "\n"
    stamp = "<!-- scenario_version: %s -->" % version
    if lines and MD_STAMP_RE.search(lines[0]):
        lines[0] = MD_STAMP_RE.sub(stamp, lines[0], count=1)
    else:
        lines.insert(0, stamp + nl)
    for i, line in enumerate(lines[1:], 1):
        m = re.match(r"^([ \t]*[-*][ \t]*scenario_version:[ \t]*)[^\s]+", line)
        if m:
            lines[i] = m.group(1) + version + line[m.end():]
            break
    with open(fp, "wb") as f:
        f.write("".join(lines).encode(ENC))


SCENARIO_PROBLEM_TEXT = {
    "scenario_missing": "the author's scenario does not exist yet",
    "scenario_not_approved": "the author has not approved the scenario",
    "scenario_changed": "the scenario changed after its approval; only the author re-approves it",
    "scenario_approval_invalid": "the approval record is unreadable, has no SV-YYYYMMDD-NN version or was not made by the author",
    "scenario_incomplete": "the scenario is not complete",
    "scenario_stamp_mismatch": "the scenario's version stamp differs from the approval",
}


def scn12(st):
    """SCN-12 (the approval) from scenario_status: (ok, detail)."""
    if st["approved"]:
        return True, "approved %s by %s (sha256 of the LF-normalised text matches)" % (st["version"], st["approved_by"])
    if st["problem"] == "scenario_incomplete" and st.get("version"):
        return True, "record %s present; SCN-01..11 fail" % st["version"]
    return False, SCENARIO_PROBLEM_TEXT.get(st["problem"], st["problem"] or "not approved")


def scenario_first(root, pipe=None):
    """None when production may run (no pipeline file, or the whole scenario approved by the author and unchanged);
    otherwise the scenario status with its problem. No environment variable switches this off."""
    pipe = pipe or load_pipeline(root)
    if not pipe["authoritative"]:
        return None
    st = scenario_status(root, pipe)
    return None if st["approved"] else st


def explain_scenario_first(st):
    extra = ""
    if st.get("completeness") and st["problem"] in ("scenario_incomplete", "scenario_not_approved", "scenario_changed"):
        extra = " Missing: " + "; ".join("%s: %s" % (x["code"], x["detail"]) for x in st["completeness"][:8]) + "."
    return ("SCENARIO FIRST [%s]: no production work before the author's whole scenario is approved - %s (%s, version %s).%s "
            "Agents read it, propose changes (production/team/<agent>/proposals/scenario/) and ask the author; only the author "
            "approves: python tools/team.py scenario approve --by <author>." % (
                st["problem"], SCENARIO_PROBLEM_TEXT.get(st["problem"], st["problem"]), st["path"], st["version"] or "-", extra))


def scenario_hard_rule(root, pipe, agent, rel):
    """Rules no mode softens, for an identified agent on an enforced path: the scenario area is the author's, and no game
    data is written before the whole scenario is approved (own workspace and proposals stay writable)."""
    if not pipe["authoritative"]:
        return None
    sc_dir = os.path.dirname(pipe["scenario"]["path"]).lower()
    low = rel.lower()
    if (sc_dir and (low + "/").startswith(sc_dir + "/")) or low == pipe["scenario"]["approval"].lower():
        return {"verdict": "forbid", "rule": "scenario-author-only", "owner": ",".join(authors(pipe)),
                "detail": "%s is the author's scenario area (%s/**, %s); agents read it and propose changes in production/team/%s/proposals/scenario/SP-<NNNN>-<slug>.md" % (
                    rel, sc_dir, pipe["scenario"]["approval"], agent)}
    _o, art, _c = owner_of(pipe, rel)
    if art and art["kind"] in ("workspace", "proposal"):
        return None
    st = scenario_first(root, pipe)
    if st:
        return {"verdict": "forbid", "rule": "scenario-first", "detail": explain_scenario_first(st)}
    return None


# ---------------------------------------------------------------- milestones, departments, approval chains
APPROVAL_LOG = "production/milestones/approvals.jsonl"
EVALUABLE = ("stage_done", "scenario_gate", "exit_review", "author_signoff", "file_glob", "glob_none_with", "milestone_exit",
             "story_status", "coverage", "command")


def _norm_list_or_dict(x):
    if isinstance(x, dict):
        return [dict(v, id=v.get("id", k)) if isinstance(v, dict) else {"id": k, "value": v} for k, v in x.items()]
    return [v for v in (x or []) if isinstance(v, dict)] if isinstance(x, list) else []


def milestones(pipe):
    """Milestones of the design data ('milestones': list or {id: {...}}): id, name, order, stages (or phases),
    entry_criteria, exit_criteria (typed: criterion_types). Empty when the key is missing (a gap)."""
    out = []
    for i, m in enumerate(_norm_list_or_dict((pipe.get("raw") or {}).get("milestones"))):
        try:
            order = float(m.get("order", i + 1))
        except (TypeError, ValueError):
            order = float(i + 1)
        mid = str(m.get("id") or "M%02d" % (i + 1))
        crit = lambda key, tag: [dict(c, id=str(c.get("id") or "%s-%s-%02d" % (mid, tag, j + 1)))
                                 for j, c in enumerate(_norm_list_or_dict(m.get(key)))]
        out.append({"id": mid, "name": m.get("name") or "", "order": order, "stages": _list(m.get("stages")),
                    "phases": _list(m.get("phases")), "entry_criteria": crit("entry_criteria", "EN"),
                    "exit_criteria": crit("exit_criteria", "EX")})
    return sorted(out, key=lambda m: m["order"])


def milestone_by_id(ms, mid):
    return next((m for m in ms if m["id"] == mid), None)


def departments(root, pipe):
    """{id: {head, members, approval_chain, source}}: the design data's 'departments' (lead/head, approval_chain), else
    production/team/departments.json (lead, no chain)."""
    out = {}
    for d in _norm_list_or_dict((pipe.get("raw") or {}).get("departments")):
        out[str(d["id"])] = {"head": _get(d, "head", "lead"), "members": _list(d.get("members")),
                             "approval_chain": _list(_get(d, "approval_chain", "approval_path", default=None)), "source": pipe["source"]}
    if out:
        return out
    try:
        dj = json.loads(_read(os.path.join(root, "production", "team", "departments.json")))
    except (OSError, ValueError):
        return {}
    deps = dj.get("departments") if isinstance(dj.get("departments"), dict) else {}
    for k, d in deps.items():
        if isinstance(d, dict):
            out[k] = {"head": d.get("lead"), "members": _list(d.get("members")), "approval_chain": [],
                      "source": "production/team/departments.json"}
    return out


def department_of(deps, agent):
    for k, d in sorted(deps.items()):
        if agent == d["head"] or agent in d["members"]:
            return k
    return None


def criterion_chain(root, pipe, c, deps=None):
    """Ordered approvers of a criterion: its approval_chain; a department id stands for that department's chain
    (department lead first). Never contains the author's own sign-off (author_signoff is separate)."""
    deps = departments(root, pipe) if deps is None else deps
    out = []
    for e in _list(_get(c, "approval_chain", "approval_path", default=None)):
        e = str(e)
        key = e.split(":", 1)[1] if e.startswith("head:") else e
        if key in deps:
            out += deps[key]["approval_chain"] or ([deps[key]["head"]] if deps[key]["head"] else [])
        else:
            out.append(e)
    return out


def stage_milestone(pipe, stage, ms=None):
    ms = milestones(pipe) if ms is None else ms
    if stage.get("milestone"):
        m = milestone_by_id(ms, stage["milestone"])
        if m:
            return m
    for m in ms:
        if stage["id"] in m["stages"] or (stage.get("phase") and stage["phase"] in m["phases"]):
            return m
    return None


def _jsonl(fp):
    out = []
    if os.path.isfile(fp):
        for line in _read(fp).splitlines():
            with contextlib.suppress(ValueError):
                d = json.loads(line)
                if isinstance(d, dict):
                    out.append(d)
    return out


def approvals_log(root):
    return _jsonl(os.path.join(root, APPROVAL_LOG))


def _ctx(root, pipe, st=None):
    return {"st": st or scenario_status(root, pipe), "cards": handoff_cards(root), "log": approvals_log(root),
            "deps": departments(root, pipe), "ms": milestones(pipe), "depth": 0}


def criterion_state(root, pipe, m, c, ctx=None):
    """(met, detail) for one typed criterion (criterion_types of the design data). story_status / coverage / command
    follow criterion_formats (fail closed: a missing field, file, id or evidence = not met; commands are never run).
    Unknown types are never met and appear in design_gaps."""
    ctx = ctx or _ctx(root, pipe)
    st, t = ctx["st"], c.get("type")
    if t == "scenario_gate":
        return (True, "") if st["approved"] else (False, "scenario %s" % st["problem"])
    if t == "stage_done":
        s = stage_by_id(pipe, c.get("stage") or "")
        if not s:
            return False, "unknown stage %s" % c.get("stage")
        probe = {"id": "milestone:%s" % m["id"], "order": float("inf")}
        miss = [aid + ":" + state for aid in s["outputs"] for state, _d in [delivery(root, pipe, probe, aid, st, ctx["cards"])] if state != "ok"]
        if not miss:
            return True, ""
        if c.get("optional") and any(r.get("criterion") == c["id"] and r.get("kind") == "skip" and r.get("scenario_version") == st["version"]
                                     for r in ctx["log"]):
            return True, "skipped by the producer"
        return False, "stage %s not done (%s)" % (s["id"], ", ".join(miss))
    if t == "exit_review":
        rec = c.get("record")
        if not rec or not os.path.isfile(os.path.join(root, rec)):
            return False, "review record %s missing" % (rec or "(none)")
        chain = criterion_chain(root, pipe, c, ctx["deps"])
        if not chain:
            return False, "no approval_chain"
        got = [r.get("by") for r in ctx["log"] if r.get("criterion") == c["id"] and r.get("kind") == "approve"
               and r.get("scenario_version") == st["version"]]
        for i, who in enumerate(chain):
            if i >= len(got) or got[i] != who:
                return False, "approval %d/%d by %s missing (chain %s)" % (i + 1, len(chain), who, " -> ".join(chain))
        return True, ""
    if t == "author_signoff":
        rec = read_json(os.path.join(root, c.get("record") or "")) if c.get("record") else None
        if not rec or rec.get("_unreadable"):
            return False, "author sign-off %s missing" % (c.get("record") or "(no record path)")
        if rec.get("approved_by") not in authors(pipe) or rec.get("approved_by") in known_agents(root):
            return False, "sign-off not by the author"
        if rec.get("scenario_version") != st["version"]:
            return False, "sign-off made against scenario %s, current %s" % (rec.get("scenario_version"), st["version"])
        return True, ""
    if t == "file_glob":
        n = len(list(_walk_pattern(root, c.get("glob") or "")))
        return (n >= int(c.get("min", 1)), "%d file(s) match %s, need %s" % (n, c.get("glob"), c.get("min", 1)))
    if t == "glob_none_with":
        all_of, any_of = _list(c.get("all_of")), _list(c.get("any_of"))
        for rel in _walk_pattern(root, c.get("glob") or ""):
            with contextlib.suppress(OSError):
                body = _read(os.path.join(root, rel))
                if all(x in body for x in all_of) and (not any_of or any(x in body for x in any_of)):
                    return False, "%s matches (%s)" % (rel, ", ".join(all_of + any_of))
        return True, ""
    if t == "milestone_exit":
        tm = milestone_by_id(ctx["ms"], c.get("milestone") or "")
        if not tm:
            return False, "unknown milestone %s" % c.get("milestone")
        if ctx["depth"] > len(ctx["ms"]):
            return False, "milestone_exit cycle"
        ctx["depth"] += 1
        try:
            open_ = [x["id"] for x in tm["exit_criteria"] if not criterion_state(root, pipe, tm, x, ctx)[0]]
        finally:
            ctx["depth"] -= 1
        return (not open_, "milestone %s open: %s" % (tm["id"], ", ".join(open_[:8]) + (" ..." if len(open_) > 8 else "")))
    if t in FORMAT_TYPES:
        fmt = criterion_format(pipe, t)
        if fmt is None:
            return False, "criterion_formats.%s is missing in %s (design gap)" % (t, pipe["source"])
        miss = [k for k in _list(fmt.get("required")) if k not in c]
        if miss:
            return False, "%s lacks required field(s) %s (criterion_formats.%s)" % (c["id"], ", ".join(miss), t)
        return {"story_status": _story_status, "coverage": _coverage, "command": _command_evidence}[t](root, pipe, c, fmt, st)
    return False, "type %r is not machine-checkable yet (design gap)" % t


# ---------------------------------------------------------------- criterion_formats: story_status, coverage, command
FORMAT_TYPES = ("story_status", "coverage", "command")
EVIDENCE_SCHEMA = "ccgs.command-evidence/1"
ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)$")
SCENE_ID_RE = re.compile(r"^A\d{2}\.C\d{2}\.S\d{2}$")


def criterion_format(pipe, t):
    f = ((pipe.get("raw") or {}).get("criterion_formats") or {})
    return f.get(t) if isinstance(f, dict) and isinstance(f.get(t), dict) else None


def id_covers(a, b, mode="prefix"):
    """id_match: prefix = a covers itself and every id below it by whole segments; exact = equal."""
    a, b = a.strip(), b.strip()
    return a == b or (mode == "prefix" and b.startswith(a + "."))


def file_ids(root, rel, source="stamp"):
    """Scene ids of a file (scene_ids_source: stamp = its scenario stamp ids: markdown comment, YAML/JSON key, sidecar)."""
    if source != "stamp":
        return None
    return [x for x in read_stamp(os.path.join(root, rel))["ids"] if x and x != WHOLE]


def field_value(text, field):
    """Value of a line '<field>: <value>' (also '- **Field:** value') - the status_line_regex format."""
    rx = re.compile(r"^(?:[-*] )?(?:\*\*)?%s(?:\*\*)?:(?:\*\*)?\s*(?:\*\*)?([A-Za-z0-9_][A-Za-z0-9_ ./-]*?)(?:\*\*)?\s*$" % re.escape(field))
    for line in text.splitlines():
        m = rx.match(line.strip())
        if m:
            return m.group(1).strip()
    return None


def _status_regex(fmt, field):
    pat = fmt.get("status_line_regex")
    if pat:
        try:
            return re.compile(pat.replace("{status_field}", re.escape(field)))
        except re.error:
            pass
    return None


def _field_of(text, field, fmt):
    rx = _status_regex(fmt, field)
    if rx is None:
        return field_value(text, field)
    for line in text.splitlines():
        m = rx.match(line.strip())
        if m:
            return m.group(1).strip()
    return None


def _story_status(root, pipe, c, fmt, st):
    if c.get("scene_ids_source") != "stamp":
        return False, "scene_ids_source %r is not supported (stamp)" % c.get("scene_ids_source")
    scope = c.get("scope") if isinstance(c.get("scope"), dict) else {"kind": c.get("scope")}
    kind = scope.get("kind")
    if kind not in ("all", "scene_ids_of", "field"):
        return False, "scope kind %r is unknown (all, scene_ids_of, field)" % kind
    scope_ids = None
    if kind == "scene_ids_of":
        f = scope.get("file") or ""
        if not f or not os.path.isfile(os.path.join(root, f)):
            return False, "scope file %s missing" % (f or "(none)")
        scope_ids = file_ids(root, f)
        if not scope_ids:
            return False, "scope file %s has no scenario_ids stamp" % f
    if kind == "field" and not (scope.get("field") and scope.get("value") is not None):
        return False, "scope kind field needs field and value"
    field, want, ignore = c["status_field"], str(c["status"]), [str(x) for x in _list(c.get("ignore_status"))]
    in_scope, bad = [], []
    for rel in sorted(_walk_pattern(root, c["stories"])):
        try:
            text = _read(os.path.join(root, rel))
        except OSError:
            continue
        if kind == "scene_ids_of" and not ids_touch(file_ids(root, rel), scope_ids):
            continue
        if kind == "field" and _field_of(text, scope["field"], fmt) != str(scope["value"]):
            continue
        status = _field_of(text, field, fmt)
        if status in ignore:
            continue
        in_scope.append(rel)
        if status is None:
            bad.append("%s (no %s line)" % (rel, field))
        elif status != want:
            bad.append("%s (%s: %s)" % (rel, field, status))
    try:
        need = int(c["min_matches"])
    except (TypeError, ValueError):
        return False, "min_matches %r is not an integer" % c.get("min_matches")
    if len(in_scope) < need:
        return False, "%d stor%s in scope (%s), need %d" % (len(in_scope), "y" if len(in_scope) == 1 else "ies", c["stories"], need)
    if bad:
        return False, "not %s: %s" % (want, ", ".join(bad[:6]) + (" ..." if len(bad) > 6 else ""))
    return True, "%d stor%s %s" % (len(in_scope), "y" if len(in_scope) == 1 else "ies", want)


def scenario_scenes(root, pipe):
    """[(scene id, Status)] of design/scenario/scenario.md (heading_regex / field_regex of scenario_completeness)."""
    spec = completeness_spec(pipe) or {}
    try:
        text = scenario_text(os.path.join(root, pipe["scenario"]["path"]))
    except OSError:
        return []
    try:
        head = re.compile(spec.get("heading_regex") or r"^(#{2,4}) (SC-[A-Z]+|A\d{2}(?:\.C\d{2}(?:\.S\d{2})?)?) [-\u2014] (.+)$")
        fld = re.compile(spec.get("field_regex") or r"^- ([A-Za-z][A-Za-z0-9_ ]*): (.+)$")
    except re.error:
        return []
    out, cur = [], None
    for line in text.split("\n"):
        m = head.match(line)
        if m:
            sid = m.group(2) if head.groups >= 2 else m.group(1)
            cur = [sid, None] if SCENE_ID_RE.match(sid) else None
            if cur:
                out.append(cur)
        elif cur is not None and cur[1] is None:
            mf = fld.match(line)
            if mf and mf.group(1).strip() == "Status":
                cur[1] = mf.group(2).strip()
    return [tuple(x) for x in out]


def _coverage(root, pipe, c, fmt, st):
    if c.get("scene_ids_source") != "stamp":
        return False, "scene_ids_source %r is not supported (stamp)" % c.get("scene_ids_source")
    if c.get("against") != "scenario_scene_ids":
        return False, "against %r is not supported (scenario_scene_ids)" % c.get("against")
    mode = c.get("id_match")
    if mode not in ("prefix", "exact"):
        return False, "id_match %r is unknown (prefix, exact)" % mode
    if not st["approved"]:
        return False, "coverage is measured against the approved scenario (%s)" % st["problem"]
    scenes = [sid for sid, status in scenario_scenes(root, pipe) if not (c.get("skip_cut_scenes") is True and (status or "").lower() == "cut")]
    if not scenes:
        return False, "the approved scenario has no scene ids"
    rf = c.get("require_field")
    if rf is not None and not (isinstance(rf, dict) and rf.get("field") and rf.get("path_template")):
        return False, "require_field needs field and path_template"
    files, cover, skipped = 0, [], []
    for rel in sorted(_walk_pattern(root, c["source"])):
        if rf:
            try:
                v = _field_of(_read(os.path.join(root, rel)), rf["field"], fmt)
            except OSError:
                v = None
            target = rf["path_template"].replace("{value}", v or "")
            if not v or not os.path.isfile(os.path.join(root, *target.split("/"))):
                skipped.append("%s (%s)" % (rel, ("no %s line" % rf["field"]) if not v else "%s missing" % target))
                continue
        files += 1
        cover.extend(file_ids(root, rel) or [])
    try:
        need = int(c["min_files"])
    except (TypeError, ValueError):
        return False, "min_files %r is not an integer" % c.get("min_files")
    if files < need:
        return False, "%d counting file(s) match %s, need %d%s" % (files, c["source"], need, ("; not counted: " + ", ".join(skipped[:4])) if skipped else "")
    missing = [sid for sid in scenes if not any(id_covers(a, sid, mode) for a in cover)]
    if missing:
        return False, "%d of %d scene(s) not covered: %s" % (len(missing), len(scenes), ", ".join(missing[:8]) + (" ..." if len(missing) > 8 else ""))
    return True, "%d scene(s) covered by %d file(s)" % (len(scenes), files)


def evidence_problems(root, c, st, ev_rel=None):
    """Strict check of a ccgs.command-evidence/1 file (never runs anything). [] = valid and current."""
    rel = ev_rel or c.get("evidence") or ""
    if c.get("evidence_format") != EVIDENCE_SCHEMA:
        return ["evidence_format %r is not supported (%s)" % (c.get("evidence_format"), EVIDENCE_SCHEMA)]
    fp = os.path.join(root, *rel.split("/")) if rel else ""
    if not rel or not os.path.isfile(fp):
        return ["evidence %s missing (the owner runs the command and writes it; the gate never runs it)" % (rel or "(none)")]
    try:
        with open(fp, "rb") as f:
            d = json.loads(f.read().decode("utf-8"))
    except (OSError, ValueError, UnicodeDecodeError) as e:
        return ["evidence %s is not valid UTF-8 JSON (%s)" % (rel, e.__class__.__name__)]
    if not isinstance(d, dict):
        return ["evidence %s is not a JSON object" % rel]
    probs = []
    req = ("schema", "command", "exit_code", "started_at", "finished_at", "scenario_version", "log", "log_sha256")
    miss = [k for k in req if k not in d]
    if miss:
        return ["evidence %s lacks %s" % (rel, ", ".join(miss))]
    allowed = set(req) | {"passed", "failed", "errors", "skipped", "error_lines", "engine_version", "engine_pin", "configuration", "platform", "by"}
    extra = sorted(set(d) - allowed)
    if extra:
        probs.append("unknown field(s) %s" % ", ".join(extra))
    isint = lambda v: isinstance(v, int) and not isinstance(v, bool)
    if d["schema"] != EVIDENCE_SCHEMA:
        probs.append("schema %r, expected %s" % (d["schema"], EVIDENCE_SCHEMA))
    if d["command"] != c.get("command"):
        probs.append("command %r differs from the criterion's %r" % (d["command"], c.get("command")))
    if not isint(d["exit_code"]):
        probs.append("exit_code is not an integer")
    for k in ("passed", "failed", "errors", "skipped", "error_lines"):
        if k in d and not (isint(d[k]) and d[k] >= 0):
            probs.append("%s is not a non-negative integer" % k)
    for k in ("engine_version", "configuration", "platform", "by"):
        if k in d and not isinstance(d[k], str):
            probs.append("%s is not a string" % k)
    if "engine_pin" in d and not isinstance(d["engine_pin"], bool):
        probs.append("engine_pin is not true/false")
    times = []
    for k in ("started_at", "finished_at"):
        v = d[k]
        if not (isinstance(v, str) and ISO_UTC_RE.match(v)):
            probs.append("%s is not ISO 8601 UTC" % k)
            continue
        try:
            times.append(dt.datetime.fromisoformat(v.replace("Z", "+00:00")))
        except ValueError:
            probs.append("%s is not a valid time" % k)
    if len(times) == 2 and times[1] < times[0]:
        probs.append("finished_at is before started_at")
    sv = d["scenario_version"]
    if not (isinstance(sv, str) and VERSION_RE.match(sv)):
        probs.append("scenario_version %r is not SV-YYYYMMDD-NN" % sv)
    elif not st["approved"]:
        probs.append("the scenario is not approved (%s)" % st["problem"])
    elif sv != st["version"]:
        probs.append("STALE: run against scenario %s, current %s - run it again" % (sv, st["version"]))
    log = d["log"]
    if not isinstance(log, str) or not log or os.path.isabs(log) or ".." in log.replace("\\", "/").split("/") or re.match(r"^[A-Za-z]:", log):
        probs.append("log %r is not a repo-relative path" % (log,))
    else:
        lp = os.path.join(root, *log.replace("\\", "/").split("/"))
        if not os.path.isfile(lp):
            probs.append("log %s missing" % log)
        else:
            h = hashlib.sha256()
            with open(lp, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            if not (isinstance(d["log_sha256"], str) and d["log_sha256"].lower() == h.hexdigest()):
                probs.append("log_sha256 does not match %s" % log)
    return ["evidence %s: %s" % (rel, p) for p in probs]


def _command_evidence(root, pipe, c, fmt, st):
    """Reads the evidence; never runs c['command']."""
    probs = evidence_problems(root, c, st)
    if probs:
        return False, "; ".join(probs)
    with open(os.path.join(root, *c["evidence"].split("/")), "rb") as f:
        d = json.loads(f.read().decode("utf-8"))
    exp = c.get("expect")
    if not isinstance(exp, dict) or not exp:
        return False, "expect must be a non-empty object"
    known = fmt.get("expect_keys") if isinstance(fmt.get("expect_keys"), dict) else {}
    fails = []
    for k, v in exp.items():
        if known and k not in known:
            fails.append("expect key %s is unknown" % k)
        elif k == "min_passed":
            if not (isinstance(d.get("passed"), int) and d.get("passed") >= v):
                fails.append("passed %s < %s" % (d.get("passed", "missing"), v))
        elif k not in d:
            fails.append("%s missing in the evidence" % k)
        elif d[k] != v or type(d[k]) is not type(v):
            fails.append("%s is %r, expected %r" % (k, d[k], v))
    if fails:
        return False, "evidence %s: %s" % (c["evidence"], "; ".join(fails))
    return True, "evidence %s ok (%s)" % (c["evidence"], ", ".join("%s=%s" % (k, d.get(k if k != "min_passed" else "passed")) for k in exp))


def milestone_problems(root, pipe, stage, st=None):
    """A stage of milestone N opens only when the entry criteria of N and every exit criterion of the milestone before
    N are met (milestone_rule). scenario_gate criteria are the scenario-first gate, reported once by stage_gate."""
    ms = milestones(pipe)
    m = stage_milestone(pipe, stage, ms) if ms else None
    if not m:
        return []
    ctx = _ctx(root, pipe, st)
    probs = []
    for c in m["entry_criteria"]:
        if c.get("type") != "scenario_gate":
            ok, why = criterion_state(root, pipe, m, c, ctx)
            if not ok:
                probs.append({"reason": "milestone_entry", "detail": "%s entry %s: %s" % (m["id"], c["id"], why)})
    prev = [x for x in ms if x["order"] < m["order"]]
    if prev:
        p = prev[-1]
        open_ = [(c["id"], why) for c in p["exit_criteria"] if c.get("type") != "scenario_gate"
                 for ok, why in [criterion_state(root, pipe, p, c, ctx)] if not ok]
        if open_ and not any(x["reason"] == "milestone_entry" and ("milestone %s open" % p["id"]) in x["detail"] for x in probs):
            probs.append({"reason": "milestone_exit", "detail": "milestone %s not finished, %s cannot start: %s" % (
                p["id"], m["id"], "; ".join("%s %s" % x for x in open_[:6]) + (" ..." if len(open_) > 6 else ""))})
    return probs


def _find_criterion(ms, crit_id):
    for m in ms:
        for c in m["exit_criteria"] + m["entry_criteria"]:
            if c["id"] == crit_id:
                return m, c
    return None, None


def _log_append(root, rec):
    fp = os.path.join(root, APPROVAL_LOG)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "a", encoding=ENC, newline="\n") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def approve_criterion(root, crit_id, who, note=""):
    """(rc, message): the next approver of an exit_review criterion's approval_chain records the approval (in order,
    department lead first). The record file must exist. The author's own sign-off is `signoff`, never a chain step."""
    pipe = load_pipeline(root)
    ms = milestones(pipe)
    m, c = _find_criterion(ms, crit_id)
    if not c:
        return 2, "unknown criterion %r" % crit_id
    if c.get("type") != "exit_review":
        return 1, "criterion %s is %s, not exit_review: it is met by evidence, not by an approval" % (crit_id, c.get("type"))
    st = scenario_status(root, pipe)
    if not st["approved"]:
        return 1, explain_scenario_first(st)
    if not c.get("record") or not os.path.isfile(os.path.join(root, c["record"])):
        return 1, "write the review record %s first" % (c.get("record") or "(none in the design data)")
    chain = criterion_chain(root, pipe, c)
    if not chain:
        return 1, "criterion %s has no approval_chain (design gap)" % crit_id
    got = [r.get("by") for r in approvals_log(root) if r.get("criterion") == crit_id and r.get("kind") == "approve"
           and r.get("scenario_version") == st["version"]]
    if got == chain[:len(got)] and len(got) >= len(chain):
        return 0, "criterion %s already approved by %s" % (crit_id, " -> ".join(chain))
    nxt = chain[len(got)] if got == chain[:len(got)] else chain[0]
    if who != nxt:
        return 1, "criterion %s: next approval is %s (chain %s), not %s" % (crit_id, nxt, " -> ".join(chain), who)
    _log_append(root, {"kind": "approve", "milestone": m["id"], "criterion": crit_id, "by": who, "step": len(got) + 1,
                       "of": len(chain), "record": c["record"], "scenario_version": st["version"], "at": utcnow().isoformat(), "note": note})
    return 0, "approved %s (%d/%d) by %s" % (crit_id, len(got) + 1, len(chain), who)


def skip_criterion(root, crit_id, who, note=""):
    """An optional stage_done criterion skipped by a producer record."""
    pipe = load_pipeline(root)
    m, c = _find_criterion(milestones(pipe), crit_id)
    if not c:
        return 2, "unknown criterion %r" % crit_id
    if c.get("type") != "stage_done" or not c.get("optional"):
        return 1, "only an optional stage_done criterion can be skipped (%s is %s%s)" % (crit_id, c.get("type"), "" if c.get("optional") else ", required")
    if who != "producer":
        return 1, "only the producer records a skip"
    st = scenario_status(root, pipe)
    _log_append(root, {"kind": "skip", "milestone": m["id"], "criterion": crit_id, "by": who, "scenario_version": st["version"],
                       "at": utcnow().isoformat(), "note": note})
    return 0, "skipped %s (producer record)" % crit_id


def signoff_milestone(root, mid, who):
    """The author's sign-off record(s) of milestone mid (author_signoff criteria): written only on the author's command."""
    pipe = load_pipeline(root)
    if who not in authors(pipe) or who in known_agents(root):
        return 1, "only the game author signs a milestone off (%s); agents never do" % ", ".join(authors(pipe))
    m = milestone_by_id(milestones(pipe), mid)
    if not m:
        return 2, "unknown milestone %r" % mid
    crits = [c for c in m["exit_criteria"] if c.get("type") == "author_signoff" and c.get("record")]
    if not crits:
        return 1, "milestone %s has no author_signoff criterion" % mid
    st = scenario_status(root, pipe)
    if not st["approved"]:
        return 1, explain_scenario_first(st)
    ctx = _ctx(root, pipe, st)
    open_ = [c["id"] for c in m["exit_criteria"] if c.get("type") != "author_signoff" and not criterion_state(root, pipe, m, c, ctx)[0]]
    if open_:
        return 1, "milestone %s has open exit criteria: %s" % (mid, ", ".join(open_))
    for c in crits:
        _write(os.path.join(root, c["record"]), json.dumps({"milestone": mid, "criterion": c["id"], "approved_by": who,
                                                            "approved_at": utcnow().isoformat(), "scenario_version": st["version"]},
                                                           indent=2) + "\n")
    return 0, "milestone %s signed off by %s (%s)" % (mid, who, ", ".join(c["record"] for c in crits))


def design_gaps(root, pipe=None):
    """Keys the technical side needs from the design data and does not invent (reported to the design side)."""
    pipe = pipe or load_pipeline(root)
    if not pipe["authoritative"]:
        return []
    gaps = [] if completeness_spec(pipe) else list(_scenario_rules(pipe)["gaps"]) + ["scenario_completeness block"]
    gaps += scenario_completeness(root, pipe)["gaps"] if completeness_spec(pipe) else []
    spec = (pipe.get("raw") or {}).get("enforcement_spec_for_technical_side")
    if isinstance(spec, dict):
        for k in sorted(set(spec) - set(IMPLEMENTED_SPEC)):
            gaps.append("enforcement_spec_for_technical_side.%s is new - not implemented by tools/data_order.py yet" % k)
    ms = milestones(pipe)
    if not ms:
        gaps.append("milestones (id, order, stages, entry_criteria/exit_criteria typed by criterion_types) - milestone gates are inactive")
    else:
        by_type = {}
        for m in ms:
            for c in m["entry_criteria"] + m["exit_criteria"]:
                if c.get("type") not in EVALUABLE:
                    by_type.setdefault(str(c.get("type")), []).append(c["id"])
                elif c.get("type") == "exit_review" and not criterion_chain(root, pipe, c):
                    gaps.append("%s: exit_review without approval_chain" % c["id"])
                elif c.get("type") in FORMAT_TYPES:
                    fmt = criterion_format(pipe, c["type"])
                    if fmt is None:
                        by_type.setdefault(c["type"], []).append(c["id"])
                    else:
                        miss = [k for k in _list(fmt.get("required")) if k not in c]
                        if miss:
                            gaps.append("%s (%s) lacks %s (criterion_formats.%s.required); never met until then" % (
                                c["id"], c["type"], ", ".join(miss), c["type"]))
        need = {t: "criterion_formats.%s in the design data" % t for t in FORMAT_TYPES}
        for t, ids in sorted(by_type.items()):
            gaps.append("criterion type %s needs %s; never met until then: %s" % (t, need.get(t, "a definition in criterion_types"), ", ".join(ids)))
        unmapped = [s["id"] for s in pipe["stages"] if not stage_milestone(pipe, s, ms)]
        if unmapped:
            gaps.append("stages without a milestone: %s" % ", ".join(unmapped[:10]) + (" ..." if len(unmapped) > 10 else ""))
    raw_deps = _norm_list_or_dict((pipe.get("raw") or {}).get("departments"))
    if not raw_deps:
        gaps.append("departments (id, lead, members, approval_chain) - heads now come from production/team/departments.json 'lead'")
    else:
        for d in raw_deps:
            if not _get(d, "head", "lead"):
                gaps.append("departments.%s has no lead" % d["id"])
            if not _get(d, "approval_chain", "approval_path", default=None):
                gaps.append("departments.%s has no approval_chain" % d["id"])
    return gaps
