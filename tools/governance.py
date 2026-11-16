#!/usr/bin/env python3
"""governance.py - departments, tasks, gaps-as-proposals, WuGieL reports, PROJECT_TRUTH.

Stdlib only. Does not import team.py or locks.py.

Missing production/team/departments.json means allow (older sandboxes stay unchanged).
A file that exists but is not valid JSON raises ValueError on decide and on validate.
"""
import datetime as dt
import hashlib
import json
import os
import re
import time

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
TASK_RE = re.compile(r"^TK-\d{4}$")
TRUTH_FILE = "PROJECT_TRUTH.md"
TRUTH_DIR = "production/truth/"
WUGIEL_HOME = "production/wugiel/"
PRODUCT_PREFIXES = (
    "Source/", "src/", "Content/", "design/", "Config/", "docs/architecture/",
)
ORG_REL = os.path.join("production", "team", "departments.json")


def utcnow():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def org_path(root):
    return os.path.join(root, ORG_REL)


def load_org(root):
    """Return the org dict, None when the file is absent. Raises ValueError when it is unreadable."""
    fp = org_path(root)
    if not os.path.isfile(fp):
        return None
    try:
        with open(fp, encoding="utf-8") as f:
            doc = json.loads(f.read().lstrip("\ufeff"))
    except (OSError, ValueError) as e:
        raise ValueError("production/team/departments.json is not valid JSON (%s)" % e)
    if not isinstance(doc, dict) or not isinstance(doc.get("departments"), dict):
        raise ValueError("production/team/departments.json must be an object with departments")
    return doc


def load_agents(root):
    fp = os.path.join(root, "production", "team", "hierarchy.json")
    if not os.path.isfile(fp):
        return {}
    try:
        with open(fp, encoding="utf-8") as f:
            doc = json.loads(f.read().lstrip("\ufeff"))
    except (OSError, ValueError):
        return {}
    agents = doc.get("agents") if isinstance(doc, dict) else None
    return agents if isinstance(agents, dict) else {}


def department_of(org, agent):
    if not org:
        return None
    for key, dep in org.get("departments", {}).items():
        if isinstance(dep, dict) and agent in (dep.get("members") or []):
            return key
    return None


def norm_rel(rel):
    rel = (rel or "").replace("\\", "/").lstrip("/")
    if rel.startswith("./"):
        rel = rel[2:]
    parts = []
    for p in rel.split("/"):
        if p in ("", "."):
            continue
        if p == "..":
            raise ValueError("path escapes the project: %s" % rel)
        parts.append(p)
    return "/".join(parts)


def is_truth(rel):
    return rel == TRUTH_FILE or rel.startswith(TRUTH_DIR)


def is_product(rel):
    return any(rel == p[:-1] or rel.startswith(p) for p in PRODUCT_PREFIXES)


def decide(root, agent, rel):
    """allow or forbid. Missing departments.json is allow. Unreadable JSON raises ValueError."""
    rel = norm_rel(rel)
    org = load_org(root)
    if not org:
        return {"verdict": "allow", "rule": None, "path": rel, "reason": "no-org"}
    directorate = set(org.get("directorate") or [])
    dept = department_of(org, agent)
    if is_truth(rel) and agent not in directorate and agent != "user":
        return {
            "verdict": "forbid", "rule": "truth-directorate-only", "path": rel,
            "detail": "PROJECT_TRUTH.md and production/truth/ are edited by the project directorate",
        }
    if rel.startswith(WUGIEL_HOME) and dept != "wugiel":
        return {
            "verdict": "forbid", "rule": "wugiel-reports-are-wugiels", "path": rel,
            "detail": "WuGieL reports are written by wugiel and read by the directorate",
        }
    if dept == "wugiel" and is_product(rel):
        return {
            "verdict": "forbid", "rule": "wugiel-does-not-patch", "path": rel,
            "detail": "WuGieL checks results and reports to the directorate. It does not edit product, design, or architecture files",
        }
    return {"verdict": "allow", "rule": None, "path": rel, "reason": "ok"}


def explain(dec):
    if dec.get("verdict") == "allow":
        return "ALLOW %s" % (dec.get("path") or "")
    return "FORBID %s: %s" % (dec.get("rule") or "governance", dec.get("detail") or dec.get("path") or "")


def validate_org(root, agents):
    """Errors for departments.json. An absent file is valid."""
    fp = org_path(root)
    if not os.path.isfile(fp):
        return []
    try:
        org = load_org(root)
    except ValueError as e:
        return [str(e)]
    err = []
    directorate = org.get("directorate")
    if not isinstance(directorate, list) or not directorate:
        return ["departments.json: directorate must be a non-empty list"]
    tier1 = {n for n, v in agents.items() if isinstance(v, dict) and v.get("tier") == 1}
    if set(directorate) != tier1:
        err.append("departments.json: directorate must be exactly the tier-1 agents (%s)" % ", ".join(sorted(tier1)))
    chair = org.get("chair")
    if chair not in directorate:
        err.append("departments.json: chair must be a directorate member")
    if org.get("wugiel_reports_to") != chair:
        err.append("departments.json: wugiel_reports_to must be the chair")
    seen = {}
    departments = org.get("departments") or {}
    for key, dep in departments.items():
        if not isinstance(dep, dict):
            err.append("departments.json: %s is not an object" % key)
            continue
        members = dep.get("members")
        if not isinstance(members, list) or not members:
            err.append("departments.json: %s has no members" % key)
            continue
        if dep.get("lead") not in members:
            err.append("departments.json: %s lead is not a member" % key)
        for m in members:
            if m in seen:
                err.append("departments.json: %s is in both %s and %s" % (m, seen[m], key))
            else:
                seen[m] = key
            if m not in agents:
                err.append("departments.json: %s lists unknown agent %s" % (key, m))
    for n in agents:
        if n not in seen:
            err.append("departments.json: %s is in no department" % n)
    independent = org.get("independent_of") or []
    if not isinstance(independent, list):
        err.append("departments.json: independent_of must be a list")
        independent = []
    for key in independent:
        if key not in departments:
            err.append("departments.json: independent_of names unknown department %s" % key)
    w = agents.get("wugiel")
    if not isinstance(w, dict):
        err.append("wugiel: missing from hierarchy")
    else:
        boss = (w.get("reports_to") or [None])[0]
        if boss != org.get("wugiel_reports_to"):
            err.append("wugiel: reports_to must be the directorate chair (%s)" % org.get("wugiel_reports_to"))
        if seen.get(boss) in independent or seen.get(boss) in ("technical", "gameplay", "quality"):
            err.append("wugiel: reports_to %s is a programmer, gameplay, or quality lead" % boss)
        if w.get("reviewer") not in (directorate or []):
            err.append("wugiel: reviewer must be a directorate member")
        if seen.get("wugiel") != "wugiel":
            err.append("wugiel: must sit in the wugiel department, not under programmers")
        members = (departments.get("wugiel") or {}).get("members") or []
        if members != ["wugiel"]:
            err.append("wugiel: the department has one member, wugiel")
    for must in ("audio-director", "sound-designer"):
        if must in agents and seen.get(must) != "audio":
            err.append("%s stays in the audio department" % must)
    return err


def known_agent(root, name):
    if name == "user":
        return True
    if not name or not NAME_RE.match(name):
        return False
    agents = load_agents(root)
    if agents:
        return name in agents
    return True


def _tasks_dir(root):
    d = os.path.join(root, "production", "tasks")
    os.makedirs(d, exist_ok=True)
    return d


def _with_task_lock(root):
    d = _tasks_dir(root)
    fp = os.path.join(d, ".write.lck")
    if os.path.isfile(fp):
        try:
            if time.time() - os.path.getmtime(fp) > 30:
                os.remove(fp)
        except OSError:
            pass
    for _ in range(50):
        try:
            fd = os.open(fp, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            return d, fp
        except FileExistsError:
            time.sleep(0.02)
    raise OSError("production/tasks/.write.lck is busy")


def _unlock(fp):
    try:
        os.remove(fp)
    except OSError:
        pass


def _read_task(fp):
    with open(fp, encoding="utf-8") as f:
        doc = json.loads(f.read())
    if not isinstance(doc, dict):
        raise ValueError("task file is not an object")
    return doc


def _write_task(fp, doc):
    tmp = fp + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, fp)


def list_tasks(root):
    d = os.path.join(root, "production", "tasks")
    out = []
    if not os.path.isdir(d):
        return out
    for n in sorted(os.listdir(d)):
        if TASK_RE.match(n[:-5] if n.endswith(".json") else ""):
            try:
                out.append(_read_task(os.path.join(d, n)))
            except (OSError, ValueError):
                continue
    return out


def task_path(root, tid):
    return os.path.join(root, "production", "tasks", tid + ".json")


def task_exists(root, tid):
    return os.path.isfile(task_path(root, tid))


def _dep_status(root, tid, seen=None):
    seen = seen or set()
    if tid in seen:
        return "cycle"
    seen.add(tid)
    if not task_exists(root, tid):
        return "missing"
    try:
        doc = _read_task(task_path(root, tid))
    except (OSError, ValueError):
        return "missing"
    return doc.get("status") or "missing"


def _deps_done(root, doc):
    waiting = []
    for dep in doc.get("depends_on") or []:
        st = _dep_status(root, dep)
        if st != "done":
            waiting.append(dep)
    return waiting


def _split_acceptance(items):
    out = []
    for raw in items or []:
        for part in str(raw).split("|"):
            part = " ".join(part.split())
            if part:
                out.append(part)
    return out


def task_new(root, owner, reviewer, title, acceptance, depends):
    title = " ".join((title or "").split())
    if not title:
        return 2, "task new needs --title", None
    if not known_agent(root, owner):
        return 2, "task new needs a known --owner", None
    if not known_agent(root, reviewer):
        return 2, "task new needs a known --reviewer", None
    if owner == reviewer:
        return 2, "reviewer must not be the owner", None
    criteria = _split_acceptance(acceptance)
    if not criteria:
        return 2, "task new needs at least one --acceptance criterion", None
    deps = []
    for raw in (depends or "").split(","):
        raw = raw.strip()
        if not raw:
            continue
        if not TASK_RE.match(raw):
            return 2, "depends_on must be TK-NNNN ids", None
        if raw in deps:
            continue
        deps.append(raw)
    d, lock = _with_task_lock(root)
    try:
        for dep in deps:
            if not os.path.isfile(os.path.join(d, dep + ".json")):
                return 2, "unknown dependency %s" % dep, None
        n = 1
        for name in os.listdir(d):
            m = re.match(r"TK-(\d{4})\.json$", name)
            if m:
                n = max(n, int(m.group(1)) + 1)
        status = "ready"
        for dep in deps:
            if _read_task(os.path.join(d, dep + ".json")).get("status") != "done":
                status = "blocked"
                break
        doc = {
            "id": "TK-%04d" % n,
            "title": title,
            "owner": owner,
            "reviewer": reviewer,
            "acceptance": criteria,
            "depends_on": deps,
            "status": status,
            "created": iso(utcnow()),
            "accepted_by": "",
            "finished_by": "",
        }
        fp = os.path.join(d, doc["id"] + ".json")
        _write_task(fp, doc)
        return 0, "%s %s owner=%s reviewer=%s" % (doc["id"], status, owner, reviewer), doc["id"]
    finally:
        _unlock(lock)


def _load_one(root, tid):
    if not tid or not TASK_RE.match(tid):
        return None, 2, "need a TK-NNNN id"
    fp = task_path(root, tid)
    if not os.path.isfile(fp):
        return None, 2, "unknown task %s" % tid
    try:
        return _read_task(fp), 0, ""
    except (OSError, ValueError) as e:
        return None, 2, "unreadable task %s (%s)" % (tid, e)


def task_accept(root, tid, by):
    d, lock = _with_task_lock(root)
    try:
        doc, rc, msg = _load_one(root, tid)
        if rc:
            return rc, msg, []
        if doc.get("status") == "done":
            return 1, "BLOCKED %s: already done" % tid, []
        if by != doc.get("reviewer"):
            return 1, "BLOCKED %s: only reviewer %s can accept" % (tid, doc.get("reviewer")), []
        waiting = _deps_done(root, doc)
        if waiting:
            doc["status"] = "blocked"
            _write_task(task_path(root, tid), doc)
            return 1, "BLOCKED %s: depends on %s which is not done" % (tid, ", ".join(waiting)), []
        if doc.get("status") == "accepted":
            return 0, "accepted %s (already)" % tid, []
        doc["status"] = "accepted"
        doc["accepted_by"] = by
        _write_task(task_path(root, tid), doc)
        return 0, "accepted %s by %s" % (tid, by), []
    finally:
        _unlock(lock)


def _unblock(root, finished_id):
    moved = []
    d = _tasks_dir(root)
    for name in sorted(os.listdir(d)):
        if not name.endswith(".json") or not name.startswith("TK-"):
            continue
        fp = os.path.join(d, name)
        try:
            doc = _read_task(fp)
        except (OSError, ValueError):
            continue
        if doc.get("status") != "blocked":
            continue
        if finished_id not in (doc.get("depends_on") or []):
            continue
        if _deps_done(root, doc):
            continue
        doc["status"] = "ready"
        _write_task(fp, doc)
        moved.append(doc["id"])
    return moved


def task_finish(root, tid, by):
    d, lock = _with_task_lock(root)
    try:
        doc, rc, msg = _load_one(root, tid)
        if rc:
            return rc, msg, []
        if doc.get("status") == "done":
            return 0, "done %s (already); unblocked: none" % tid, []
        if by != doc.get("owner"):
            return 1, "BLOCKED %s: only owner %s can finish" % (tid, doc.get("owner")), []
        waiting = _deps_done(root, doc)
        if waiting:
            doc["status"] = "blocked"
            _write_task(task_path(root, tid), doc)
            return 1, "BLOCKED %s: depends on %s which is not done" % (tid, ", ".join(waiting)), []
        if doc.get("status") != "accepted":
            return 1, "BLOCKED %s: reviewer has not accepted" % tid, []
        doc["status"] = "done"
        doc["finished_by"] = by
        _write_task(task_path(root, tid), doc)
        moved = _unblock(root, tid)
        listed = " ".join(moved) if moved else "none"
        return 0, "done %s; unblocked: %s" % (tid, listed), moved
    finally:
        _unlock(lock)


def _doc_names(root, folder):
    d = os.path.join(root, "production", folder)
    if not os.path.isdir(d):
        return d, []
    return d, [n for n in os.listdir(d) if n.endswith(".md")]


def match_name(names, ident):
    if not ident:
        return None
    exact = []
    for n in names:
        stem = n[:-3]
        if stem == ident or stem.startswith(ident + "-"):
            exact.append(n)
    if len(exact) == 1:
        return exact[0]
    return None


def _front_matter(text):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n?(.*)\Z", text, re.S)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"')
    return fm, m.group(2)


def propose_gap(root, gap_id, by, text):
    text = " ".join((text or "").split())
    if not text or len(text) > 500:
        return 2, "proposal text must be 1..500 characters"
    if by and not known_agent(root, by):
        return 2, "unknown --by %s" % by
    d, names = _doc_names(root, "gaps")
    name = match_name(names, gap_id)
    if not name:
        return 2, "need one matching gap id"
    fp = os.path.join(d, name)
    with open(fp, encoding="utf-8") as f:
        raw = f.read()
    fm, _body = _front_matter(raw)
    status = fm.get("status") or "open"
    if status in ("filled", "wontfill"):
        return 1, "a proposal does not fill or reopen a closed gap"
    line = "- (%s) %s" % (by or "user", text)
    if "## Resolution" in raw:
        raw = raw.replace("## Resolution", line + "\n\n## Resolution", 1)
    else:
        raw = raw.rstrip() + "\n" + line + "\n"
    with open(fp, "w", encoding="utf-8", newline="\n") as f:
        f.write(raw)
    return 0, "proposed %s (status stays %s)" % (name[:-3], status)


def source_ok(root, source):
    source = (source or "").strip()
    if not source:
        return False, "gap set filled needs --source user or an existing repo path. A proposal is not a fact."
    if source == "user":
        return True, "user"
    if " " in source or "\n" in source:
        return False, "source must be user or a repo path, not a sentence"
    try:
        rel = norm_rel(source)
    except ValueError as e:
        return False, str(e)
    full = os.path.realpath(os.path.join(root, rel))
    root_real = os.path.realpath(root)
    if full != root_real and not full.startswith(root_real + os.sep):
        return False, "source escapes the project"
    if not os.path.exists(full):
        return False, "source path does not exist: %s" % rel
    return True, rel


def file_hash(path):
    with open(path, "rb") as f:
        data = f.read().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def approval_path(root):
    return os.path.join(root, "production", "truth", "approval.json")


def truth_check(root):
    doc = os.path.join(root, TRUTH_FILE)
    appr = approval_path(root)
    if not os.path.isfile(doc):
        return 1, "PROJECT_TRUTH.md is missing"
    if not os.path.isfile(appr):
        return 1, "production/truth/approval.json is missing"
    try:
        with open(appr, encoding="utf-8") as f:
            meta = json.loads(f.read())
    except (OSError, ValueError) as e:
        return 1, "approval.json is unreadable (%s)" % e
    got = file_hash(doc)
    if meta.get("sha256") != got:
        return 1, "PROJECT_TRUTH.md does not match the approved hash"
    return 0, "PROJECT_TRUTH.md matches the approved hash"


def can_approve(root, who):
    if who == "user":
        return True
    org = None
    try:
        org = load_org(root)
    except ValueError:
        return False
    if not org:
        return False
    return who in (org.get("directorate") or [])


def truth_approve(root, who):
    if not can_approve(root, who):
        return 1, "only the directorate or user can approve PROJECT_TRUTH.md"
    doc = os.path.join(root, TRUTH_FILE)
    if not os.path.isfile(doc):
        return 1, "PROJECT_TRUTH.md is missing"
    dest = approval_path(root)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    meta = {
        "document": TRUTH_FILE,
        "sha256": file_hash(doc),
        "approved_by": who,
        "approved_at": iso(utcnow()),
        "note": "Jedyna zatwierdzona wersja. Propozycja, luka i dziennik nie są prawdą, dopóki ten skrót się zgadza.",
    }
    tmp = dest + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, dest)
    return 0, "approved PROJECT_TRUTH.md by %s" % who


def truth_line(root):
    try:
        rc, msg = truth_check(root)
    except OSError as e:
        return "unreadable (%s)" % e
    return "approved" if rc == 0 else msg


def write_report(root, scenario, defect, proposals):
    try:
        org = load_org(root)
    except ValueError as e:
        return 2, str(e), None
    if not org:
        return 2, "production/team/departments.json is missing", None
    recipients = list(org.get("directorate") or [])
    if not recipients:
        return 2, "directorate is empty", None
    scenario = " ".join((scenario or "").split())
    defect = " ".join((defect or "").split())
    if not scenario or not defect:
        return 2, "wugiel report needs --scenario and --defect", None
    clean = []
    for raw in proposals or []:
        text = " ".join(str(raw).split())
        if text:
            clean.append(text)
    if len(clean) != 4:
        return 1, "WuGieL report needs exactly 4 proposals (got %d)" % len(clean), None
    for text in clean:
        if len(text) > 500:
            return 2, "each proposal must be at most 500 characters", None
    d = os.path.join(root, "production", "wugiel")
    os.makedirs(d, exist_ok=True)
    n = 1
    for name in os.listdir(d):
        m = re.match(r"WG-(\d{4})\.json$", name)
        if m:
            n = max(n, int(m.group(1)) + 1)
    ident = "WG-%04d" % n
    doc = {
        "id": ident,
        "from": "wugiel",
        "to": recipients,
        "scenario": scenario,
        "defect": defect,
        "proposals": clean,
        "created": iso(utcnow()),
        "note": "Cztery propozycje naprawy. Nie są faktami i nie są łatami.",
    }
    fp = os.path.join(d, ident + ".json")
    fd = os.open(fp, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write("\n")
    lines = [
        "# %s" % ident,
        "",
        "Od: wugiel",
        "Do: " + ", ".join(recipients),
        "",
        "Wynik idzie do dyrekcji projektu. Nie do programisty, którego rezultat był sprawdzany.",
        "",
        "## Scenariusz",
        "",
        scenario,
        "",
        "## Defekt",
        "",
        defect,
        "",
        "## Cztery propozycje naprawy",
        "",
    ]
    for i, text in enumerate(clean, 1):
        lines.append("%d. %s" % (i, text))
    lines += ["", "Propozycje nie są faktami i nie wchodzą do PROJECT_TRUTH.md.", ""]
    with open(os.path.join(d, ident + ".md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    return 0, ident, doc
