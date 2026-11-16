#!/usr/bin/env python3
"""Three memory levels for the next session (stdlib only).

Level 1 personal  production/memory/notes/personal/<agent>.jsonl
Level 2 team      production/memory/notes/team/<department>.jsonl
Level 3 project   production/memory/notes/project.jsonl

`team.py briefing <agent>` writes production/memory/briefing/<agent>.md from these
notes plus the journal, handoffs, gaps, hierarchy and live locks. An empty note
store still produces a report. The briefing is regenerated, not a second journal.
It does not invent architecture, files or decisions that are not already on disk.
"""
import datetime as dt
import json
import os
import re

NOTE_KINDS = {
    "personal": ("competence", "task", "decision", "mistake", "experience"),
    "team": ("knowledge", "agreement", "dependency", "handoff"),
    "project": ("state", "architecture", "documentation", "decision", "problem"),
}
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
ENTRY_RE = re.compile(r"^- \[([a-z]+)\] \d{2}:\d{2} (.*)$")
LIMIT = 6


def utcnow():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    try:
        return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except (TypeError, ValueError):
        return None


def load_agents(root):
    fp = os.path.join(root, "production", "team", "hierarchy.json")
    try:
        with open(fp, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError):
        return {}
    agents = doc.get("agents") if isinstance(doc, dict) else None
    return agents if isinstance(agents, dict) else {}


def department_of(agents, agent):
    """Tier 3 shares the lead they report to. Tier 1 and 2 keep their own id."""
    v = agents.get(agent) if isinstance(agents.get(agent), dict) else {}
    reports = v.get("reports_to") or []
    boss = reports[0] if reports else ""
    if v.get("tier") == 3 and boss and boss != "user":
        return boss
    return agent


def department_members(agents, dept):
    out = []
    for name in sorted(agents):
        v = agents.get(name)
        if not isinstance(v, dict):
            continue
        boss = (v.get("reports_to") or [None])[0]
        if name == dept or boss == dept:
            out.append(name)
    return out


def note_path(root, level, key):
    base = os.path.join(root, "production", "memory", "notes")
    if level == "personal":
        return os.path.join(base, "personal", key + ".jsonl")
    if level == "team":
        return os.path.join(base, "team", key + ".jsonl")
    return os.path.join(base, "project.jsonl")


def add_note(root, level, agent, kind, text):
    if level not in NOTE_KINDS:
        raise ValueError("level must be personal, team or project")
    if kind not in NOTE_KINDS[level]:
        raise ValueError("kind %r is not valid for %s (%s)" % (kind, level, ", ".join(NOTE_KINDS[level])))
    if not isinstance(agent, str) or not NAME_RE.match(agent):
        raise ValueError("invalid agent name: %r" % (agent,))
    text = " ".join(str(text or "").split())
    if not text or len(text) > 500:
        raise ValueError("note text must be 1..500 characters")
    agents = load_agents(root)
    if level == "team":
        if agent not in agents:
            raise ValueError("unknown agent %r (team notes need hierarchy.json)" % (agent,))
        key = department_of(agents, agent)
    elif level == "personal":
        key = agent
    else:
        key = "project"
    rec = {"at": iso(utcnow()), "agent": agent, "kind": kind, "text": text}
    fp = note_path(root, level, key)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def read_notes(fp, kind=None, limit=LIMIT):
    if not os.path.isfile(fp):
        return []
    rows = []
    try:
        with open(fp, encoding="utf-8") as f:
            lines = f.readlines()
    except OSError:
        return []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if not isinstance(rec, dict) or not rec.get("text"):
            continue
        if kind and rec.get("kind") != kind:
            continue
        rows.append(rec)
    return rows[-limit:]


def parse_fm(text):
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    out = {}
    for line in text[4:end].splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        out[k.strip()] = v.strip().strip('"')
    return out


def load_docs(root, folder, prefix):
    d = os.path.join(root, "production", folder)
    out = []
    if not os.path.isdir(d):
        return out
    for name in sorted(os.listdir(d)):
        if not name.endswith(".md") or not name.startswith(prefix):
            continue
        try:
            with open(os.path.join(d, name), encoding="utf-8") as f:
                fm = parse_fm(f.read())
        except OSError:
            continue
        fm["_file"] = name
        out.append(fm)
    return out


def recent_entries(root, agents, kinds, days=7, limit=LIMIT):
    """Newest matching journal lines for the named agents. agents is a set or None for any."""
    d = os.path.join(root, "production", "journal")
    if not os.path.isdir(d):
        return []
    today = dt.date.today()
    start = today - dt.timedelta(days=days)
    found = []
    names = sorted(n for n in os.listdir(d) if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.md", n))
    for name in reversed(names):
        day = dt.date.fromisoformat(name[:-3])
        if day < start or day > today:
            continue
        try:
            with open(os.path.join(d, name), encoding="utf-8") as f:
                lines = f.read().splitlines()
        except OSError:
            continue
        section = None
        for line in lines:
            if line.startswith("## "):
                section = line[3:].strip()
                continue
            if agents is not None and section not in agents:
                continue
            m = ENTRY_RE.match(line.strip())
            if m and m.group(1) in kinds and section:
                found.append((name[:-3], section, m.group(1), m.group(2).strip()))
    return found[:limit]


def live_locks(root):
    d = os.path.join(root, "production", "locks")
    now = utcnow()
    out = []
    if not os.path.isdir(d):
        return out
    for name in sorted(os.listdir(d)):
        if not name.endswith(".lock"):
            continue
        try:
            with open(os.path.join(d, name), encoding="utf-8") as f:
                rec = json.load(f)
        except (OSError, ValueError):
            continue
        if not isinstance(rec, dict) or not isinstance(rec.get("owner"), str):
            continue
        exp = parse_iso(rec.get("expires", ""))
        if exp is None or exp <= now:
            continue
        out.append(rec)
    return out


def engine_line(root):
    fp = os.path.join(root, "project.yaml")
    try:
        with open(fp, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return "Brak pliku project.yaml."
    block = re.search(r"(?m)^engine:\n((?:[ \t].*\n)*)", text)
    if not block:
        return "project.yaml nie zawiera bloku engine."
    name = re.search(r'(?m)^[ \t]+name:\s*"?([^"\n#]+?)"?\s*$', block.group(1))
    ver = re.search(r'(?m)^[ \t]+version:\s*"?([^"\n#]+?)"?\s*$', block.group(1))
    if not name and not ver:
        return "project.yaml nie podaje nazwy ani wersji silnika."
    return "Silnik: %s %s (project.yaml)." % (
        (name.group(1).strip() if name else "?"),
        (ver.group(1).strip() if ver else "?"),
    )


def bullets(items, empty):
    if not items:
        return ["- (%s)" % empty]
    return ["- %s" % x for x in items[:LIMIT]]


def _texts(notes, prefix=""):
    return [prefix + n["text"] for n in reversed(notes)]


def render(root, agent):
    agents = load_agents(root)
    me = agents.get(agent) if isinstance(agents.get(agent), dict) else None
    dept = department_of(agents, agent) if me else ""
    members = department_members(agents, dept) if dept else []
    today = dt.date.today().isoformat()
    personal = note_path(root, "personal", agent)
    team_fp = note_path(root, "team", dept) if dept else ""
    project_fp = note_path(root, "project", "project")

    out = [
        "# Raport startu — %s — %s" % (agent, today),
        "",
        "Trzy poziomy pamięci na kolejną sesję. To nie jest historia czatu.",
        "Sprawdź nazwane pliki i stany, zanim na nich polegasz. Brak wpisu oznacza brak zapisu, nie fakt o projekcie.",
        "",
        "## Poziom 1 — pamięć osobista",
        "### Kompetencje",
    ]
    comp = _texts(read_notes(personal, "competence"))
    if me and me.get("domain"):
        comp.append(me["domain"])
    if me and me.get("skills"):
        comp.append("skille: " + ", ".join(me["skills"][:8]))
    if me and me.get("discipline"):
        comp.append("dyscyplina: " + str(me["discipline"]))
    if not me:
        comp.append("brak wpisu w production/team/hierarchy.json")
    out += bullets(comp, "brak kompetencji")
    tasks = _texts(read_notes(personal, "task"))
    for day, _ag, _k, text in recent_entries(root, {agent}, {"next"}):
        tasks.append("%s: %s" % (day, text))
    for fm in load_docs(root, "handoffs", "HO-"):
        if fm.get("to") == agent and fm.get("status") in ("open", "accepted"):
            tasks.append("handoff %s od %s (%s)" % (fm.get("id") or fm.get("_file"), fm.get("from") or "?", fm.get("status")))
    out += ["### Zadania"] + bullets(tasks, "brak zadań")
    decisions = _texts(read_notes(personal, "decision"))
    for day, _ag, _k, text in recent_entries(root, {agent}, {"decision"}):
        decisions.append("%s: %s" % (day, text))
    out += ["### Decyzje"] + bullets(decisions, "brak decyzji")
    mistakes = _texts(read_notes(personal, "mistake"))
    for day, _ag, _k, text in recent_entries(root, {agent}, {"blocker"}):
        mistakes.append("bloker %s: %s" % (day, text))
    out += ["### Błędy i blokery"] + bullets(mistakes, "brak zapisanych błędów")
    exp = _texts(read_notes(personal, "experience"))
    for day, _ag, _k, text in recent_entries(root, {agent}, {"done"}):
        exp.append("z dziennika %s: %s" % (day, text))
    out += ["### Doświadczenie"] + bullets(exp, "brak zapisanych doświadczeń")

    out += ["", "## Poziom 2 — pamięć zespołu (%s)" % (dept or "brak działu")]
    if members:
        out.append("Członkowie: " + ", ".join(members) + ".")
    else:
        out.append("Brak działu: agent nie występuje w hierarchy.json, więc nie ma współdzielonej pamięci zespołu.")
    out += ["### Wiedza działu"] + bullets(_texts(read_notes(team_fp, "knowledge")) if team_fp else [], "brak wiedzy działu")
    agreements = _texts(read_notes(team_fp, "agreement")) if team_fp else []
    out += ["### Ustalenia"] + bullets(agreements, "brak ustaleń")
    deps = _texts(read_notes(team_fp, "dependency")) if team_fp else []
    if me:
        deps.append("raportuje do: " + ", ".join(me.get("reports_to") or ["—"]))
        if me.get("consults"):
            deps.append("konsultuje: " + ", ".join(me["consults"]))
        if me.get("reviewer"):
            deps.append("recenzent: " + str(me["reviewer"]))
    out += ["### Zależności"] + bullets(deps, "brak zależności")
    hands = _texts(read_notes(team_fp, "handoff")) if team_fp else []
    member_set = set(members)
    for fm in load_docs(root, "handoffs", "HO-"):
        if fm.get("status") not in ("open", "accepted"):
            continue
        if fm.get("from") in member_set or fm.get("to") in member_set:
            hands.append("%s: %s -> %s (%s)" % (fm.get("id") or fm.get("_file"), fm.get("from"), fm.get("to"), fm.get("status")))
    out += ["### Przekazane zadania"] + bullets(hands, "brak przekazanych zadań")

    out += ["", "## Poziom 3 — pamięć centralna projektu", "### Stan"]
    state = [engine_line(root), "Żywe blokady: %d." % len(live_locks(root))]
    if os.path.isfile(os.path.join(root, "PROJECT_TRUTH.md")):
        state.append("Zatwierdzony stan: PROJECT_TRUTH.md")
    state += _texts(read_notes(project_fp, "state"))
    present = [rel for rel in ("project.yaml", "design", "docs") if os.path.exists(os.path.join(root, rel))]
    if present:
        state.append("Jest w repozytorium: " + ", ".join(present) + ".")
    out += bullets(state, "brak stanu")
    arch_notes = _texts(read_notes(project_fp, "architecture"))
    arch_dir = os.path.join(root, "docs", "architecture")
    if os.path.isdir(arch_dir):
        names = sorted(n for n in os.listdir(arch_dir) if not n.startswith("."))[:LIMIT]
        if names:
            arch_notes.append("pliki w docs/architecture: " + ", ".join(names))
        else:
            arch_notes.append("katalog docs/architecture jest pusty")
    else:
        arch_notes.append("brak katalogu docs/architecture")
    out += ["### Architektura"] + bullets(arch_notes, "brak architektury")
    docs_notes = _texts(read_notes(project_fp, "documentation"))
    out += ["### Dokumentacja"] + bullets(docs_notes, "brak dopisanej dokumentacji")
    proj_dec = _texts(read_notes(project_fp, "decision"))
    directors = {n for n, v in agents.items() if isinstance(v, dict) and v.get("tier") == 1}
    for day, who, _k, text in recent_entries(root, directors, {"decision"}):
        proj_dec.append("%s (%s): %s" % (day, who, text))
    out += ["### Decyzje"] + bullets(proj_dec, "brak decyzji projektu")
    problems = _texts(read_notes(project_fp, "problem"))
    for fm in load_docs(root, "gaps", "GAP-"):
        if fm.get("status") in ("open", "assigned"):
            problems.append("luka %s: %s" % (fm.get("id") or fm.get("_file"), fm.get("title") or "bez tytułu"))
    out += ["### Problemy"] + bullets(problems, "brak otwartych problemów")
    out += [
        "",
        "Wczorajszy skrót zespołu (osobny plik, po angielsku): production/memory/previous-day.md.",
        "Blokady to rejestr w production/locks (właściciel, kolejka, rejestr zmian), nie git worktree.",
        "Tablica: `python tools/locks.py board`.",
        "",
    ]
    return "\n".join(out)
