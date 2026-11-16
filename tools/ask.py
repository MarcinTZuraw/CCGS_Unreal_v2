#!/usr/bin/env python3
"""ask.py - question log per section (deterministic, no LLM). Shared format and interface with the Godot edition.

Before asking the user anything, an agent or skill runs `ask`: a question already asked (same text after normalisation)
is not asked again - its answer, or its open status, comes back instead.

  ask     --section S --question "..." --by AGENT --why "..."   record a new open question, or return the existing one
  answer  <ID> --answer "..." [--replace]                       record the answer (status -> answered)
  list    [--open] [--section S]                                questions, newest last
  find    <text> [--section S]                                  questions whose question or answer contains every word of <text>
  sections                                                      the sections and the project paths each one covers

Global: --root DIR and --json are accepted before or after the sub-command.
--json prints ONE object {"ok": bool, "code": int, "message": str, "data": {...}} (ok is true only for code 0), as step.py.
Exit codes (shared with the other CCGS tools): 0 = ok; 1 = refused (already answered with another text, without --replace);
2 = bad argument or data (unknown section/ID, empty field, damaged question file; nothing changed); 3 = not ready (question
file busy).

Storage: production/questions/<section>.md, one entry per question:

    ## Q-<SECTION>-<NNN>
    - id: Q-<SECTION>-<NNN>
    - section: <section>
    - question: <one line>
    - asked_by: <agent or user>
    - why: <one line: what is blocked without the answer>
    - status: open | answered
    - answer: <one line, empty while open>
    - date: <YYYY-MM-DD the question was asked>

Values are single lines (line breaks become spaces). Writes take the kit's file mutex on production/questions/.lock
(tools/team.py mutex) and replace the file atomically (tools/team.py wr). Edit the files only through this script.
Stdlib only, Python >= 3.8.
"""
import argparse
import datetime
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import team as T  # noqa: E402  (mutex + atomic write; the Godot edition uses ccgs_io)

# Same section names as the Godot edition; the paths are this kit's own structure (the `owns` paths in
# production/team/hierarchy.json). The longest matching pattern names the section; `*` matches one path segment part.
SECTIONS = {
    "design": ("design/gdd/", "design/levels/", "design/balance/", "design/analytics/", "design/live-ops/", "design/registry/", "Content/Maps/", "design/"),
    "narrative": ("design/narrative/", "design/localization/", "Content/Localization/"),
    "art": ("design/art/", "SourceArt/", "Content/Materials/", "Content/VFX/"),
    "audio": ("design/audio/", "Content/Audio/"),
    "ux": ("design/ux/", "Content/UI/", "Source/*/UI/"),
    "architecture": ("docs/architecture/", "docs/engine-reference/", "docs/standards/"),
    "code": ("Source/", "Plugins/", "Config/", "Content/Blueprints/", "prototypes/", "tools/"),
    "qa": ("tests/", "production/qa/", "Source/*/Private/Tests/"),
    "release": ("production/releases/", ".github/"),
    "team": ("production/team/", "production/handoffs/", "production/locks/"),
    "production": ("production/",),
}
FIELDS = ("id", "section", "question", "asked_by", "why", "status", "answer", "date")
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
LOCK_TIMEOUT = float(os.environ.get("CCGS_ASK_LOCK_WAIT") or 30)


class Fail(Exception):
    def __init__(self, msg, code=2, reason="bad_argument_or_data"):
        super().__init__(msg)
        self.msg, self.code, self.reason = msg, code, reason


def one_line(s):
    return " ".join((s or "").split())


def norm(s):
    """Text used for duplicate detection: lower case, no diacritics, no punctuation, single spaces."""
    s = one_line(s).lower().replace("ł", "l")
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^\w\s]", " ", s).split())


def section_for_path(path):
    p = path.replace("\\", "/").lstrip("./")
    best = None
    for sec, prefixes in SECTIONS.items():
        for x in prefixes:
            rx = "".join("[^/]*" if c == "*" else re.escape(c) for c in x)
            if re.match(rx + ("" if x.endswith("/") else r"\Z"), p) and (best is None or len(x) > len(best[1])):
                best = (sec, x)
    return best[0] if best else None


def qdir(root):
    return os.path.join(root, "production", "questions")


def qfile(root, sec):
    return os.path.join(qdir(root), sec + ".md")


def header(sec):
    return ("# Questions: %s\n\n"
            "Pytania i odpowiedzi tej sekcji. Zapis wyłącznie przez `python tools/ask.py` (format: tools/ask.py --help).\n" % sec)


def parse(root, sec):
    fp = qfile(root, sec)
    if not os.path.exists(fp):
        return []
    with open(fp, "rb") as f:  # strict UTF-8 (a damaged file is exit 2/3, not silently replaced)
        raw = f.read()
    txt = raw.decode("utf-8")
    out = []
    for block in re.split(r"(?m)^## ", txt)[1:]:
        lines = block.splitlines()
        e = {}
        for ln in lines[1:]:
            m = re.match(r"^- (\w+): ?(.*)$", ln)
            if m and m.group(1) in FIELDS:
                e[m.group(1)] = m.group(2).strip()
        missing = [k for k in FIELDS if k not in e]
        if missing or e["id"] != lines[0].strip() or e["section"] != sec or e["status"] not in ("open", "answered"):
            raise Fail("production/questions/%s.md: entry %s is damaged (missing or wrong: %s)" % (sec, lines[0].strip(), ", ".join(missing) or "id/section/status"))
        out.append(e)
    return out


def render(sec, entries):
    parts = [header(sec)]
    for e in entries:
        parts.append("\n## %s\n" % e["id"] + "".join("- %s: %s\n" % (k, e[k]) for k in FIELDS))
    return "".join(parts)


def all_entries(root, only=None):
    res = []
    for sec in SECTIONS:
        if only and sec != only:
            continue
        res.extend(parse(root, sec))
    return res


def next_id(sec, entries):
    n = max([int(e["id"].rsplit("-", 1)[1]) for e in entries if re.match(r"^Q-[A-Z]+-\d+$", e["id"])] + [0])
    return "Q-%s-%03d" % (sec.upper(), n + 1)



class guard:
    """Lock context that turns a lock timeout into exit 3."""
    def __init__(self, root):
        self.cm = T.mutex(os.path.join(qdir(root), ".lock"), wait=LOCK_TIMEOUT)

    def __enter__(self):
        try:
            return self.cm.__enter__()
        except TimeoutError:
            raise Fail("question files are busy (another ask.py holds the lock)", 3, "busy") from None

    def __exit__(self, *exc):
        return self.cm.__exit__(*exc)


def need(value, name):
    v = one_line(value)
    if not v:
        raise Fail("--%s is required and must not be empty" % name.replace("_", "-"))
    return v


def check_section(sec):
    if sec not in SECTIONS:
        raise Fail("unknown section %r (allowed: %s)" % (sec, ", ".join(SECTIONS)))
    return sec


def cmd_ask(a, root):
    sec = check_section(a.section)
    q = need(a.question, "question")
    who = need(a.by, "by")
    why = need(a.why, "why")
    if not NAME_RE.match(who):
        raise Fail("--by %r is not an agent name" % who)
    key = norm(q)
    if not key:
        raise Fail("--question has no words")
    with guard(root):
        for e in all_entries(root):
            if norm(e["question"]) == key:
                if e["status"] == "answered":
                    return 0, "already answered (%s): %s" % (e["id"], e["answer"]), {"duplicate": True, "entry": e}
                return 0, "already asked, still open (%s): wait for the answer, do not ask again" % e["id"], {"duplicate": True, "entry": e}
        entries = parse(root, sec)
        e = {"id": next_id(sec, entries), "section": sec, "question": q, "asked_by": who, "why": why,
             "status": "open", "answer": "", "date": datetime.date.today().isoformat()}
        entries.append(e)
        os.makedirs(qdir(root), exist_ok=True)
        T.wr(qfile(root, sec), render(sec, entries))
    return 0, "asked %s (open): put the question to the user and record the answer with: python tools/ask.py answer %s --answer \"...\"" % (e["id"], e["id"]), {"duplicate": False, "entry": e}


def cmd_answer(a, root):
    m = re.match(r"^Q-([A-Z]+)-\d+$", a.id or "")
    if not m or m.group(1).lower() not in SECTIONS:
        raise Fail("%r is not a question ID (Q-<SECTION>-<NNN>)" % a.id)
    sec = m.group(1).lower()
    ans = need(a.answer, "answer")
    with guard(root):
        entries = parse(root, sec)
        e = next((x for x in entries if x["id"] == a.id), None)
        if e is None:
            raise Fail("no question %s in production/questions/%s.md" % (a.id, sec))
        if e["status"] == "answered" and e["answer"] != ans and not a.replace:
            raise Fail("%s is already answered (%s); pass --replace to change the answer" % (a.id, e["answer"]), 1, "already_answered")
        e["answer"], e["status"] = ans, "answered"
        T.wr(qfile(root, sec), render(sec, entries))
    return 0, "answered %s" % a.id, {"entry": e}


def cmd_list(a, root):
    if a.section:
        check_section(a.section)
    es = [e for e in all_entries(root, a.section) if not a.open or e["status"] == "open"]
    return 0, "%d question(s)%s" % (len(es), " open" if a.open else ""), {"entries": es}


def cmd_find(a, root):
    if a.section:
        check_section(a.section)
    words = norm(a.text).split()
    if not words:
        raise Fail("find needs some text")
    es = [e for e in all_entries(root, a.section) if all(w in norm(e["question"] + " " + e["answer"]).split() for w in words)]
    return 0, "%d match(es)" % len(es), {"entries": es}


def cmd_sections(a, root):
    return 0, "%d sections" % len(SECTIONS), {"sections": {k: list(v) for k, v in SECTIONS.items()}}


def parser():
    ap = argparse.ArgumentParser(prog="ask.py", description="question log per section", add_help=True)
    ap.add_argument("--root")
    ap.add_argument("--json", action="store_true")
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("ask")
    p.add_argument("--section", required=True)
    p.add_argument("--question", required=True)
    p.add_argument("--by", "--agent", dest="by", required=True)
    p.add_argument("--why", required=True)
    p.set_defaults(fn=cmd_ask)
    p = sp.add_parser("answer")
    p.add_argument("id")
    p.add_argument("--answer", required=True)
    p.add_argument("--replace", action="store_true")
    p.set_defaults(fn=cmd_answer)
    p = sp.add_parser("list")
    p.add_argument("--open", action="store_true")
    p.add_argument("--section")
    p.set_defaults(fn=cmd_list)
    p = sp.add_parser("find")
    p.add_argument("text")
    p.add_argument("--section")
    p.set_defaults(fn=cmd_find)
    p = sp.add_parser("sections")
    p.set_defaults(fn=cmd_sections)
    for s in sp.choices.values():
        s.add_argument("--root", dest="root2")
        s.add_argument("--json", dest="json2", action="store_true")
    return ap



def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001
            pass
    argv = list(sys.argv[1:] if argv is None else argv)
    js = "--json" in argv
    try:
        try:
            a = parser().parse_args(argv)
        except SystemExit as e:
            if e.code in (0, None):
                return 0
            raise Fail("bad arguments (see --help)") from None
        js = a.json or a.json2
        root = os.path.abspath(a.root2 or a.root or os.environ.get("CLAUDE_PROJECT_DIR") or os.path.dirname(HERE))
        if not os.path.isdir(root):
            raise Fail("root %s is not a directory" % root)
        code, msg, data = a.fn(a, root)
    except Fail as e:
        code, msg, data = e.code, "ERROR: %s" % e.msg, {"reason": e.reason}
    except (OSError, UnicodeDecodeError) as e:
        code, msg, data = 3, "ERROR: cannot read or write production/questions: %s" % e, {"reason": "io_error"}
    if js:
        print(json.dumps({"ok": code == 0, "code": code, "message": msg, "data": data}, ensure_ascii=False, sort_keys=True))
    else:
        print(msg, file=sys.stdout if code == 0 else sys.stderr)
        for e in data.get("entries", []):
            print("  %s [%s] %s%s" % (e["id"], e["status"], e["question"], (" -> " + e["answer"]) if e["answer"] else ""))
    return code


if __name__ == "__main__":
    sys.exit(main())
