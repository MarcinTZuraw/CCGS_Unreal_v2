#!/usr/bin/env python3
"""team.py - helper for the team system (stdlib only). See docs/TEAM-SYSTEM-SPEC.md.

  workspaces [--refresh]                 create production/team/<agent>/ for every agent (never overwrites)
  journal <agent> "<text>" [--kind K]    append an entry to today's journal section of <agent> (unknown agent => exit 2)
  index                                  rebuild production/journal/_INDEX.md
  memory [--date YYYY-MM-DD]             build production/memory/previous-day.md from the last journal before date
  briefing <agent>                       write production/memory/briefing/<agent>.md (personal, team, project)
  note <personal|team|project> --agent A --kind K --text T
  msg --from A --to B[,C|@reports|@leads|@directors|@all] --subject S [--body T | stdin]
  inbox <agent> [--mark-read]            list (and archive) unread messages
  handoff new|list|set|check ...         full task handoffs (production/handoffs/); set accepted|done|rejected needs complete sections + --by <receiver>
  review  new|list|set|who|check ...     peer-supervision records (production/reviews/); set needs complete Findings/Verdict + --by <reviewer>
  gap     add|list|set|propose ...       missing-data log (production/gaps/); set filled needs --source
  task    new|list|accept|finish         owner, reviewer, acceptance, depends_on
  truth   check|approve                  PROJECT_TRUTH.md against production/truth/approval.json
  comply  <agent> <path>                 exit 1 when department rules forbid the write
  wugiel  report                         scenario, defect, exactly four proposals, to the directorate
  status                                 one-screen team dashboard
  validate                               check hierarchy.json (one reports-to, no cycles, valid reviewers/skills, optional 'tools') and, when present, departments.json
  brief [--refresh]                      short banner for session start (used by the SessionStart hook)
  boundary check <agent> <path>          exit 1 when a responsibility rule forbids the write or still needs agreement
  boundary request --from A --with B --path P --task T --summary S
  boundary grant|refuse <AG-id> --by B   audio-director decides an NPC audio agreement
  boundary impacts                       project-wide effect board for technical-director
  owner who <path> | check <agent> <path> | brief <agent> | list | reconcile [--apply --by <author|owner>] | hook
                                         data ownership from .claude/docs/scenario/scenario-pipeline.yaml (tools/data_order.py)
  stage list | check <id> [--agent A]    stage order of the author's scenario; check exits 1 while the gate is closed
  stage gaps                             design keys still missing for the gates (milestones, departments, completeness)
  milestone list | check [id] | approve <criterion> --by <agent> | skip <criterion> --by producer | signoff <milestone> --by <author>
                                         milestone entry/exit criteria; exit reviews follow the department approval_chain in order
  scenario status | check | approve --by <author> [--changed-ids ids|whole] [--proposals SP-..] | stamp <file>... [--ids ..] [--version SV-..]
           | stale [--strict]            only the author approves; stale lists outputs and handoffs made before a change that touches them
  handoff new ... --stage <id> [--scenario-ids ..] [--artifacts ..]
                                         a stage handoff: writes Stage, Scenario version, Scenario ids, Artifacts under Context
"""
import argparse
import contextlib
import datetime as dt
import json
import os
import re
import sys
import time
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locks as L  # noqa: E402
import boundaries as B  # noqa: E402
import memory_levels as M  # noqa: E402
import governance as G  # noqa: E402
try:
    import data_order as D  # noqa: E402
except ImportError:  # a kit copied without tools/data_order.py (older init lists): see data_order_missing()
    D = None


def data_order_missing(root):
    """Refusal text when tools/data_order.py is absent but the scenario pipeline exists (fail closed); None otherwise."""
    if D is not None:
        return None
    f = os.environ.get("CCGS_PIPELINE_FILE") or os.path.join(root, ".claude", "docs", "scenario", "scenario-pipeline.yaml")
    if os.path.isfile(f):
        return "REFUSED [OWNERSHIP pipeline-unreadable]: %s exists but tools/data_order.py is missing - restore it (python tools/team-init.py)" % f
    return None

KINDS = ("done", "decision", "blocker", "next", "note", "handoff", "review", "gap")
ENC = "utf-8"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
TOOL_CATEGORIES = ("modeling", "texturing", "animation", "audio", "music", "vfx", "ui-art", "concept-art", "video", "version-control", "other")  # keep in sync with toolchain.py (spec 17)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def check_name(n, what="agent name"):
    if not isinstance(n, str) or not NAME_RE.match(n):
        raise ValueError("invalid %s: %r (allowed: ^[a-z0-9][a-z0-9-]{0,63}$ - lowercase letters, digits, hyphen)" % (what, n))
    return n


def check_date(d):
    if not DATE_RE.match(d or ""):
        raise ValueError("invalid date %r (use YYYY-MM-DD)" % d)
    try:
        dt.date.fromisoformat(d)
    except ValueError:
        raise ValueError("invalid date %r" % d)
    return d


def one_line(x):
    return " ".join(str(x).split())


MUTEX_WAIT = float(os.environ.get("CCGS_MUTEX_WAIT") or 30.0)     # seconds to wait for a busy guard file
MUTEX_STALE = float(os.environ.get("CCGS_MUTEX_STALE") or 300.0)  # a guard older than this is stale even if its pid looks alive


def _pid_alive(pid):
    """True/False if we can tell, None if unknown. Never signals the process (os.kill on Windows would terminate it)."""
    if not isinstance(pid, int) or pid <= 0:
        return None
    if os.name == "nt":
        try:
            import ctypes
            k32 = ctypes.windll.kernel32
            h = k32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
            if not h:
                return k32.GetLastError() == 5 or False  # ERROR_ACCESS_DENIED -> exists
            try:
                code = ctypes.c_ulong()
                if not k32.GetExitCodeProcess(h, ctypes.byref(code)):
                    return None
                return code.value == 259  # STILL_ACTIVE
            finally:
                k32.CloseHandle(h)
        except (OSError, AttributeError, ImportError):
            return None
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return None


def _host():
    return os.environ.get("COMPUTERNAME") or os.environ.get("HOSTNAME") or (os.uname().nodename if hasattr(os, "uname") else "?")


def _read_guard(g):
    """(info dict or {}, age seconds) of a guard file; None if it does not exist / cannot be read right now."""
    try:
        age = time.time() - os.path.getmtime(g)
        with open(g, "r", encoding=ENC) as f:
            raw = f.read()
    except OSError:
        return None
    try:
        d = json.loads(raw) if raw.strip() else {}
    except ValueError:
        d = {}
    return (d if isinstance(d, dict) else {}), age


def _is_stale(info, age):
    if age > MUTEX_STALE:
        return True
    if info.get("host") == _host() and _pid_alive(info.get("pid")) is False and age > 1.0:
        return True  # owner process on this machine is gone (1 s grace: the owner may still be writing its record)
    return False


def _try_steal(g, info):
    """Break a stale guard safely: serialise stealers with an O_EXCL '.steal' file, re-check, then rename the
    guard away (atomic) and verify the renamed record is the stale one we judged. Returns True if g was freed."""
    sg = g + ".steal"
    try:
        os.close(os.open(sg, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except (FileExistsError, PermissionError):
        try:
            if time.time() - os.path.getmtime(sg) > 10:
                L.safe_remove(sg)  # a stealer died mid-steal
        except OSError:
            pass
        return False
    try:
        cur = _read_guard(g)
        if cur is None:
            return True
        if cur[0].get("token") != info.get("token") or not _is_stale(*cur):
            return False
        moved = "%s.stale-%s" % (g, uuid.uuid4().hex)
        try:
            os.rename(g, moved)
        except FileNotFoundError:
            return True
        except PermissionError:
            return False
        got = _read_guard(moved)
        if got is not None and got[0].get("token") != info.get("token"):
            try:  # raced with a fresh owner: give its guard back
                os.rename(moved, g)
                return False
            except OSError:
                pass
        L.safe_remove(moved)
        return True
    finally:
        L.safe_remove(sg)


@contextlib.contextmanager
def mutex(fp, wait=None):
    """Cross-process mutex for read-modify-write files.

    O_EXCL guard file '<fp>.lck' holding {pid, host, token, t}. A guard is stale only if its owner pid on this host is
    dead, or it is older than CCGS_MUTEX_STALE (default 300 s). Stale guards are broken via _try_steal (serialised,
    re-verified, atomic rename). We wait up to `wait` s (default CCGS_MUTEX_WAIT, 30 s) and then raise TimeoutError.
    On release the guard is removed only if it still carries our token."""
    g = fp + ".lck"
    os.makedirs(os.path.dirname(g), exist_ok=True)
    wait = MUTEX_WAIT if wait is None else float(wait)
    token = uuid.uuid4().hex
    end = time.time() + wait
    while True:
        try:
            fd = os.open(g, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except (FileExistsError, PermissionError):
            # Windows: O_EXCL create on a .lck that is delete-pending raises PermissionError (EACCES), not FileExistsError -> retry
            cur = _read_guard(g)
            if cur is not None and _is_stale(*cur) and _try_steal(g, cur[0]):
                continue
            if time.time() > end:
                who = cur[0] if cur else {}
                raise TimeoutError("timeout after %.0f s waiting for %s (held by pid %s on %s; if no such process runs, "
                                   "remove the file by hand or raise CCGS_MUTEX_WAIT)" % (wait, g, who.get("pid", "?"), who.get("host", "?")))
            time.sleep(0.02 + (uuid.uuid4().int % 30) / 1000.0)
            continue
        with os.fdopen(fd, "w", encoding=ENC) as f:
            f.write(json.dumps({"pid": os.getpid(), "host": _host(), "token": token, "t": time.time()}))
            f.flush()
            os.fsync(f.fileno())
        break
    try:
        yield
    finally:
        cur = _read_guard(g)
        if cur is not None and cur[0].get("token") == token:  # only our own guard (an unreadable/foreign one is not ours)
            L.safe_remove(g)


def wr_new(fp, text):
    """Create fp exclusively; on a name clash append -2, -3 ... Returns the path used."""
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    base, ext = os.path.splitext(fp)
    for k in range(1, 1000):
        cand = fp if k == 1 else "%s-%d%s" % (base, k, ext)
        try:
            fd = os.open(cand, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            continue
        with os.fdopen(fd, "w", encoding=ENC, newline="\n") as f:
            f.write(text)
        return cand
    raise OSError("cannot allocate a file name near %s" % fp)


def P(root, *parts):
    return os.path.join(root, *parts)


def today():
    return dt.date.today().isoformat()


def now_hm():
    return dt.datetime.now().strftime("%H:%M")


def now_stamp():
    return dt.datetime.now().strftime("%Y%m%d-%H%M%S")


def slug(s, n=40):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:n] or "x"


def rd(fp, retries=100, retry_sleep=0.02):
    """Read text; on Windows a file being replaced by a concurrent os.replace briefly raises PermissionError: retry."""
    for i in range(retries):
        try:
            with open(fp, "r", encoding=ENC, errors="replace") as f:
                return f.read()
        except PermissionError:
            if i == retries - 1:
                raise
            time.sleep(retry_sleep)


def wr(fp, text, retries=100, retry_sleep=0.05):
    """Atomic write: temp file in the same dir, flush+fsync, then os.replace (retried on PermissionError, as toolchain.save)."""
    d = os.path.dirname(fp)
    os.makedirs(d, exist_ok=True)
    tmp = "%s.%d.%s.tmp" % (fp, os.getpid(), uuid.uuid4().hex[:8])
    try:
        with open(tmp, "w", encoding=ENC, newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        for i in range(retries):
            try:
                os.replace(tmp, fp)
                return
            except PermissionError:  # Windows: target briefly open by a reader / AV scanner
                if i == retries - 1:
                    raise
                time.sleep(retry_sleep)
    finally:
        if os.path.exists(tmp):
            L.safe_remove(tmp)


def parse_fm(text):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n?(.*)\Z", text, re.S)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"')
    return fm, m.group(2)


def fm_text(fields):
    return "---\n" + "".join("%s: %s\n" % (k, one_line(v)) for k, v in fields.items()) + "---\n"


def set_field(fp, key, val):
    with mutex(fp):
        _set_field(fp, key, val)


def _set_field(fp, key, val):
    text = rd(fp)
    m = re.match(r"(---\r?\n)(.*?)(\r?\n---)", text, re.S)
    if not m:
        raise ValueError("no front matter in %s" % fp)
    val = one_line(val)
    block = m.group(2)
    if re.search(r"(?m)^%s:" % re.escape(key), block):
        block = re.sub(r"(?m)^%s:.*$" % re.escape(key), lambda _m: "%s: %s" % (key, val), block, count=1)  # no backslash expansion
    else:
        block += "\n%s: %s" % (key, val)
    wr(fp, m.group(1) + block + m.group(3) + text[m.end():])


# ---------------------------------------------------------------- hierarchy
def load_h(root):
    fp = P(root, "production", "team", "hierarchy.json")
    if os.path.isfile(fp):
        try:
            return json.loads(rd(fp).lstrip("\ufeff"))
        except ValueError as e:
            print("WARNING: production/team/hierarchy.json is not valid JSON (%s); hierarchy inferred" % e, file=sys.stderr)
    return {"agents": {}}


def agent_names(root):
    d = P(root, ".claude", "agents")
    names = sorted(f[:-3] for f in os.listdir(d) if f.endswith(".md")) if os.path.isdir(d) else []
    if names:
        return names
    h = load_h(root)
    return sorted(n for n, v in h.get("agents", {}).items() if not v.get("engine") or v.get("engine") == h.get("engine"))


def agent_desc(root, name):
    fp = P(root, ".claude", "agents", name + ".md")
    if os.path.isfile(fp):
        fm, _ = parse_fm(rd(fp))
        return fm.get("description", "")
    return ""


def infer(name, known):
    n = name.lower()
    tier1 = [a for a in ("producer", "technical-director", "creative-director") if a in known]
    rep = None
    rules = (("lead-programmer", ("programmer", "engine", "devops", "tools", "network", "specialist", "engineer")),
             ("art-director", ("artist", "art", "vfx", "shader")),
             ("audio-director", ("sound", "audio", "music")),
             ("narrative-director", ("writer", "narrative", "lore", "world")),
             ("game-designer", ("design", "economy", "level")),
             ("qa-lead", ("qa", "test")))
    for boss, keys in rules:
        if boss in known and any(k in n for k in keys):
            rep = boss
            break
    rep = rep or ("producer" if "producer" in known else (tier1[0] if tier1 else "user"))
    return {"tier": 3, "reports_to": [rep], "consults": [], "reviewer": rep, "peer_reviewer": rep, "inferred": True,
            "domain": "", "owns": [], "skills": ["day-start", "day-end", "handoff", "lock-status"]}


def resolved(root):
    h = load_h(root).get("agents", {})
    out = {}
    names = agent_names(root)
    for n in names:
        out[n] = dict(h.get(n) or infer(n, set(names) | set(h)))
        out[n].setdefault("consults", [])
        out[n]["reports_to"] = list(out[n].get("reports_to") or ["producer"])[:1]
    for n, v in out.items():
        v["directs"] = sorted(k for k, w in out.items() if n in w["reports_to"])
    return out


def cmd_workspaces(a):
    root = L.find_root(a.root)
    R = resolved(root)
    made = 0
    for n, v in R.items():
        base = P(root, "production", "team", n)
        for sub in ("inbox", "outbox"):
            os.makedirs(P(base, sub), exist_ok=True)
            gk = P(base, sub, ".gitkeep")
            if not os.path.exists(gk):
                wr(gk, "")
        if not os.path.exists(P(base, "notes.md")):
            wr(P(base, "notes.md"), "# Notes - %s\n\nPrivate working notes. Record methods, not temporary states (see .claude/rules/agent-memory.md).\n" % n)
        rp = P(base, "README.md")
        if a.refresh or not os.path.exists(rp):
            wr(rp, readme(root, n, v, R))
            made += 1
        if v.get("inferred"):
            gap_add(root, "hierarchy", "producer", "team-init", "Hierarchy for agent %s was inferred" % n,
                    "Confirm reports_to/reviewer/peer in production/team/hierarchy.json", quiet=True, dedupe=True)
    wr(P(root, "production", "team", "_HIERARCHY.md"), hierarchy_md(R))
    print("workspaces: %d agents, %d README written" % (len(R), made))
    return 0


def readme(root, n, v, R):
    desc = agent_desc(root, n)
    tier = {1: "Tier 1 - Director", 2: "Tier 2 - Department lead", 3: "Tier 3 - Specialist"}.get(v["tier"], "Tier ?")
    directs = ", ".join("`%s`" % d for d in v["directs"]) or "none"
    esc = " -> ".join("`%s`" % r for r in v["reports_to"] + v.get("consults", [])[:0]) + (" (unresolved: technical conflicts -> `technical-director`, design conflicts -> `creative-director`)" if v["tier"] > 1 else "")
    owns_list = v["owns"]
    with contextlib.suppress(Exception):  # the scenario pipeline is the source for game data paths when it exists
        pipe = D.load_pipeline(root) if D else {"authoritative": False}
        if pipe["authoritative"] and not pipe["errors"]:
            owns_list = D.owned_patterns(pipe, n) or owns_list
    owns = "\n".join("- `%s`" % o for o in owns_list) or "- (not defined - add via /gap-fill)"
    sk = ", ".join("`/%s`" % s for s in v["skills"])
    bound = B.readme_lines(root, n).rstrip("\n")
    bound = ("\n" + bound) if bound else ""
    return f"""# {n}

**{tier}** | agent definition: `.claude/agents/{n}.md`

## Role
{v.get('domain') or desc or '(role not defined - see gap log)'}

## Hierarchy
- Reports to: {', '.join('`%s`' % r for r in v['reports_to'])}
- Also consults: {', '.join('`%s`' % c for c in v.get('consults', [])) or 'none'}
- Direct reports: {directs}
- Reviewed by (sign-off): `{v['reviewer']}`
- Peer reviewer (lateral supervision): `{v['peer_reviewer']}`
- Escalation path: {esc}

## Authority - files this agent owns
{owns}

Editing outside these paths needs an explicit handoff or delegation from the owner
(coordination rule 5). Any file edit needs a lock: `python tools/locks.py acquire <path> --owner {n} --task <id>`.{bound}

## Workspace
- `inbox/` messages addressed to you (read at /day-start; archived to `inbox/read/`)
- `outbox/` copies of messages you sent
- `notes.md` your private working notes

## Daily routine
1. `/day-start` - previous-day memory, inbox, locks, gaps, plan
2. Work under locks; append to the journal: `python tools/team.py journal {n} "..." --kind done`
3. Hand work over with `/handoff`; ask for supervision with `/peer-review`; log missing data with `/gap-fill`
4. `/day-end` - journal, release locks, write previous-day memory

## Skills for this station
{sk}
"""


def hierarchy_md(R):
    lines = ["# Agent hierarchy (generated by `python tools/team.py workspaces --refresh`)", "",
             "Source of truth: `production/team/hierarchy.json`.", ""]

    def walk(n, depth, seen):
        v = R[n]
        lines.append("%s- `%s` (tier %s) - reviewer `%s`, peer `%s`" % ("  " * depth, n, v["tier"], v["reviewer"], v["peer_reviewer"]))
        for d in v["directs"]:
            if d not in seen:
                walk(d, depth + 1, seen | {n})
    roots = [n for n, v in R.items() if all(r not in R for r in v["reports_to"])]
    for r in sorted(roots, key=lambda x: (R[x]["tier"], x)):
        walk(r, 0, set())
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- journal
def journal_path(root, date):
    return P(root, "production", "journal", date + ".md")


def cmd_journal(a):
    root = L.find_root(a.root)
    date = check_date(a.date or today())
    check_name(a.agent)
    if a.agent not in set(agent_names(root)) | {"user"}:
        print("ERROR: unknown agent %r (no .claude/agents/%s.md)" % (a.agent, a.agent), file=sys.stderr)
        return 2
    fp = journal_path(root, date)
    if a.kind not in KINDS:
        print("kind must be one of %s" % ", ".join(KINDS), file=sys.stderr)
        return 2
    with mutex(fp):  # index rebuilt inside the journal lock (lock order: journal -> _INDEX.md, never the reverse)
        append_entry(root, fp, date, a)
        cmd_index(a)
    print("journal %s: - [%s] %s" % (date, a.kind, one_line(a.text)))
    return 0


def append_entry(root, fp, date, a):
    text = rd(fp) if os.path.exists(fp) else "# Work journal - %s\n\n<!-- team-journal v1: one '## <agent>' section per agent; entries '- [kind] HH:MM text' -->\n" % date
    entry = "- [%s] %s %s" % (a.kind, now_hm(), " ".join(a.text.split("\n")))
    head = "## %s" % a.agent
    lines = text.rstrip("\n").split("\n")
    if head in lines:
        i = lines.index(head) + 1
        while i < len(lines) and not lines[i].startswith("## "):
            i += 1
        while i > 0 and lines[i - 1].strip() == "":
            i -= 1
        lines.insert(i, entry)
    else:
        lines += ["", head, entry]
    wr(fp, "\n".join(lines) + "\n")


def sections(text):
    out, cur = {}, None
    for ln in text.splitlines():
        if ln.startswith("## "):
            cur = ln[3:].strip()
            out[cur] = []
        elif cur and ln.startswith("- ["):
            out[cur].append(ln)
    return out


def cmd_index(a):
    root = L.find_root(a.root)
    d = P(root, "production", "journal")
    rows = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d), reverse=True):
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.md", f):
                s = sections(rd(P(d, f)))
                n = sum(len(v) for v in s.values())
                rows.append("| [%s](%s) | %d | %d | %s |" % (f[:-3], f, len(s), n, ", ".join(sorted(s))))
    with mutex(P(d, "_INDEX.md")):
        wr(P(d, "_INDEX.md"), "# Journal index\n\nAuto-maintained by `tools/team.py index`. Newest first.\n\n| Date | Agents | Entries | Agents active |\n|------|--------|---------|---------------|\n" + "\n".join(rows) + "\n")
    return 0


# ---------------------------------------------------------------- memory
def list_docs(d, prefix=None):
    if not os.path.isdir(d):
        return []
    out = []
    for f in sorted(os.listdir(d)):
        if f.endswith(".md") and not f.startswith("_") and (not prefix or f.startswith(prefix)):
            fm, body = parse_fm(rd(P(d, f)))
            out.append((f, fm, body))
    return out


def open_items(root):
    ho = [(f, fm) for f, fm, _ in list_docs(P(root, "production", "handoffs"), "HO-") if fm.get("status") in ("open", "accepted")]
    gp = [(f, fm) for f, fm, _ in list_docs(P(root, "production", "gaps"), "GAP-") if fm.get("status") in ("open", "assigned")]
    rv = [(f, fm) for f, fm, _ in list_docs(P(root, "production", "reviews"), "RV-") if fm.get("status") in ("pending", "changes-requested")]
    return ho, gp, rv


def cmd_memory(a):
    root = L.find_root(a.root)
    date = check_date(a.date or today())
    d = P(root, "production", "journal")
    prev = sorted(f[:-3] for f in os.listdir(d) if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.md", f) and f[:-3] < date) if os.path.isdir(d) else []
    age = (dt.date.fromisoformat(date) - dt.date.fromisoformat(prev[-1])).days if prev else -1
    out = ["---", "generated_for: %s" % date, "source_journal: %s" % (prev[-1] if prev else "none"),
           "days_since_source: %d" % age,
           "generated_at: %s" % dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "---", "",
           "# Previous-day memory (auto-generated by `team.py memory`; do not edit by hand)", ""]
    if not prev:
        out.append("No earlier journal exists: this is the first day, or /day-end was never run. Log this as a gap if work happened.")
    else:
        if age > 1:
            out.append("> NOTE: no journal for the %d day(s) before %s (last journal: %s). Weekend/holiday, or /day-end was skipped - verify state before trusting this summary." % (age - 1, date, prev[-1]))
            out.append("")
        s = sections(rd(P(d, prev[-1] + ".md")))
        for title, kinds in (("Done", ("done",)), ("Decisions", ("decision",)), ("Blockers", ("blocker",)),
                             ("Carry-over (next)", ("next",)), ("Handoffs / reviews / gaps raised", ("handoff", "review", "gap"))):
            out.append("## %s (%s)" % (title, prev[-1]))
            found = False
            for ag, ents in sorted(s.items()):
                sel = [e for e in ents if any(e.startswith("- [%s]" % k) for k in kinds)]
                if sel:
                    found = True
                    out.append("**%s**" % ag)
                    out += sel
            if not found:
                out.append("- (none recorded)")
            out.append("")
        quiet = [n for n in agent_names(root) if n not in s]
        out.append("## Agents with no journal entry on %s" % prev[-1])
        out.append(", ".join(quiet) if quiet else "(all agents wrote an entry)")
        out.append("")
    ho, gp, rv = open_items(root)
    now = L.utcnow()
    lk = [x for _, x in L.all_locks(root) if x and not L.is_expired(x, now)]
    out.append("## Still open now")
    out.append("- Handoffs: " + (", ".join(f[:-3] for f, _ in ho) or "none"))
    out.append("- Gaps: " + (", ".join(f[:-3] for f, _ in gp) or "none"))
    out.append("- Reviews: " + (", ".join(f[:-3] for f, _ in rv) or "none"))
    out.append("- Live locks: " + (", ".join("%s (%s)" % (x["path"], x["owner"]) for x in lk) or "none"))
    wr(P(root, "production", "memory", "previous-day.md"), "\n".join(out) + "\n")
    print("memory: production/memory/previous-day.md (source journal %s)" % (prev[-1] if prev else "none"))
    return 0


def cmd_note(a):
    root = L.find_root(a.root)
    check_name(a.agent)
    rec = M.add_note(root, a.level, a.agent, a.kind, a.text)
    print("NOTED %s %s by %s" % (a.level, a.kind, rec["agent"]))
    return 0


def cmd_briefing(a):
    root = L.find_root(a.root)
    check_name(a.agent)
    text = M.render(root, a.agent)
    dest = P(root, "production", "memory", "briefing", a.agent + ".md")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    wr(dest, text)
    print("briefing: production/memory/briefing/%s.md" % a.agent)
    return 0


# ---------------------------------------------------------------- messages
def recipients(root, sender, spec):
    R = resolved(root)
    res = []
    for t in [x.strip() for x in spec.split(",") if x.strip()]:
        if t == "@all":
            res += [n for n in R if n != sender]
        elif t == "@reports":
            res += R.get(sender, {}).get("directs", [])
        elif t == "@leads":
            res += [n for n, v in R.items() if v["tier"] == 2]
        elif t == "@directors":
            res += [n for n, v in R.items() if v["tier"] == 1]
        else:
            res.append(check_name(t, "recipient"))
    seen, uniq = set(), []
    for r in res:
        if r not in seen:
            seen.add(r)
            uniq.append(r)
    return uniq


def send(root, sender, to_spec, subject, body, kind="message", ref=""):
    check_name(sender, "sender")
    to = recipients(root, sender, to_spec)
    if not to:
        raise ValueError("no recipients resolved for %r" % to_spec)
    names = set(agent_names(root)) | {"user"}
    stamp = now_stamp()
    fn = "%s-%s-%s.md" % (stamp, sender, slug(subject, 30))
    k = 1
    while any(os.path.exists(P(root, "production", "team", x, "inbox", fn)) for x in to) or os.path.exists(P(root, "production", "team", sender, "outbox", fn)):
        k += 1
        fn = "%s-%s-%s-%d.md" % (stamp, sender, slug(subject, 30), k)
    text = fm_text({"from": sender, "to": ",".join(to), "subject": subject, "kind": kind, "ref": ref or "-",
                    "created": dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "status": "unread"}) + "\n" + body.rstrip() + "\n"
    sent = 0
    for r in to:
        if r not in names:
            gap_add(root, "team", "producer", sender, "Message to unknown agent %s" % r, "Create the workspace or fix the name", quiet=True, dedupe=True)
            continue
        if r != "user":
            wr_new(P(root, "production", "team", r, "inbox", fn), text)
            sent += 1
    if sender != "user" and sender in names:
        wr_new(P(root, "production", "team", sender, "outbox", fn), text)
    return to, fn


def cmd_msg(a):
    root = L.find_root(a.root)
    body = a.body if a.body is not None else (sys.stdin.buffer.read().decode("utf-8", errors="replace") if sys.stdin is not None and not sys.stdin.isatty() else "")
    try:
        to, fn = send(root, a.sender, a.to, a.subject, body or "(no body)", ref=a.ref or "")
    except ValueError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    print("sent %s -> %s" % (fn, ",".join(to)))
    return 0


def unread(root, agent):
    d = P(root, "production", "team", agent, "inbox")
    res = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.endswith(".md"):
                fm, body = parse_fm(rd(P(d, f)))
                if fm.get("status", "unread") == "unread":
                    res.append((f, fm, body))
    return res


def cmd_inbox(a):
    root = L.find_root(a.root)
    check_name(a.agent)
    items = unread(root, a.agent)
    if not items:
        print("inbox empty for %s" % a.agent)
    for f, fm, body in items:
        print("== %s | from %s | %s | %s" % (f, fm.get("from"), fm.get("kind"), fm.get("subject")))
        print(body.strip()[:600])
        if a.mark_read:
            dst = P(root, "production", "team", a.agent, "inbox", "read")
            os.makedirs(dst, exist_ok=True)
            os.replace(P(root, "production", "team", a.agent, "inbox", f), P(dst, f))
    return 0


# ---------------------------------------------------------------- docs: handoff / review / gap
def template(root, d, fallback):
    fp = P(root, "production", d, "_TEMPLATE.md")
    return rd(fp) if os.path.exists(fp) else fallback


def fill(t, **kw):
    for k, v in kw.items():
        t = t.replace("{{%s}}" % k, str(v))
    return t


# Task card (v1.3.0 draft; same fields as the Godot kit's proposal). Heading = "English / Polski". Every field is required.
CARD = (  # (heading, cli option, rule)
    ("Who / Kto", "to", "exactly one agent"),
    ("Supervisor / Nadzorca", "supervisor", "the agent (or user) above Who in hierarchy.json; default: Who's reports_to"),
    ("Level / Poziom", None, "filled from hierarchy.json tier: director / lead / specialist"),
    ("Goal / Cel", "goal", "one sentence: what must exist when the task is finished"),
    ("Inputs / Wejście", "inputs", "repo-relative file paths that exist (comma separated); no folders, no wildcards"),
    ("Outputs / Wyjście", "outputs", "repo-relative file paths the task creates or changes; no folders, no wildcards"),
    ("Done when / Gotowe, gdy", "done_when", "a checkable condition: a command in backticks, 'exit 0', or an output path"),
    ("Out of scope / Poza zakresem", "out_of_scope", "what the receiver must NOT do"),
    ("Hand result to / Przekaż wynik do", "hand_to", "one agent or user"),
    ("Escalate to / Eskaluj do", "escalate_to", "one agent or user (blockers, STOP, missing data)"),
    ("Attempt budget / Budżet prób", "budget", "1 or 2 (tools/step.py allows at most 2 attempts per step)"),
)
CARD_SECTIONS = tuple(h for h, _, _ in CARD)
HANDOFF_SECTIONS = CARD_SECTIONS
HANDOFF_OPTIONAL = ("Context / Kontekst", "Locks held / Blokady", "Open questions / Otwarte pytania")
MAX_BUDGET = 2
TIER_NAMES = {1: "director", 2: "lead", 3: "specialist"}
REVIEW_SECTIONS = ("Checklist", "Findings", "Verdict")


def md_sections(body):
    """{heading: text} for '## ' headings (text between this heading and the next one)."""
    out, cur = {}, None
    for ln in body.splitlines():
        if ln.startswith("## "):
            cur = ln[3:].strip()
            out[cur] = []
        elif cur is not None:
            out[cur].append(ln)
    return {k: "\n".join(v) for k, v in out.items()}


def real_content(text):
    """Section text without template scaffolding: HTML comments, quote lines, unticked '- [ ] (placeholder)' items and
    paragraphs that are only a '(...)' placeholder. What is left is what a human or agent actually wrote."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    keep = []
    for para in re.split(r"\n\s*\n", text):
        lines = [l for l in para.splitlines() if l.strip() and not l.lstrip().startswith(">") and not re.match(r"^\s*-\s*\[ \]\s*\(.*\)\s*$", l)]
        p = "\n".join(lines).strip()
        if p and not (p.startswith("(") and p.endswith(")")):
            keep.append(p)
    return "\n\n".join(keep)


def missing_sections(body, required):
    secs = md_sections(body)
    return [s for s in required if not real_content(secs.get(s, ""))]


def identity(a):
    who = getattr(a, "by", None) or os.environ.get("CCGS_AGENT")
    return who.strip() if who and who.strip() else None


def chain(R, n):
    """reports_to ancestors of n (nearest first), cycle safe."""
    out, cur = [], n
    while cur in R and R[cur].get("reports_to") and len(out) < 50:
        cur = R[cur]["reports_to"][0]
        if cur in out or cur == n:
            break
        out.append(cur)
    return out


def match_ids(names, ident):
    """Exact id ('HO-003' -> 'HO-003-x.md' or 'HO-003.md') wins over a loose prefix/substring match."""
    exact = [f for f in names if f[:-3] == ident or f.startswith(ident + "-")]
    return exact if exact else [f for f in names if f.startswith(ident) or ident in f]


def find_doc(d, prefix, ident):
    docs = list_docs(d, prefix)
    names = match_ids([f for f, _, _ in docs], ident)
    hit = [x for x in docs if x[0] in names]
    return hit[0] if len(hit) == 1 else None


def T1(v):
    return one_line(v or "")


def card_paths(text):
    out = []
    for part in re.split(r"[,\n]", text or ""):
        part = part.strip().lstrip("-*").strip().strip("`").strip()
        if part:
            out.append(part)
    return out


def card_errors(root, card):
    """Every rule of the task card; returns a list of problems (empty = valid). card = {heading: text}."""
    R = resolved(root)
    known = set(agent_names(root))
    err = []
    val = {h: (card.get(h) or "").strip() for h in CARD_SECTIONS}
    for h in CARD_SECTIONS:
        if not val[h]:
            err.append("%s: missing" % h)
    who = val["Who / Kto"]
    if who and (who not in known or not NAME_RE.match(who)):
        err.append("Who / Kto: %r is not exactly one known agent (.claude/agents/<name>.md)" % who)
    sup = val["Supervisor / Nadzorca"]
    if sup and sup != "user" and sup not in known:
        err.append("Supervisor / Nadzorca: unknown agent %r" % sup)
    elif sup and who in R and sup != "user" and sup not in chain(R, who):
        err.append("Supervisor / Nadzorca: %s is not above %s in hierarchy.json (%s)" % (sup, who, " -> ".join(chain(R, who)) or "none"))
    for h, must_exist in (("Inputs / Wejście", True), ("Outputs / Wyjście", False)):
        if not val[h]:
            continue
        paths = card_paths(val[h])
        if not paths:
            err.append("%s: no file path" % h)
        for x in paths:
            if any(c in x for c in "*?[") or x.endswith(("/", "\\")):
                err.append("%s: %r is not one specific file (no folders, no wildcards)" % (h, x))
                continue
            try:
                rel = L.norm_rel(root, x)
            except ValueError as e:
                err.append("%s: %s" % (h, e))
                continue
            fp = P(root, *rel.split("/"))
            if os.path.isdir(fp):
                err.append("%s: %s is a folder, name the files" % (h, rel))
            elif must_exist and not os.path.isfile(fp):
                err.append("%s: %s does not exist" % (h, rel))
    dw = val["Done when / Gotowe, gdy"]
    if dw:
        outs = [x.replace("\\", "/") for x in card_paths(val["Outputs / Wyjście"])]
        if not (re.search(r"`[^`]{2,}`", dw) or re.search(r"(?i)\bexit\s*(code\s*)?0\b", dw) or any(o and o in dw.replace("\\", "/") for o in outs)):
            err.append("Done when / Gotowe, gdy: not checkable - name a command in backticks, 'exit 0', or one of the output paths")
    for h in ("Hand result to / Przekaż wynik do", "Escalate to / Eskaluj do"):
        v = val[h]
        if v and v != "user" and (v not in known or not NAME_RE.match(v)):
            err.append("%s: %r is not one known agent or user" % (h, v))
    b = val["Attempt budget / Budżet prób"]
    if b and not (b.isdigit() and 1 <= int(b) <= MAX_BUDGET):
        err.append("Attempt budget / Budżet prób: %r is not 1..%d" % (b, MAX_BUDGET))
    return err


def stage_context(root, sender, stage_id, ids, artifacts):
    """(context text, refusal) for a stage handoff: the four pipeline fields of handoff_contract, filled from the approved
    scenario. The sender owns the stage or the artifacts it hands on; every artifact is an output of that stage."""
    if D is None:
        return None, "tools/data_order.py is missing"
    pipe = D.load_pipeline(root)
    stage = D.stage_by_id(pipe, stage_id)
    if not stage:
        return None, "unknown stage %r in %s" % (stage_id, pipe["source"])
    st = D.scenario_status(root, pipe)
    if not st["approved"]:
        return None, "the author's scenario is not approved in its current form (%s)" % st["problem"]
    outs = list(stage["outputs"])
    mine = [x for x in outs if sender in ((D.artifact_by_id(pipe, x) or {}).get("owners") or [])]
    if sender not in stage["owners"] and not mine:
        return None, "%s owns neither stage %s nor any of its outputs (%s)" % (sender, stage_id, ", ".join(outs) or "-")
    arts = [x.strip() for x in (artifacts or "").split(",") if x.strip()] or (outs if sender in stage["owners"] else mine)
    for x in arts:
        if x not in outs:
            return None, "artifact %s is not an output of stage %s (outputs: %s)" % (x, stage_id, ", ".join(outs))
        if sender not in stage["owners"] and x not in mine:
            return None, "artifact %s belongs to %s, not %s" % (x, ",".join(D.artifact_by_id(pipe, x)["owners"]), sender)
    sids = [x.strip() for x in (ids or "").split(",") if x.strip()] or [D.WHOLE]
    return ("Stage / Etap: %s\nScenario version / Wersja scenariusza: %s\nScenario ids / Id scenariusza: %s\nArtifacts / Artefakty: %s" % (
        stage_id, st["version"], ", ".join(sids), ", ".join(arts))), None


def card_from_doc(body):
    secs = md_sections(body)
    return {h: real_content(secs.get(h, "")) for h in CARD_SECTIONS}


def cmd_handoff(a):
    root = L.find_root(a.root)
    d = P(root, "production", "handoffs")
    if a.action == "new":
        known = set(agent_names(root)) | {"user"}
        for who in (a.sender, a.to):
            check_name(who)
            if who not in known:
                print("ERROR: unknown agent %r (no .claude/agents/%s.md)" % (who, who), file=sys.stderr)
                return 2
        if a.sender == a.to:
            print("ERROR: a handoff to yourself is not a handoff (from == to == %s)" % a.to, file=sys.stderr)
            return 2
        R = resolved(root)
        rt = (R.get(a.to) or {}).get("reports_to") or ["user"]
        tier = (R.get(a.to) or {}).get("tier")
        card = {"Who / Kto": a.to, "Supervisor / Nadzorca": a.supervisor or rt[0],
                "Level / Poziom": ("tier %s - %s" % (tier, TIER_NAMES.get(tier, "?"))) if tier else "not in hierarchy.json",
                "Goal / Cel": T1(a.goal), "Inputs / Wejście": T1(a.inputs), "Outputs / Wyjście": T1(a.outputs),
                "Done when / Gotowe, gdy": T1(a.done_when), "Out of scope / Poza zakresem": T1(a.out_of_scope),
                "Hand result to / Przekaż wynik do": T1(a.hand_to), "Escalate to / Eskaluj do": T1(a.escalate_to or a.supervisor or rt[0]),
                "Attempt budget / Budżet prób": T1(a.budget)}
        errs = card_errors(root, card)
        if errs:
            print("ERROR: task card incomplete or invalid - nothing written:\n  " + "\n  ".join(errs) +
                  "\nRequired: --goal --inputs --outputs --done-when --out-of-scope --hand-to --budget (--supervisor and --escalate-to default to Who's reports_to)", file=sys.stderr)
            return 2
        ctx = "(optional)"
        if getattr(a, "stage", None):
            ctx, why = stage_context(root, a.sender, a.stage, a.scenario_ids, a.artifacts)
            if why:
                print("ERROR: stage handoff refused - nothing written: %s" % why, file=sys.stderr)
                return 2
        hid = "HO-%s-%s-to-%s-%s" % (now_stamp(), a.sender, a.to, slug(a.slug, 24))
        head = "---\nid: %s\nfrom: %s\nto: %s\ntask: %s\nstatus: open\ncreated: %s\nlocks_held: %s\n---\n\n# Handoff %s\n\n" % (
            hid, a.sender, a.to, a.task or "-", dt.datetime.now().strftime("%Y-%m-%d %H:%M"), a.locks or "-", hid)
        body = "".join("## %s\n%s\n\n" % (h, card[h]) for h in CARD_SECTIONS)
        body += "## Context / Kontekst\n" + ctx + "\n\n## Locks held / Blokady\n%s\n\n## Open questions / Otwarte pytania\n(optional; required with a reason when rejecting)\n" % (a.locks or "(none)")
        used = wr_new(P(d, hid + ".md"), head + body)
        hid = os.path.basename(used)[:-3]
        send(root, a.sender, a.to, "Handoff %s" % hid, "Full task handoff assigned to you: production/handoffs/%s.md\nAccept it with: python tools/team.py handoff set %s accepted --by %s (only after every section is filled)" % (hid, hid, a.to), kind="handoff", ref=hid)
        print("created production/handoffs/%s.md (task card complete); transfer locks (release/acquire)" % hid)
        return 0
    if a.action == "check":
        hit = find_doc(d, "HO-", a.id or "")
        if not hit:
            print("need one matching handoff id", file=sys.stderr)
            return 2
        errs = card_errors(root, card_from_doc(hit[2]))
        print("%s: %s" % (hit[0][:-3], ("INVALID task card: " + "; ".join(errs)) if errs else "complete"))
        return 2 if errs else 0
    if a.action == "set":
        states = ("open", "accepted", "done", "rejected")
        hit = find_doc(d, "HO-", a.id or "")
        if not hit or a.value not in states:
            print("need one matching id and value in %s" % (states,), file=sys.stderr)
            return 2
        f, fm, body = hit
        who = identity(a)
        if not who:
            print("ERROR: cannot tell who sets the handoff status: pass --by <agent> (or set CCGS_AGENT). Only the receiver %r (or the user) may accept, reject or finish a handoff." % fm.get("to"), file=sys.stderr)
            return 2
        check_name(who)
        known = set(agent_names(root)) | {"user"}
        if who not in known:
            print("ERROR: unknown agent %r" % who, file=sys.stderr)
            return 2
        allowed = {fm.get("to"), "user"} if a.value in ("accepted", "done", "rejected") else {fm.get("to"), fm.get("from"), "user"}
        if who not in allowed:
            print("ERROR: %s may not set a handoff to %s: only %s can (handoff from %s to %s)" % (who, a.value, " or ".join(sorted(x for x in allowed if x)), fm.get("from"), fm.get("to")), file=sys.stderr)
            return 2
        miss = card_errors(root, card_from_doc(body)) if a.value in ("accepted", "done") else (
            missing_sections(body, ("Open questions / Otwarte pytania",)) if a.value == "rejected" else [])
        if miss:
            print("ERROR: handoff %s cannot become %s: empty or placeholder section(s): %s (write 'none - <why>' if there is nothing to say)" % (f[:-3], a.value, ", ".join(miss)), file=sys.stderr)
            return 2
        if a.value in ("accepted", "done"):
            pf = D.card_pipeline_fields(body) if D else {}
            if pf.get("stage"):
                st = D.scenario_status(root)
                if D.freshness(root, pf.get("version"), pf.get("ids") or [], st) not in ("ok",):
                    print("ERROR: stage handoff %s was made against scenario %s; the approved scenario is %s and changed ids it covers - "
                          "the sender re-checks and hands off again (team.py handoff new ... --stage %s)" % (
                              f[:-3], pf.get("version") or "(none)", st["version"] or "(none)", pf["stage"]), file=sys.stderr)
                    return 2
        task = fm.get("task") or "-"
        if a.value == "done" and G.TASK_RE.match(task) and G.task_exists(root, task):
            rc, msg, _moved = G.task_finish(root, task, fm.get("from") or "")
            print(msg, file=sys.stdout if rc == 0 else sys.stderr)
            if rc:
                return rc
        set_field(P(d, f), "status", a.value)
        set_field(P(d, f), "status_set_by", who)
        print("%s -> %s (by %s)" % (f[:-3], a.value, who))
        return 0
    return doc_list_set(root, d, "HO-", a, ("open", "accepted", "done", "rejected"))


def review_roles(root, R, author):
    """(reviewer, peer_reviewer, problems, warnings) for a new review; rules follow spec 3/10."""
    v = R.get(author) or {"reviewer": "producer", "peer_reviewer": "producer"}
    rv, pr = v["reviewer"], v["peer_reviewer"]
    err, warn = [], []
    if rv == author:
        err.append("reviewer is the author (%s): self-review is forbidden - fix reviewer in production/team/hierarchy.json" % author)
    if pr == author:
        err.append("peer_reviewer is the author (%s): self-review is forbidden - fix peer_reviewer in production/team/hierarchy.json" % author)
    if rv != "user" and author in chain(R, rv):
        err.append("reviewer %s reports (directly or not) to the author %s: a subordinate cannot sign off its superior's work" % (rv, author))
    if pr in R and R[pr].get("reports_to", [None])[0] == author:
        err.append("peer_reviewer %s is a direct report of the author %s (spec 3)" % (pr, author))
    if rv != "user" and author in R and rv not in chain(R, author):
        warn.append("reviewer %s is not in %s's reports_to chain (%s)" % (rv, author, " -> ".join(chain(R, author)) or "none"))
    if rv == pr:
        warn.append("reviewer == peer_reviewer (%s): no lateral supervision (spec 3); confirm the hierarchy" % rv)
    return rv, pr, err, warn


def cmd_review(a):
    root = L.find_root(a.root)
    d = P(root, "production", "reviews")
    R = resolved(root)
    if a.action == "who":
        v = R.get(a.agent)
        if not v:
            print("unknown agent %s" % a.agent, file=sys.stderr)
            return 2
        print("%s: sign-off by %s; peer review by %s; reviews: %s" % (a.agent, v["reviewer"], v["peer_reviewer"],
              ", ".join(n for n, w in R.items() if w["reviewer"] == a.agent or w["peer_reviewer"] == a.agent) or "none"))
        return 0
    if a.action == "new":
        check_name(a.sender)
        if a.sender not in set(agent_names(root)) | {"user"}:
            print("ERROR: unknown agent %r (no .claude/agents/%s.md)" % (a.sender, a.sender), file=sys.stderr)
            return 2
        reviewer, peer, err, warn = review_roles(root, R, a.sender)
        for w in warn:
            print("WARN: " + w, file=sys.stderr)
        if err:
            for e in err:
                print("ERROR: " + e, file=sys.stderr)
            return 2
        v = {"reviewer": reviewer, "peer_reviewer": peer}
        rid = "RV-%s-%s-%s" % (dt.date.today().strftime("%Y%m%d"), a.sender, slug(a.slug, 28))
        t = template(root, "reviews", "---\nid: {{id}}\nsubject: {{subject}}\nauthor: {{author}}\nreviewer: {{reviewer}}\npeer_reviewer: {{peer}}\nstatus: pending\ncreated: {{created}}\n---\n\n# Review {{id}}\n\n## Checklist\n- [ ] Acceptance criteria met\n- [ ] Files locked while edited, locks released\n- [ ] Within owner's authority\n- [ ] Tests/validation evidence\n- [ ] Journal entry written\n\n## Findings\n\n## Verdict\n")
        used = wr_new(P(d, rid + ".md"), fill(t, id=rid, subject=a.subject or a.slug, author=a.sender, reviewer=v["reviewer"], peer=v["peer_reviewer"], created=dt.datetime.now().strftime("%Y-%m-%d %H:%M")))
        rid = os.path.basename(used)[:-3]
        for who in {v["reviewer"], v["peer_reviewer"]} - {"user", a.sender}:
            send(root, a.sender, who, "Review requested %s" % rid, "Please review: production/reviews/%s.md\nRecord the outcome with: python tools/team.py review set %s approved|changes-requested --by %s" % (rid, rid, who), kind="review", ref=rid)
        print("created production/reviews/%s.md (reviewer %s, peer %s)" % (rid, v["reviewer"], v["peer_reviewer"]))
        return 0
    if a.action == "check":
        hit = find_doc(d, "RV-", a.id or "")
        if not hit:
            print("need one matching review id", file=sys.stderr)
            return 2
        miss = missing_sections(hit[2], ("Findings", "Verdict"))
        open_items = len(re.findall(r"(?m)^\s*-\s*\[ \]", md_sections(hit[2]).get("Checklist", ""))) + len(re.findall(r"(?i)NOT ASSESSED", hit[2].split("## Checklist", 1)[-1]))
        print("%s: %s" % (hit[0][:-3], "INCOMPLETE - empty or placeholder sections: " + ", ".join(miss) if miss else "findings and verdict present") + ("; %d checklist item(s) unticked or NOT ASSESSED (blocks approval)" % open_items if open_items else ""))
        return 2 if miss else 0
    if a.action == "set":
        states = ("pending", "approved", "changes-requested")
        hit = find_doc(d, "RV-", a.id or "")
        if not hit or a.value not in states:
            print("need one matching id and value in %s" % (states,), file=sys.stderr)
            return 2
        f, fm, body = hit
        who = identity(a)
        if not who:
            print("ERROR: cannot tell who records the review outcome: pass --by <agent> (or set CCGS_AGENT).", file=sys.stderr)
            return 2
        check_name(who)
        if who not in set(agent_names(root)) | {"user"}:
            print("ERROR: unknown agent %r" % who, file=sys.stderr)
            return 2
        author = fm.get("author")
        if who == author:
            print("ERROR: %s cannot approve or judge their own work (review %s)" % (who, f[:-3]), file=sys.stderr)
            return 2
        if a.value != "pending":
            if a.value == "approved":
                ok = {fm.get("reviewer"), "user"}
            else:
                ok = {fm.get("reviewer"), fm.get("peer_reviewer"), "user"}
            if who not in ok:
                print("ERROR: %s may not set review %s to %s: %s only (reviewer %s, peer_reviewer %s)" % (
                    who, f[:-3], a.value, " or ".join(sorted(x for x in ok if x)), fm.get("reviewer"), fm.get("peer_reviewer")), file=sys.stderr)
                return 2
            if who != "user" and who in R and author in R and who in [x for x in R if author in chain(R, x)]:
                print("ERROR: %s reports to the author %s and cannot judge their work" % (who, author), file=sys.stderr)
                return 2
            miss = missing_sections(body, ("Findings", "Verdict"))
            if miss:
                print("ERROR: review %s cannot become %s: empty or placeholder section(s): %s" % (f[:-3], a.value, ", ".join(miss)), file=sys.stderr)
                return 2
            if a.value == "approved":
                rest = body.split("## Checklist", 1)[-1].split("## Findings", 1)[0]
                unticked = re.findall(r"(?m)^\s*-\s*\[ \].*$", rest)
                notass = re.findall(r"(?mi)^.*NOT ASSESSED.*$", body.split("## Checklist", 1)[-1])
                if unticked or notass:
                    print("ERROR: review %s cannot be approved: %d checklist item(s) not ticked, %d marked NOT ASSESSED (spec 10: an unassessable item is never approval; use changes-requested)" % (f[:-3], len(unticked), len(notass)), file=sys.stderr)
                    return 2
        set_field(P(d, f), "status", a.value)
        set_field(P(d, f), "status_set_by", who)
        print("%s -> %s (by %s)" % (f[:-3], a.value, who))
        return 0
    return doc_list_set(root, d, "RV-", a, ("pending", "approved", "changes-requested"))


def gap_add(root, *args, **kw):
    with mutex(P(root, "production", "gaps", ".gap-add")):
        return _gap_add(root, *args, **kw)


def _gap_add(root, level, owner, by, title, need, quiet=False, dedupe=False):
    d = P(root, "production", "gaps")
    docs = list_docs(d, "GAP-")
    if dedupe and any(fm.get("title") == one_line(title) and fm.get("status") in ("open", "assigned") for _, fm, _ in docs):
        return None
    n = 1 + max([int(m.group(1)) for m in (re.match(r"GAP-(\d+)", f) for f, _, _ in docs) if m] + [0])  # ignore GAP-notes.md etc.
    t = template(root, "gaps", "---\nid: {{id}}\ntitle: {{title}}\nlevel: {{level}}\nowner: {{owner}}\nreported_by: {{by}}\nstatus: open\ncreated: {{created}}\n---\n\n# {{id}}\n\n## What is missing\n{{title}}\n\n## Needed to fill it\n{{need}}\n\n## Resolution\n")
    for _ in range(200):  # exclusive create: concurrent adders get distinct numbers
        gid = "GAP-%03d-%s" % (n, slug(title, 30))
        body = fill(t, id=gid, title=one_line(title), level=one_line(level), owner=one_line(owner), by=one_line(by), need=need, created=dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
        try:
            fd = os.open(P(d, gid + ".md"), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            n += 1
            continue
        except FileNotFoundError:
            os.makedirs(d, exist_ok=True)
            continue
        with os.fdopen(fd, "w", encoding=ENC, newline="\n") as f:
            f.write(body)
        break
    else:
        raise OSError("cannot allocate a gap id in %s" % d)
    if owner in agent_names(root) and not quiet:
        send(root, by if by in agent_names(root) else owner, owner, "Gap %s assigned" % gid, "Missing data: %s\nNeeded: %s\nFile: production/gaps/%s.md" % (title, need, gid), kind="gap", ref=gid)
    if not quiet:
        print("created production/gaps/%s.md" % gid)
    return gid


def cmd_gap(a):
    root = L.find_root(a.root)
    d = P(root, "production", "gaps")
    if a.action == "add":
        if not (a.title or "").strip():
            print("gap add needs --title", file=sys.stderr)
            return 2
        gap_add(root, a.level, a.owner, a.by, a.title, a.need or "-")
        return 0
    if a.action == "propose":
        rc, msg = G.propose_gap(root, a.id, a.by, getattr(a, "text", None))
        print(msg, file=sys.stdout if rc == 0 else sys.stderr)
        return rc
    source_note = None
    if a.action == "set" and a.value == "filled":
        ok, why = G.source_ok(root, getattr(a, "source", None) or "")
        if not ok:
            print("ERROR: " + why, file=sys.stderr)
            return 2 if not (getattr(a, "source", None) or "").strip() else 1
        source_note = why
    rc = doc_list_set(root, d, "GAP-", a, ("open", "assigned", "filled", "wontfill"))
    if rc == 0 and source_note:
        docs = list_docs(d, "GAP-")
        name = G.match_name([f for f, _, _ in docs], a.id)
        if name:
            set_field(P(d, name), "source", source_note)
    return rc


def doc_list_set(root, d, prefix, a, states):
    docs = list_docs(d, prefix)
    if a.action == "list":
        for f, fm, _ in docs:
            if not a.status or fm.get("status") == a.status:
                print("%-10s %s" % (fm.get("status"), f[:-3]))
        return 0
    if a.action == "set":
        hit = match_ids([f for f, _, _ in docs], a.id or "\0")
        if len(hit) != 1 or a.value not in states:
            print("need one matching id (%d found) and value in %s" % (len(hit), states), file=sys.stderr)
            return 2
        set_field(P(d, hit[0]), "status", a.value)
        print("%s -> %s" % (hit[0][:-3], a.value))
        return 0
    return 2



# ---------------------------------------------------------------- validate
KIT_SKILLS = ("day-start", "day-end", "handoff", "peer-review", "gap-fill", "lock-status", "team-status", "toolchain-setup", "toolchain-check")


def validate(root):
    """Returns (errors, warnings) for hierarchy.json against .claude/agents and .claude/skills."""
    err, warn = [], []
    hp = P(root, "production", "team", "hierarchy.json")
    if not os.path.isfile(hp):
        return ["production/team/hierarchy.json is missing"], warn
    try:
        h = json.loads(rd(hp).lstrip("\ufeff")).get("agents", {})
    except ValueError as e:
        return ["hierarchy.json is not valid JSON: %s" % e], warn
    files = set(agent_names(root)) if os.path.isdir(P(root, ".claude", "agents")) else set(h)
    skills_dir = P(root, ".claude", "skills")
    skills = set(os.listdir(skills_dir)) if os.path.isdir(skills_dir) else None
    no_engine_pack = skills is not None and not (skills - set(KIT_SKILLS))  # kit only: engine skills were never installed
    for n in sorted(files - set(h)):
        warn.append("agent %s has no hierarchy entry (will be inferred)" % n)
    for n in sorted(set(h) - files):
        if not h[n].get("engine"):
            warn.append("hierarchy entry %s has no agent file" % n)
    for n, v in sorted(h.items()):
        rt = v.get("reports_to") or []
        if len(rt) != 1:
            err.append("%s: reports_to must have exactly one entry (has %d)" % (n, len(rt)))
        for r in rt + list(v.get("consults", [])):
            if r != "user" and r not in h:
                err.append("%s: reports_to/consults refers to unknown agent %s" % (n, r))
            if r == n:
                err.append("%s: reports to/consults itself" % n)
        for k in ("reviewer", "peer_reviewer"):
            x = v.get(k)
            if x is None or (x != "user" and x not in h):
                err.append("%s: %s %r is not a valid agent" % (n, k, x))
            elif x == n:
                err.append("%s: %s is itself" % (n, k))
        if v.get("reviewer") and rt and v["reviewer"] != rt[0]:
            warn.append("%s: reviewer %s differs from reports_to %s" % (n, v["reviewer"], rt[0]))
        pr = v.get("peer_reviewer")
        if pr in h and rt and h[pr].get("reports_to", [None])[0] == n:
            err.append("%s: peer_reviewer %s is a direct report of the author" % (n, pr))
        if pr == v.get("reviewer"):
            err.append("%s: peer_reviewer equals reviewer (no lateral supervision)" % n)
        if v.get("tier") not in (1, 2, 3):
            err.append("%s: tier must be 1, 2 or 3" % n)
        elif rt and rt[0] in h and h[rt[0]].get("tier", 0) > v["tier"]:
            err.append("%s: tier %s reports to %s of tier %s (must not report downward)" % (n, v["tier"], rt[0], h[rt[0]].get("tier")))
        if skills is not None:
            for sk in v.get("skills", []):
                if sk not in skills and no_engine_pack and sk not in KIT_SKILLS:
                    warn.append("%s: skill %s is not installed (project has the kit only, no engine skills)" % (n, sk))
                elif sk not in skills:
                    err.append("%s: skill %s does not exist in .claude/skills" % (n, sk))
        if not v.get("owns"):
            warn.append("%s: owns is empty" % n)
        tl = v.get("tools")  # optional (v1.2): toolchain categories this agent needs
        if tl is not None:
            if not isinstance(tl, list) or any(t not in TOOL_CATEGORIES for t in tl):
                bad = [t for t in tl if t not in TOOL_CATEGORIES] if isinstance(tl, list) else tl
                err.append("%s: tools must be a list of %s (invalid: %s)" % (n, "|".join(TOOL_CATEGORIES), bad))
    for n in h:  # cycles (follow the single parent)
        seen, cur = set(), n
        while cur in h and h[cur].get("reports_to"):
            if cur in seen:
                err.append("cycle in reports_to through %s" % cur)
                break
            seen.add(cur)
            cur = h[cur]["reports_to"][0]
            if cur == "user":
                break
    for n, v in h.items():
        if v.get("tier") == 1 and v.get("reports_to") != ["user"]:
            err.append("%s: tier 1 must report to user" % n)
    be, bw = B.validate_doc(root, set(h))
    err.extend(be)
    warn.extend(bw)
    err.extend(G.validate_org(root, h))
    de, dw = D.validate(root, set(h)) if D else ([data_order_missing(root)] if data_order_missing(root) else [], [])
    err.extend(de)
    warn.extend(dw)
    return sorted(set(err)), warn


def cmd_validate(a):
    root = L.find_root(a.root)
    err, warn = validate(root)
    for w in warn:
        print("WARN  " + w)
    for e in err:
        print("ERROR " + e)
    print("validate: %d error(s), %d warning(s)" % (len(err), len(warn)))
    return 1 if err else 0


# ---------------------------------------------------------------- status / brief
def toolchain_line(root):
    """One-line summary of production/toolchain.json (spec 17); never raises."""
    fp = P(root, "production", "toolchain.json")
    if not os.path.isfile(fp):
        return "brak rejestru (python tools/toolchain.py init)"
    try:
        es = json.loads(rd(fp).lstrip("\ufeff")).get("entries", [])
        st = {}
        for c in TOOL_CATEGORIES:
            e = [x for x in es if isinstance(x, dict) and x.get("category") == c]
            if any(x.get("status") == "ready" and x.get("login_confirmed") is True for x in e):
                st[c] = "ready"
            elif any(x.get("status") in ("assigned", "login-required", "ready") for x in e):
                st[c] = "login"
            elif e and all(x.get("status") == "declined-by-producer" for x in e):
                st[c] = "declined"
            else:
                st[c] = "pending"
        return "gotowe %d, czeka na logowanie %d, niepodpięte %d (/toolchain-setup)" % tuple(sum(1 for v in st.values() if v == k) for k in ("ready", "login", "pending"))
    except (ValueError, OSError, AttributeError) as e:
        return "rejestr nieczytelny (%s)" % e


def cmd_status(a):
    root = L.find_root(a.root)
    R = resolved(root)
    print("Team dashboard - %s (%d agents)" % (today(), len(R)))
    jf = journal_path(root, today())
    print("Journal today: %s" % ("yes (%d entries)" % sum(len(v) for v in sections(rd(jf)).values()) if os.path.exists(jf) else "NOT STARTED"))
    mp = P(root, "production", "memory", "previous-day.md")
    gen = parse_fm(rd(mp))[0].get("generated_for", "?") if os.path.exists(mp) else None
    print("Previous-day memory: %s" % (("generated for " + gen) if gen else "MISSING (run /day-start or team.py memory)"))
    print("Morning briefing: production/memory/briefing/<agent>.md (python tools/team.py briefing <agent>)")
    now = L.utcnow()
    lk = [x for _, x in L.all_locks(root) if x]
    live = [x for x in lk if not L.is_expired(x, now)]
    print("Locks: %d live, %d expired (gc: python tools/locks.py gc)" % (len(live), len(lk) - len(live)))
    ho, gp, rv = open_items(root)
    hb = P(root, "production", "locks", ".guard-heartbeat")
    print("Lock-guard hook last ran: %s" % (rd(hb).strip() + " UTC" if os.path.exists(hb) else "never (hook not wired, or the harness does not fire PreToolUse hooks - locks are then cooperative only)"))
    print(guard_identity_line())
    print("Open handoffs: %d | open gaps: %d | pending reviews: %d" % (len(ho), len(gp), len(rv)))
    print("Podpięcia programów: %s" % toolchain_line(root))
    print("Boundaries: %s" % B.summary_line(root))
    print("Project truth: %s" % G.truth_line(root))
    unr = {n: len(unread(root, n)) for n in R}
    busy = {n: c for n, c in unr.items() if c}
    print("Unread inbox: %s" % (", ".join("%s=%d" % kv for kv in sorted(busy.items())) or "none"))
    if jf and os.path.exists(jf):
        s = sections(rd(jf))
        print("Silent today: %s" % (", ".join(n for n in R if n not in s) or "none"))
    return 0


def guard_identity_line():
    """Honest statement of what the lock guard can do in this session (spec 5.4)."""
    me = (os.environ.get("CCGS_AGENT") or "").strip()
    mode = (os.environ.get("CCGS_LOCK_MODE") or "block").lower()
    if mode == "off":
        return "Lock guard: OFF (CCGS_LOCK_MODE=off) - nothing is enforced."
    if me:
        return "Lock guard: caller identified as '%s' (CCGS_AGENT) - edits and shell writes to files locked by others or on the protected-paths list are BLOCKED. Subagents are identified by the hook field agent_type." % me
    return ("Lock guard: caller NOT identified (CCGS_AGENT unset) - for an unidentified main session the guard is ADVISORY ONLY and blocks nothing; it blocks only identified agents "
            "(subagents via agent_type, or set CCGS_AGENT=<agent> before starting). Locks stay cooperative otherwise.")


def cmd_boundary(a):
    root = L.find_root(a.root)
    try:
        if a.action == "impacts":
            sys.stdout.write(B.render_board(root))
            return 0
        if a.action == "check":
            if not a.id or not a.target:
                print("usage: boundary check <agent> <path>", file=sys.stderr)
                return 2
            check_name(a.id)
            rel = L.norm_rel(root, a.target)
            dec = B.decide(root, a.id, rel)
            print(B.explain(dec, a.id))
            return 0 if dec["verdict"] == "allow" else 1
        if a.action == "request":
            if not (a.sender and a.counterparty and a.path):
                print("usage: boundary request --from A --with B --path P --task T --summary S", file=sys.stderr)
                return 2
            check_name(a.sender)
            check_name(a.counterparty)
            doc, created = B.request_agreement(root, a.sender, a.counterparty, a.path, a.task, a.summary)
            print("%s %s (%s -> %s, %s)" % ("REQUESTED" if created else "OPEN", doc["id"], doc["from"], doc["with"], doc["path"]))
            return 0
        if a.action in ("grant", "refuse"):
            if not a.id or not a.by:
                print("usage: boundary %s <AG-id> --by <counterparty>" % a.action, file=sys.stderr)
                return 2
            check_name(a.by)
            status = "granted" if a.action == "grant" else "refused"
            doc = B.decide_agreement(root, a.id, a.by, status, a.reason)
            print("%s %s by %s (expires %s)" % (doc["status"].upper(), doc["id"], a.by, doc.get("expires") or "-"))
            return 0
    except ValueError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    print("usage: boundary check|request|grant|refuse|impacts", file=sys.stderr)
    return 2


def cmd_task(a):
    root = L.find_root(a.root)
    if a.action == "list":
        rows = G.list_tasks(root)
        if not rows:
            print("no tasks")
            return 0
        for doc in rows:
            print("%s %s owner=%s reviewer=%s deps=%s" % (
                doc.get("id"), doc.get("status"), doc.get("owner"), doc.get("reviewer"),
                ",".join(doc.get("depends_on") or []) or "-"))
        return 0
    if a.action == "new":
        rc, msg, _tid = G.task_new(root, a.owner, a.reviewer, a.title, a.acceptance, a.depends)
        print(msg, file=sys.stdout if rc == 0 else sys.stderr)
        return rc
    if a.action == "accept":
        rc, msg, _moved = G.task_accept(root, a.id, a.by)
        print(msg, file=sys.stdout if rc == 0 else sys.stderr)
        return rc
    if a.action == "finish":
        rc, msg, _moved = G.task_finish(root, a.id, a.by)
        print(msg, file=sys.stdout if rc == 0 else sys.stderr)
        return rc
    print("usage: task new|list|accept|finish", file=sys.stderr)
    return 2


def cmd_truth(a):
    root = L.find_root(a.root)
    if a.action == "check":
        rc, msg = G.truth_check(root)
        print(msg, file=sys.stdout if rc == 0 else sys.stderr)
        return rc
    if a.action == "approve":
        if not a.by:
            print("usage: truth approve --by <directorate-member|user>", file=sys.stderr)
            return 2
        rc, msg = G.truth_approve(root, a.by)
        print(msg, file=sys.stdout if rc == 0 else sys.stderr)
        return rc
    return 2


def cmd_comply(a):
    root = L.find_root(a.root)
    if not a.agent or not a.target:
        print("usage: comply <agent> <path>", file=sys.stderr)
        return 2
    try:
        check_name(a.agent)
        rel = L.norm_rel(root, a.target)
        dec = G.decide(root, a.agent, rel)
    except ValueError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    print(G.explain(dec))
    return 0 if dec["verdict"] == "allow" else 1


def cmd_wugiel(a):
    root = L.find_root(a.root)
    if a.action != "report":
        print("usage: wugiel report --scenario S --defect D --proposal P --proposal P --proposal P --proposal P", file=sys.stderr)
        return 2
    rc, msg, doc = G.write_report(root, a.scenario, a.defect, a.proposal)
    if rc:
        print(msg, file=sys.stderr)
        return rc
    body = "WuGieL %s\nScenariusz: %s\nDefekt: %s\nPropozycje:\n%s\nPlik: production/wugiel/%s.json" % (
        doc["id"], doc["scenario"], doc["defect"],
        "\n".join("%d. %s" % (i, p) for i, p in enumerate(doc["proposals"], 1)), doc["id"])
    for who in doc["to"]:
        try:
            send(root, "wugiel", who, "WuGieL %s" % doc["id"], body, kind="review", ref=doc["id"])
        except (OSError, ValueError) as e:
            print("WARN: inbox %s: %s" % (who, e), file=sys.stderr)
    print("%s to %s" % (doc["id"], ", ".join(doc["to"])))
    return 0


def cmd_brief(a):
    root = L.find_root(a.root)
    if not os.path.isdir(P(root, "production", "team")):
        return 0
    L.cmd_gc(argparse.Namespace(root=root, dry_run=False, quiet=True))
    mp = P(root, "production", "memory", "previous-day.md")
    gen = parse_fm(rd(mp))[0].get("generated_for") if os.path.exists(mp) else None
    if a.refresh and gen != today():
        cmd_memory(argparse.Namespace(root=root, date=None))
        gen = today()
    now = L.utcnow()
    live = [x for _, x in L.all_locks(root) if x and not L.is_expired(x, now)]
    ho, gp, rv = open_items(root)
    unr = sum(len(unread(root, n)) for n in agent_names(root))
    print("=== Team system ===")
    print("Run /day-start first. Previous-day memory: %s. Live locks: %d. Open handoffs: %d, gaps: %d, reviews: %d. Unread messages: %d." % (
        ("production/memory/previous-day.md (for %s)" % gen) if gen else "none yet", len(live), len(ho), len(gp), len(rv), unr))
    print("Rules: .claude/rules/team-protocol.md | lock before edit: python tools/locks.py acquire <path> --owner <agent> --task <id>")
    print(guard_identity_line())
    print("Project truth: %s" % G.truth_line(root))
    dl = data_order_line(root)
    if dl:
        print(dl)
    return 0


# ---------------------------------------------------------------- data order: ownership, stages, scenario
def data_order_line(root):
    """One line for the session banner; never raises. Empty without tools/data_order.py and without a pipeline file."""
    if D is None:
        return data_order_missing(root) or ""
    try:
        pipe = D.load_pipeline(root)
        st = D.scenario_status(root, pipe)
        txt = "Data order: %s (%s). Scenario %s: %s%s." % (
            pipe["source"], D.ownership_mode(pipe), st["path"], st["version"] or "no approved version",
            "" if st["approved"] else " - " + st["problem"])
        if pipe["stages"]:
            _st, rows = D.stale_artifacts(root, pipe)
            stale = sum(r["verdict"] == "stale" for r in rows)
            txt += " Stages: %d. Stale outputs: %d%s." % (len(pipe["stages"]), stale, " (python tools/team.py scenario stale)" if stale else "")
        return txt
    except Exception as e:  # noqa: BLE001 - the banner must not break the session start
        return "Data order: unreadable (%s)" % e


def cmd_owner(a):
    root = L.find_root(a.root)
    if D is None:
        if getattr(a, "action", "") == "hook":
            return 0
        print("ERROR: tools/data_order.py is missing", file=sys.stderr)
        return 2
    pipe = D.load_pipeline(root)
    if a.action == "hook":
        # SubagentStart hook: never blocks; prints the agent's data-order brief as additionalContext.
        try:
            raw = sys.stdin.read() if sys.stdin is not None and not sys.stdin.isatty() else ""
            data = json.loads(raw) if raw.strip() else {}
            agent = str(data.get("agent_type") or data.get("subagent_type") or os.environ.get("CCGS_AGENT") or "").strip()
            if agent and NAME_RE.match(agent) and agent in agent_names(root):
                print(json.dumps({"hookSpecificOutput": {"hookEventName": data.get("hook_event_name") or "SubagentStart",
                                                         "additionalContext": D.brief(root, agent)}}, ensure_ascii=False))
        except Exception as e:  # noqa: BLE001 - a brief must never stop an agent from starting
            print("data-order brief skipped: %s" % e, file=sys.stderr)
        return 0
    if a.action == "list":
        print("source: %s (%s)" % (pipe["source"], D.ownership_mode(pipe)))
        for x in pipe["artifacts"]:
            print("%-26s %-24s %-32s %s" % (x["id"], ",".join(x["owners"]) or "-", x.get("produced_by") or "-", " ".join(x["patterns"])))
        return 0
    if a.action == "reconcile":
        if getattr(a, "apply", False):
            if not a.by:
                print("usage: owner reconcile --apply --by <author|owner of production/team/hierarchy.json>", file=sys.stderr)
                return 2
            rc, msg = D.reconcile_apply(root, a.by, pipe)
            print(msg, file=sys.stdout if rc == 0 else sys.stderr)
            return rc
        rows = D.reconcile(root, pipe, detail=True)
        for r in rows:
            print("hierarchy.json %s owns %s -> the pipeline gives it to %s (%s)%s" % (
                r["agent"], r["pattern"], r["owner"], r["artifact"] or "-",
                " SUPERSEDED: %s is a proposer there" % r["agent"] if r["resolved"] else " DESIGN DECISION: no role for %s there" % r["agent"]))
        print("%d hierarchy 'owns' entr%s disagree with %s (the pipeline is the source for game data paths; %d decided there as proposer roles)" % (
            len(rows), "y" if len(rows) == 1 else "ies", pipe["source"], sum(1 for r in rows if r["resolved"])))
        if rows:
            print("sync the file: python tools/team.py owner reconcile --apply --by <author|owner of production/team/hierarchy.json>")
        return 0
    if a.action == "who":
        if not a.id:
            print("usage: owner who <path>", file=sys.stderr)
            return 2
        rel = L.norm_rel(root, a.id)
        o, art, conflict = D.owner_of(pipe, rel)
        if conflict:
            print("%s CONFLICT %s" % (rel, ", ".join("%s:%s" % (c["id"], ",".join(c["owners"])) for c in conflict)))
            return 1
        stg = D.stage_of(pipe, rel)
        print("%s owner=%s artifact=%s stage=%s readers=%s" % (rel, o or "-", art["id"] if art else "-", stg["id"] if stg else "-",
                                                              ",".join(D.readers_of(pipe, rel)) or "-"))
        return 0 if o else 1
    if a.action == "check":
        if not (a.id and a.target):
            print("usage: owner check <agent> <path>", file=sys.stderr)
            return 2
        check_name(a.id)
        res = D.decide_write(root, a.id, L.norm_rel(root, a.target), pipe)
        print(D.explain(res, a.id))
        return 1 if res["verdict"] == "forbid" else 0
    if a.action == "brief":
        if not a.id:
            print("usage: owner brief <agent>", file=sys.stderr)
            return 2
        print(D.brief(root, check_name(a.id)))
        return 0
    return 2


def cmd_stage(a):
    root = L.find_root(a.root)
    if D is None:
        if getattr(a, "action", "") == "hook":
            return 0
        print("ERROR: tools/data_order.py is missing", file=sys.stderr)
        return 2
    pipe = D.load_pipeline(root)
    if not pipe["stages"]:
        print("no stages in %s (stage gates are off)" % pipe["source"])
        return 0 if a.action == "list" else 2
    if a.action == "gaps":
        gaps = D.design_gaps(root, pipe)
        for g in gaps:
            print("GAP (design data, %s): %s" % (pipe["source"], g))
        if not gaps:
            print("no design gaps")
        return 0
    if a.action == "list":
        for s in pipe["stages"]:
            ok, probs = D.stage_gate(root, s["id"], None, pipe)
            print("%-4s %-40s %-24s %s" % ("%g" % s["order"], s["id"], s["owner"] or ",".join(s["owners"]) or "-",
                                           "OPEN" if ok else "closed: " + ",".join(sorted({p["reason"] for p in probs}))))
        return 0
    if not D.stage_by_id(pipe, a.id or ""):
        print("ERROR: unknown stage %r" % a.id, file=sys.stderr)
        return 2
    ok, probs = D.stage_gate(root, a.id, a.agent, pipe)
    print(("STAGE %s OPEN" % a.id) if ok else D.explain_gate(a.id, probs), file=sys.stdout if ok else sys.stderr)
    return 0 if ok else 1


def cmd_milestone(a):
    root = L.find_root(a.root)
    if D is None:
        print("ERROR: tools/data_order.py is missing", file=sys.stderr)
        return 2
    pipe = D.load_pipeline(root)
    ms = D.milestones(pipe)
    if not ms:
        print("no milestones in %s (milestone gates are inactive; design gap - python tools/team.py stage gaps)" % pipe["source"])
        return 0 if a.action == "list" else 2
    if a.action in ("approve", "skip", "signoff"):
        if not a.id or not a.by:
            print("usage: milestone approve|skip <criterion> --by <agent> | signoff <milestone> --by <author> [--note ..]", file=sys.stderr)
            return 2
        fn = {"approve": lambda: D.approve_criterion(root, a.id, a.by, a.note or ""),
              "skip": lambda: D.skip_criterion(root, a.id, a.by, a.note or ""),
              "signoff": lambda: D.signoff_milestone(root, a.id, a.by)}[a.action]
        rc, msg = fn()
        print(msg, file=sys.stdout if rc == 0 else sys.stderr)
        return rc
    ctx = D._ctx(root, pipe)
    rc = 0
    for m in ms:
        if a.id and a.id != m["id"]:
            continue
        stages = [s["id"] for s in pipe["stages"] if D.stage_milestone(pipe, s, ms) is m]
        print("%s %s (order %g, %d stage(s))" % (m["id"], m["name"], m["order"], len(stages)))
        for kind in ("entry_criteria", "exit_criteria"):
            for c in m[kind]:
                ok, why = D.criterion_state(root, pipe, m, c, ctx)
                if kind == "exit_criteria" and not ok:
                    rc = 1
                chain = D.criterion_chain(root, pipe, c, ctx["deps"]) if c.get("type") == "exit_review" else []
                print("  %-4s %-5s %-28s %-15s%s%s" % ("MET" if ok else "OPEN", kind[:5], c["id"], c.get("type") or "-",
                                                    (" chain " + " -> ".join(chain)) if chain else "", "" if ok else " | " + why))
    return rc if a.action == "check" else 0


def _csv(v):
    return [x.strip() for x in (v or "").split(",") if x.strip()]


def cmd_scenario(a):
    root = L.find_root(a.root)
    if D is None:
        if getattr(a, "action", "") == "hook":
            return 0
        print("ERROR: tools/data_order.py is missing", file=sys.stderr)
        return 2
    pipe = D.load_pipeline(root)
    if a.action == "status":
        st = D.scenario_status(root, pipe)
        print("scenario %s: %s, version %s, approved by %s at %s, changed ids %s, previous %s" % (
            st["path"], "approved" if st["approved"] else st["problem"], st["version"] or "-", st["approved_by"] or "-",
            st["approved_at"] or "-", ",".join(st["changed_ids"]) or "-", st["previous"] or "-"))
        print("author: %s | approval record: %s | source: %s" % (", ".join(D.authors(pipe)), pipe["scenario"]["approval"], pipe["source"]))
        for x in st.get("completeness") or []:
            print("  INCOMPLETE %s: %s" % (x["code"], x["detail"]))
        if not st["approved"] and pipe["authoritative"]:
            print("Scenario first: no agent begins production work until the author approves the whole scenario.")
        return 0 if st["approved"] else 1
    if a.action == "check":
        comp = D.scenario_completeness(root, pipe)
        print("scenario %s: %s (acts %d, chapters %d, scenes %d)" % (pipe["scenario"]["path"], "complete" if not comp["problems"] else "INCOMPLETE",
                                                                   comp["counts"]["acts"], comp["counts"]["chapters"], comp["counts"]["scenes"]))
        for x in comp["problems"]:
            print("  %s: %s" % (x["code"], x["detail"]))
        ok12, why12 = D.scn12(D.scenario_status(root, pipe))
        print("  SCN-12 %s: %s" % ("ok" if ok12 else "FAIL", why12))
        for g in comp["gaps"]:
            print("  design gap: %s" % g)
        if not ok12 and not D.scenario_completeness(root, pipe, ignore_version=True)["problems"]:
            print("content complete, not approved (the approval writes the version stamp): work starts only after python tools/team.py scenario approve --by <author>")
        return 0 if not comp["problems"] and ok12 else 1
    if a.action == "approve":
        if not a.by:
            print("usage: scenario approve --by <author> [--changed-ids A01.C02,...|whole] [--proposals SP-0001,...]", file=sys.stderr)
            return 2
        changed = None if a.changed_ids is None else _csv(a.changed_ids)
        rc, msg, meta = D.approve_scenario(root, a.by, changed, _csv(a.proposals))
        print(msg, file=sys.stdout if rc == 0 else sys.stderr)
        if rc or not meta or not meta.get("changed_ids"):
            return rc
        _st, rows = D.stale_artifacts(root, pipe)
        by_owner = {}
        for r in rows:
            if r["verdict"] == "stale":
                by_owner.setdefault(r["owner"] or "producer", []).append(r["path"])
        stale_cards = D.stale_cards(root, _st)
        for c in stale_cards:
            by_owner.setdefault(c["from"] or "producer", []).append("production/handoffs/%s.md" % c["id"])
        for owner, paths in sorted(by_owner.items()):
            print("STALE for %s: %s" % (owner, ", ".join(paths[:10]) + (" ..." if len(paths) > 10 else "")))
            if owner in agent_names(root):
                with contextlib.suppress(OSError, ValueError):
                    send(root, "producer", owner, "scenario %s changed %s" % (meta["scenario_version"], ",".join(meta["changed_ids"])),
                         "The author approved scenario %s (changed ids: %s). These outputs or handoffs were made against an older "
                         "version and cover changed ids. Re-check them against the scenario, re-stamp "
                         "(python tools/team.py scenario stamp <file> --ids <ids>) and hand them off again with --stage:\n%s" % (
                             meta["scenario_version"], ", ".join(meta["changed_ids"]), "\n".join("- " + p for p in paths)),
                         kind="scenario-change")
        return 0
    if a.action == "stamp":
        files = ([a.id] if a.id else []) + list(a.files or [])
        if not files:
            print("usage: scenario stamp <file>... [--ids A01.C01,...] [--version SV-...]", file=sys.stderr)
            return 2
        st = D.scenario_status(root, pipe)
        ver = a.version or st["version"]
        if not a.version and not st["approved"]:
            print("REFUSED: the scenario is not approved in its current form (%s); stamp a draft with --version %s" % (st["problem"], D.DRAFT), file=sys.stderr)
            return 1
        rc = 0
        for f in files:
            rel = L.norm_rel(root, f)
            try:
                where = D.apply_stamp(P(root, rel), ver, _csv(a.ids))
                print("stamped %s with %s%s" % (rel, ver, "" if where == P(root, rel) else " (sidecar %s)" % os.path.basename(where)))
            except (OSError, ValueError) as e:
                print("ERROR: %s: %s" % (rel, e), file=sys.stderr)
                rc = 2
        return rc
    if a.action == "stale":
        st, rows = D.stale_artifacts(root, pipe)
        bad = [r for r in rows if r["verdict"] == "stale" or (a.strict and r["verdict"] in ("unstamped", "draft"))]
        for r in rows:
            if r["verdict"] != "ok":
                print("%-10s %-56s artifact=%s owner=%s stamp=%s ids=%s" % (r["verdict"].upper(), r["path"], r["artifact"], r["owner"] or "-",
                                                                           r["version"] or "-", ",".join(r["ids"]) or "-"))
        cards = D.stale_cards(root, st)
        for c in cards:
            print("STALE      production/handoffs/%s.md stage=%s version=%s" % (c["id"], c["stage"], c["version"] or "-"))
        print("scenario %s: %d output(s) checked, %d stale, %d unstamped; %d stale handoff(s)" % (
            st["version"] or "-", len(rows), sum(r["verdict"] == "stale" for r in rows), sum(r["verdict"] == "unstamped" for r in rows), len(cards)))
        return 1 if bad or cards else 0
    return 2


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="team.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("workspaces"); s.add_argument("--refresh", action="store_true"); s.set_defaults(fn=cmd_workspaces)
    s = sub.add_parser("journal"); s.add_argument("agent"); s.add_argument("text"); s.add_argument("--kind", default="note"); s.add_argument("--date"); s.set_defaults(fn=cmd_journal)
    s = sub.add_parser("index"); s.set_defaults(fn=cmd_index)
    s = sub.add_parser("memory"); s.add_argument("--date"); s.set_defaults(fn=cmd_memory)
    s = sub.add_parser("briefing"); s.add_argument("agent"); s.set_defaults(fn=cmd_briefing)
    s = sub.add_parser("note"); s.add_argument("level", choices=("personal", "team", "project"))
    s.add_argument("--agent", required=True); s.add_argument("--kind", required=True); s.add_argument("--text", required=True)
    s.set_defaults(fn=cmd_note)
    s = sub.add_parser("msg"); s.add_argument("--from", dest="sender", required=True); s.add_argument("--to", required=True)
    s.add_argument("--subject", required=True); s.add_argument("--body"); s.add_argument("--ref"); s.set_defaults(fn=cmd_msg)
    s = sub.add_parser("inbox"); s.add_argument("agent"); s.add_argument("--mark-read", action="store_true"); s.set_defaults(fn=cmd_inbox)
    s = sub.add_parser("handoff"); s.add_argument("action", choices=("new", "list", "set", "check")); s.add_argument("id", nargs="?"); s.add_argument("value", nargs="?")
    s.add_argument("--by"); s.add_argument("--from", dest="sender"); s.add_argument("--to"); s.add_argument("--slug", default="task"); s.add_argument("--task"); s.add_argument("--locks"); s.add_argument("--status")
    s.add_argument("--stage"); s.add_argument("--scenario-ids", dest="scenario_ids"); s.add_argument("--artifacts")
    for o in ("--supervisor", "--goal", "--inputs", "--outputs", "--done-when", "--out-of-scope", "--hand-to", "--escalate-to", "--budget"):
        s.add_argument(o)
    s.set_defaults(fn=cmd_handoff)
    s = sub.add_parser("review"); s.add_argument("action", choices=("new", "list", "set", "who", "check")); s.add_argument("id", nargs="?"); s.add_argument("value", nargs="?")
    s.add_argument("--by"); s.add_argument("--from", dest="sender"); s.add_argument("--agent"); s.add_argument("--slug", default="work"); s.add_argument("--subject"); s.add_argument("--status"); s.set_defaults(fn=cmd_review)
    s = sub.add_parser("gap"); s.add_argument("action", choices=("add", "list", "set", "propose")); s.add_argument("id", nargs="?"); s.add_argument("value", nargs="?")
    s.add_argument("--level", default="project"); s.add_argument("--owner", default="producer"); s.add_argument("--by", default="user"); s.add_argument("--title"); s.add_argument("--need"); s.add_argument("--status"); s.add_argument("--source"); s.add_argument("--text"); s.set_defaults(fn=cmd_gap)
    s = sub.add_parser("task"); s.add_argument("action", choices=("new", "list", "accept", "finish")); s.add_argument("id", nargs="?")
    s.add_argument("--owner"); s.add_argument("--reviewer"); s.add_argument("--title"); s.add_argument("--acceptance", action="append")
    s.add_argument("--depends", default=""); s.add_argument("--by"); s.set_defaults(fn=cmd_task)
    s = sub.add_parser("truth"); s.add_argument("action", choices=("check", "approve")); s.add_argument("--by"); s.set_defaults(fn=cmd_truth)
    s = sub.add_parser("comply"); s.add_argument("agent"); s.add_argument("target"); s.set_defaults(fn=cmd_comply)
    s = sub.add_parser("wugiel"); s.add_argument("action", choices=("report",)); s.add_argument("--scenario"); s.add_argument("--defect")
    s.add_argument("--proposal", action="append"); s.set_defaults(fn=cmd_wugiel)
    s = sub.add_parser("status"); s.set_defaults(fn=cmd_status)
    s = sub.add_parser("validate"); s.set_defaults(fn=cmd_validate)
    s = sub.add_parser("brief"); s.add_argument("--refresh", action="store_true"); s.set_defaults(fn=cmd_brief)
    s = sub.add_parser("owner"); s.add_argument("action", choices=("who", "check", "brief", "list", "hook", "reconcile")); s.add_argument("id", nargs="?")
    s.add_argument("target", nargs="?"); s.add_argument("--apply", action="store_true"); s.add_argument("--by"); s.set_defaults(fn=cmd_owner)
    s = sub.add_parser("stage"); s.add_argument("action", choices=("list", "check", "gaps")); s.add_argument("id", nargs="?")
    s.add_argument("--agent"); s.set_defaults(fn=cmd_stage)
    s = sub.add_parser("milestone"); s.add_argument("action", choices=("list", "check", "approve", "skip", "signoff")); s.add_argument("id", nargs="?")
    s.add_argument("--by"); s.add_argument("--note"); s.set_defaults(fn=cmd_milestone)
    s = sub.add_parser("scenario"); s.add_argument("action", choices=("status", "check", "approve", "stamp", "stale")); s.add_argument("id", nargs="?")
    s.add_argument("files", nargs="*"); s.add_argument("--by"); s.add_argument("--changed-ids", dest="changed_ids"); s.add_argument("--proposals")
    s.add_argument("--ids"); s.add_argument("--version"); s.add_argument("--strict", action="store_true"); s.set_defaults(fn=cmd_scenario)
    s = sub.add_parser("boundary")
    s.add_argument("action", choices=("check", "request", "grant", "refuse", "impacts"))
    s.add_argument("id", nargs="?")
    s.add_argument("target", nargs="?")
    s.add_argument("--from", dest="sender")
    s.add_argument("--with", dest="counterparty")
    s.add_argument("--by")
    s.add_argument("--path")
    s.add_argument("--task", default="-")
    s.add_argument("--summary", default="")
    s.add_argument("--reason", default="")
    s.set_defaults(fn=cmd_boundary)
    a = ap.parse_args(argv)
    if a.cmd == "handoff" and a.action == "new" and not (a.sender and a.to):
        ap.error("handoff new needs --from and --to")
    if a.cmd == "review" and a.action == "new" and not a.sender:
        ap.error("review new needs --from")
    if a.cmd == "review" and a.action == "who":
        a.agent = a.agent or a.id
    if a.cmd == "gap" and a.action == "add" and not a.title:
        ap.error("gap add needs --title")
    if a.cmd == "gap" and a.action == "propose" and not (a.id and a.text):
        ap.error("gap propose needs an id and --text")
    try:
        return a.fn(a)
    except (OSError, ValueError) as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
