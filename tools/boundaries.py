#!/usr/bin/env python3
"""boundaries.py - responsibility boundaries for the team system (stdlib only).

Owns are authority. These rules are the hard edge around two crossings:

- discipline ``cpp`` must not write story documentation (``design/narrative/``)
- discipline ``npc`` / ``ai-programmer`` must not write audio paths until
  ``audio-director`` grants an agreement

Every refusal, request, grant, refusal and agreed write is appended to
``production/impacts/`` so ``technical-director`` sees the effect on the
whole project, including writes that never landed.

``team.py boundary`` is the CLI. ``locks.py acquire`` and the PreToolUse
guard call ``decide`` / ``record``. See docs/TEAM-SYSTEM-SPEC.md section 19.
"""
import contextlib
import datetime as dt
import json
import os
import re
import time
import uuid

ENC = "utf-8"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
DISCIPLINES = ("cpp", "npc")
KINDS = ("forbid", "agree")
AGREE_TTL_H = 72
VERDICTS = ("forbid", "needs-agreement", "requested", "granted", "refused", "write")


def utcnow():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    try:
        return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except (TypeError, ValueError):
        return None


def one_line(s, n=400):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s[:n]


def _read(fp):
    with open(fp, encoding=ENC) as f:
        return f.read()


def _load_json(fp):
    with open(fp, encoding=ENC) as f:
        return json.loads(f.read().lstrip("\ufeff"))


def _dump(fp, obj):
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    tmp = "%s.%s.tmp" % (fp, uuid.uuid4().hex[:8])
    with open(tmp, "w", encoding=ENC, newline="\n") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, fp)


@contextlib.contextmanager
def hold(root, wait=8.0):
    """One mutex for impact ids and agreement ids."""
    d = os.path.join(root, "production", "impacts")
    os.makedirs(d, exist_ok=True)
    g = os.path.join(d, ".write.lck")
    end = time.time() + wait
    while True:
        try:
            os.close(os.open(g, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            break
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(g) > 30:
                    os.remove(g)
                    continue
            except OSError:
                pass
            if time.time() > end:
                raise OSError("timeout waiting for %s" % g)
            time.sleep(0.03)
    try:
        yield
    finally:
        try:
            os.remove(g)
        except OSError:
            pass


def rules_path(root):
    return os.path.join(root, "production", "team", "boundaries.json")


def load_rules(root):
    """Return the rules list. Missing file => []. Invalid JSON => ValueError."""
    fp = rules_path(root)
    if not os.path.isfile(fp):
        return []
    try:
        doc = _load_json(fp)
    except (OSError, ValueError) as e:
        raise ValueError("production/team/boundaries.json is not valid JSON (%s)" % e)
    if not isinstance(doc, dict) or not isinstance(doc.get("rules"), list):
        raise ValueError("production/team/boundaries.json must be an object with a rules list")
    return doc["rules"]


def load_hierarchy(root):
    fp = os.path.join(root, "production", "team", "hierarchy.json")
    if not os.path.isfile(fp):
        return {}
    try:
        doc = _load_json(fp)
    except (OSError, ValueError):
        return {}
    agents = doc.get("agents") if isinstance(doc, dict) else None
    return agents if isinstance(agents, dict) else {}


def disciplines_of(root, agent):
    raw = load_hierarchy(root).get(agent, {}).get("discipline")
    if isinstance(raw, str) and raw:
        return [raw]
    if isinstance(raw, list):
        return [x for x in raw if isinstance(x, str) and x]
    return []


def norm_rel(path):
    path = str(path or "").replace("\\", "/").strip()
    if not path or "\0" in path:
        raise ValueError("empty or invalid path")
    parts = []
    for part in path.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            raise ValueError("path escapes the project: " + path)
        parts.append(part)
    if not parts:
        raise ValueError("refusing the project root")
    return "/".join(parts)


def under(prefix, rel):
    """True when rel is prefix or a file below it. ``design/narrative`` does not cover ``design/narrative-old``."""
    try:
        prefix, rel = norm_rel(prefix), norm_rel(rel)
    except ValueError:
        return False
    return rel == prefix or rel.startswith(prefix + "/")


def _matches_agent(rule, agent, discs):
    names = rule.get("agents") or []
    want = rule.get("disciplines") or []
    if agent in names:
        return True
    return any(d in want for d in discs)


def rules_for(root, agent, rel=None):
    discs = disciplines_of(root, agent)
    out = []
    for rule in load_rules(root):
        if not isinstance(rule, dict):
            continue
        if not _matches_agent(rule, agent, discs):
            continue
        if rel is not None and not any(under(p, rel) for p in (rule.get("paths") or []) if isinstance(p, str)):
            continue
        out.append(rule)
    return out


def _agreements_dir(root):
    return os.path.join(root, "production", "agreements")


def _impacts_dir(root):
    return os.path.join(root, "production", "impacts")


def list_json(directory, prefix):
    out = []
    if not os.path.isdir(directory):
        return out
    for name in sorted(os.listdir(directory)):
        if not (name.startswith(prefix + "-") and name.endswith(".json")):
            continue
        fp = os.path.join(directory, name)
        try:
            doc = _load_json(fp)
        except (OSError, ValueError):
            continue
        if isinstance(doc, dict):
            doc["_file"] = name
            out.append(doc)
    return out


def load_agreements(root):
    return list_json(_agreements_dir(root), "AG")


def load_impacts(root):
    return list_json(_impacts_dir(root), "IM")


def _expired(doc, now=None):
    exp = parse_iso(doc.get("expires") or "")
    if exp is None:
        return False
    return exp <= (now or utcnow())


def grant_for(root, agent, rel, rule):
    now = utcnow()
    for ag in load_agreements(root):
        if ag.get("status") != "granted" or ag.get("from") != agent or ag.get("rule") != rule.get("id"):
            continue
        if _expired(ag, now):
            continue
        scope = ag.get("path") or ""
        if isinstance(scope, str) and under(scope, rel):
            return ag
    return None


def decide(root, agent, rel):
    """Return a decision dict. verdict is allow, forbid, or needs-agreement.

    Raises ValueError when boundaries.json exists but is unreadable, or when
    the path is unsafe. A missing file is allow (older projects stay unchanged).
    """
    rel = norm_rel(rel)
    hits = rules_for(root, agent, rel)
    forbids = [r for r in hits if r.get("kind") == "forbid"]
    if forbids:
        return {"verdict": "forbid", "rule": forbids[0], "path": rel, "via": None}
    agrees = [r for r in hits if r.get("kind") == "agree"]
    for rule in agrees:
        ag = grant_for(root, agent, rel, rule)
        if ag:
            return {"verdict": "allow", "rule": rule, "path": rel, "via": "agreement", "agreement": ag.get("id")}
    if agrees:
        return {"verdict": "needs-agreement", "rule": agrees[0], "path": rel, "via": None}
    return {"verdict": "allow", "rule": None, "path": rel, "via": None}


def explain(dec, agent):
    rel = dec.get("path") or ""
    rule = dec.get("rule") or {}
    if dec.get("verdict") == "forbid":
        owners = ", ".join(rule.get("counterparty") or []) or "narrative-director"
        return ("FORBIDDEN %s — %s Właściciel: %s. Skutek dla projektu (widzi technical-director): %s "
                "Tablica: production/impacts/_BOARD.md") % (rel, rule.get("reason") or "", owners, rule.get("project_effect") or "")
    if dec.get("verdict") == "needs-agreement":
        who = (rule.get("counterparty") or ["audio-director"])[0]
        return ("AGREEMENT %s — %s Polecenie: python tools/team.py boundary request --from %s --with %s "
                "--path %s --task <id> --summary \"...\". Skutek dla projektu: %s") % (
                    rel, rule.get("reason") or "", agent, who, rel, rule.get("project_effect") or "")
    if dec.get("via") == "agreement":
        return "ALLOWED %s — uzgodnienie %s obejmuje tę ścieżkę." % (rel, dec.get("agreement"))
    return "ALLOWED %s" % rel


def _next_id(directory, prefix):
    n = 0
    if os.path.isdir(directory):
        for name in os.listdir(directory):
            m = re.match(r"^%s-(\d+)" % prefix, name)
            if m:
                n = max(n, int(m.group(1)))
    return "%s-%04d" % (prefix, n + 1)


def _same_day(a, b):
    return (a or "")[:10] == (b or "")[:10] and len(a or "") >= 10


def _find_dup(root, agent, path, rule_id, verdict, task, now):
    for row in load_impacts(root):
        if (row.get("agent") == agent and row.get("path") == path and row.get("rule") == rule_id
                and row.get("verdict") == verdict and row.get("task") == task
                and _same_day(row.get("at"), iso(now))):
            return row
    return None


def _slug(s, n=28):
    s = re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")
    return (s[:n] or "note").strip("-") or "note"


def drop_notice(root, sender, recipients, subject, body, ref):
    """Write an unread inbox note when that workspace already exists. Never creates a workspace."""
    if not NAME_RE.match(sender or ""):
        return []
    stamp = utcnow().strftime("%Y%m%dT%H%M%SZ")
    fn = "%s-%s-%s.md" % (stamp, sender, _slug(subject))
    fm = "---\n" + "".join("%s: %s\n" % kv for kv in (
        ("from", sender), ("to", ",".join(recipients)), ("subject", one_line(subject, 120)),
        ("kind", "boundary"), ("ref", ref or "-"),
        ("created", dt.datetime.now().strftime("%Y-%m-%d %H:%M")), ("status", "unread"))) + "---\n"
    text = fm + "\n" + body.rstrip() + "\n"
    sent = []
    for r in recipients:
        if not NAME_RE.match(r):
            continue
        inbox = os.path.join(root, "production", "team", r, "inbox")
        if not os.path.isdir(inbox):
            continue
        dest = os.path.join(inbox, fn)
        if os.path.exists(dest):
            dest = os.path.join(inbox, "%s-%s.md" % (fn[:-3], uuid.uuid4().hex[:4]))
        with open(dest, "w", encoding=ENC, newline="\n") as f:
            f.write(text)
        sent.append(r)
    outbox = os.path.join(root, "production", "team", sender, "outbox")
    if os.path.isdir(outbox):
        with open(os.path.join(outbox, fn), "w", encoding=ENC, newline="\n") as f:
            f.write(text)
    return sent


def render_board(root):
    rows = sorted(load_impacts(root), key=lambda r: r.get("at") or "", reverse=True)
    lines = [
        "# Skutki zmian przekraczających granice",
        "",
        "Czyta to Kierownik techniczny (`technical-director`). Tablica nie jest zgodą na edycję.",
        "",
        "- Agent od C++ (dyscyplina `cpp`) nie zapisuje `design/narrative/`. Próba zostaje w tej tablicy, dokument fabuły nie.",
        "- Agent AI NPC nie zapisuje ścieżek audio, dopóki `audio-director` nie uzgodni (`python tools/team.py boundary grant`).",
        "- Skutek jest opisany dla całego projektu także wtedy, gdy zapis został zatrzymany.",
        "",
    ]
    if not rows:
        lines.append("Brak zdarzeń.")
        lines.append("")
        return "\n".join(lines)
    lines.append("| Czas (UTC) | Werdykt | Agent | Ścieżka | Skutek dla całego projektu |")
    lines.append("|---|---|---|---|---|")
    for row in rows:
        effect = one_line(row.get("project_effect") or "")
        summary = one_line(row.get("summary") or "")
        if summary:
            effect = effect + " — " + summary
        lines.append("| %s | %s | `%s` | `%s` | %s |" % (
            row.get("at") or "", row.get("verdict") or "", row.get("agent") or "",
            row.get("path") or "", effect.replace("|", "/")))
    lines.append("")
    open_req = [a for a in load_agreements(root) if a.get("status") == "requested"]
    if open_req:
        lines.append("## Czeka na uzgodnienie")
        lines.append("")
        for ag in open_req:
            lines.append("- `%s` — `%s` prosi `%s` o `%s` (zadanie %s). %s" % (
                ag.get("id"), ag.get("from"), ag.get("with"), ag.get("path"),
                ag.get("task") or "-", one_line(ag.get("summary") or "")))
        lines.append("")
    return "\n".join(lines)


def write_board(root):
    text = render_board(root)
    fp = os.path.join(_impacts_dir(root), "_BOARD.md")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    tmp = fp + "." + uuid.uuid4().hex[:8] + ".tmp"
    with open(tmp, "w", encoding=ENC, newline="\n") as f:
        f.write(text)
    os.replace(tmp, fp)
    return text


def record(root, agent, rel, verdict, rule, task="-", summary="", agreement="", notify=True):
    """Append one impact (deduped per UTC day / agent / path / rule / verdict / task) and refresh the board."""
    rel = norm_rel(rel)
    if verdict not in VERDICTS:
        raise ValueError("unknown verdict %s" % verdict)
    rule = rule or {}
    now = utcnow()
    task = one_line(task or "-", 80) or "-"
    with hold(root):
        dup = _find_dup(root, agent, rel, rule.get("id") or "", verdict, task, now)
        if dup:
            write_board(root)
            return dup
        directory = _impacts_dir(root)
        os.makedirs(directory, exist_ok=True)
        ident = _next_id(directory, "IM")
        doc = {
            "id": ident,
            "at": iso(now),
            "agent": agent,
            "path": rel,
            "rule": rule.get("id") or "",
            "verdict": verdict,
            "task": task,
            "summary": one_line(summary),
            "agreement": agreement or "",
            "affected": list(rule.get("affected") or []),
            "project_effect": one_line(rule.get("project_effect") or "", 600),
            "reason": one_line(rule.get("reason") or "", 400),
        }
        _dump(os.path.join(directory, ident + ".json"), doc)
        write_board(root)
    if notify:
        targets = [t for t in (rule.get("notify") or ["technical-director"]) if t != agent]
        if "technical-director" not in targets:
            targets.append("technical-director")
        body = "\n".join([
            "Werdykt: %s" % verdict,
            "Ścieżka: %s" % rel,
            "Zadanie: %s" % task,
            "Reguła: %s" % (rule.get("id") or "-"),
            "",
            doc["reason"],
            "",
            "Skutek dla całego projektu:",
            doc["project_effect"],
            "",
            "Tablica: production/impacts/_BOARD.md",
        ])
        drop_notice(root, agent, targets, "Granica %s %s" % (verdict, rel), body, ident)
    return doc


def note_decision(root, agent, rel, dec, task="-"):
    """Record a lock/guard outcome. Plain allows are not events. An agreed write is."""
    verdict = dec.get("verdict")
    if verdict == "allow" and dec.get("via") != "agreement":
        return None
    if verdict == "allow":
        verdict = "write"
    return record(root, agent, dec.get("path") or rel, verdict, dec.get("rule"), task=task,
                  agreement=dec.get("agreement") or "")


def _rule_by_id(root, ident):
    for rule in load_rules(root):
        if isinstance(rule, dict) and rule.get("id") == ident:
            return rule
    return None


def request_agreement(root, agent, counterparty, path, task, summary):
    path = norm_rel(path)
    summary = one_line(summary)
    if not summary:
        raise ValueError("summary is required")
    if not NAME_RE.match(agent) or not NAME_RE.match(counterparty):
        raise ValueError("agent name is invalid")
    if agent == counterparty:
        raise ValueError("an agent cannot agree with itself")
    hits = [r for r in rules_for(root, agent, path) if r.get("kind") == "agree"]
    if not hits:
        raise ValueError("%s has no agreement rule on %s" % (agent, path))
    rule = hits[0]
    if counterparty not in (rule.get("counterparty") or []):
        raise ValueError("%s is not a counterparty for %s (expected %s)" % (
            counterparty, rule.get("id"), ", ".join(rule.get("counterparty") or [])))
    with hold(root):
        for ag in load_agreements(root):
            if (ag.get("status") == "requested" and ag.get("from") == agent and ag.get("rule") == rule.get("id")
                    and ag.get("path") == path and ag.get("with") == counterparty):
                return ag, False
        directory = _agreements_dir(root)
        os.makedirs(directory, exist_ok=True)
        ident = _next_id(directory, "AG")
        doc = {
            "id": ident, "rule": rule.get("id"), "from": agent, "with": counterparty,
            "path": path, "task": one_line(task or "-", 80) or "-", "summary": summary,
            "status": "requested", "requested_at": iso(utcnow()), "decided_at": "", "expires": "",
            "reason": "",
        }
        _dump(os.path.join(directory, ident + ".json"), doc)
    record(root, agent, path, "requested", rule, task=doc["task"], summary=summary, agreement=ident)
    return doc, True


def _load_agreement(root, ident):
    if not re.match(r"^AG-\d+$", ident or ""):
        raise ValueError("agreement id must look like AG-0001")
    fp = os.path.join(_agreements_dir(root), ident + ".json")
    if not os.path.isfile(fp):
        raise ValueError("no such agreement %s" % ident)
    doc = _load_json(fp)
    if not isinstance(doc, dict):
        raise ValueError("agreement %s is unreadable" % ident)
    return fp, doc


def decide_agreement(root, ident, by, status, reason=""):
    if status not in ("granted", "refused"):
        raise ValueError("status must be granted or refused")
    if not NAME_RE.match(by or ""):
        raise ValueError("agent name is invalid")
    with hold(root):
        fp, doc = _load_agreement(root, ident)
        if doc.get("status") != "requested":
            raise ValueError("%s is already %s" % (ident, doc.get("status")))
        if by != doc.get("with"):
            raise ValueError("only %s can decide %s" % (doc.get("with"), ident))
        if by == doc.get("from"):
            raise ValueError("the requester cannot decide their own agreement")
        now = utcnow()
        doc["status"] = status
        doc["decided_at"] = iso(now)
        doc["reason"] = one_line(reason)
        if status == "granted":
            doc["expires"] = iso(now + dt.timedelta(hours=AGREE_TTL_H))
        _dump(fp, doc)
    rule = _rule_by_id(root, doc.get("rule")) or {}
    record(root, doc.get("from") or by, doc.get("path") or "x", status, rule,
           task=doc.get("task") or "-", summary=doc.get("summary") or doc.get("reason") or "",
           agreement=ident, notify=False)
    # The requester and the director both need the outcome. The recorder above
    # would notify the rule's list as if the requester sent it; say it plainly.
    targets = []
    for name in (doc.get("from"), "technical-director"):
        if name and name not in targets and name != by:
            targets.append(name)
    verb = "uzgodnił" if status == "granted" else "odmówił"
    body = "\n".join([
        "%s %s %s dla ścieżki %s." % (by, verb, ident, doc.get("path")),
        "Zadanie: %s" % (doc.get("task") or "-"),
        "Ważne do: %s" % (doc.get("expires") or "-"),
        "",
        one_line(reason) or one_line(doc.get("summary") or ""),
        "",
        "Skutek dla całego projektu:",
        one_line((rule or {}).get("project_effect") or "", 600),
        "",
        "Tablica: production/impacts/_BOARD.md",
    ])
    drop_notice(root, by, targets, "Uzgodnienie %s %s" % (ident, status), body, ident)
    return doc


def summary_line(root):
    try:
        rows = load_impacts(root)
        if not rows:
            return "brak zdarzeń (python tools/team.py boundary impacts)"
        n_forbid = sum(1 for r in rows if r.get("verdict") == "forbid")
        n_open = sum(1 for a in load_agreements(root) if a.get("status") == "requested")
        return "%d zdarzeń, %d zakazów, %d czeka na uzgodnienie (production/impacts/_BOARD.md)" % (
            len(rows), n_forbid, n_open)
    except OSError as e:
        return "nieczytelne (%s)" % e


def readme_lines(root, agent):
    try:
        rules = rules_for(root, agent, None)
    except ValueError:
        return ""
    if not rules:
        if agent == "technical-director" and os.path.isfile(rules_path(root)):
            return ("\n## Project-wide effects\n"
                    "You do not edit story documents or audio on behalf of other agents. "
                    "You read every C++ attempt on `design/narrative/` and every NPC attempt on audio, "
                    "including attempts that were refused: `python tools/team.py boundary impacts` "
                    "(`production/impacts/_BOARD.md`).\n")
        return ""
    lines = ["", "## Responsibility boundaries", ""]
    for rule in rules:
        paths = ", ".join("`%s`" % p for p in rule.get("paths") or [])
        if rule.get("kind") == "forbid":
            lines.append("- **Forbidden** (`%s`): do not edit %s. %s" % (rule.get("id"), paths, rule.get("reason") or ""))
        else:
            who = ", ".join("`%s`" % c for c in rule.get("counterparty") or [])
            lines.append("- **Agreement** (`%s`): do not edit %s until %s grants it (`python tools/team.py boundary grant`)." % (
                rule.get("id"), paths, who))
    lines.append("- Effects on the whole project, including a refused write, go to `technical-director` (`production/impacts/_BOARD.md`).")
    return "\n".join(lines) + "\n"


def _check_path(p, ident):
    if not isinstance(p, str) or not p.strip():
        return "%s: path must be a non-empty string" % ident
    raw = p.replace("\\", "/")
    if raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        return "%s: path must be repo-relative (%s)" % (ident, p)
    try:
        norm_rel(p)
    except ValueError as e:
        return "%s: %s" % (ident, e)
    return None


def validate_doc(root, known_agents):
    """Return (errors, warnings). A missing file is valid (backward compatible)."""
    err, warn = [], []
    fp = rules_path(root)
    if not os.path.isfile(fp):
        return err, warn
    try:
        doc = _load_json(fp)
    except (OSError, ValueError) as e:
        return ["boundaries.json is not valid JSON: %s" % e], warn
    if not isinstance(doc, dict):
        return ["boundaries.json must be an object"], warn
    rules = doc.get("rules")
    if not isinstance(rules, list) or not rules:
        return ["boundaries.json rules must be a non-empty list"], warn
    seen = set()
    agents = load_hierarchy(root)
    for rule in rules:
        if not isinstance(rule, dict):
            err.append("boundaries: each rule must be an object")
            continue
        ident = rule.get("id")
        if not isinstance(ident, str) or not NAME_RE.match(ident):
            err.append("boundaries: rule id %r is invalid" % ident)
            ident = ident or "?"
        elif ident in seen:
            err.append("boundaries: duplicate rule id %s" % ident)
        seen.add(ident)
        if rule.get("kind") not in KINDS:
            err.append("%s: kind must be forbid or agree" % ident)
        discs = rule.get("disciplines") or []
        names = rule.get("agents") or []
        if not isinstance(discs, list) or not isinstance(names, list):
            err.append("%s: disciplines and agents must be lists" % ident)
            discs, names = [], []
        if not discs and not names:
            err.append("%s: name a discipline or an agent" % ident)
        for d in discs:
            if d not in DISCIPLINES:
                err.append("%s: unknown discipline %r (expected %s)" % (ident, d, ", ".join(DISCIPLINES)))
        for n in names:
            if n not in known_agents:
                err.append("%s: unknown agent %s" % (ident, n))
        paths = rule.get("paths")
        if not isinstance(paths, list) or not paths:
            err.append("%s: paths must be a non-empty list" % ident)
        else:
            for p in paths:
                msg = _check_path(p, ident)
                if msg:
                    err.append(msg)
        party = rule.get("counterparty") or []
        if not isinstance(party, list) or any(not isinstance(x, str) for x in party):
            err.append("%s: counterparty must be a list of agent names" % ident)
            party = []
        if rule.get("kind") == "agree" and not party:
            err.append("%s: an agree rule needs a counterparty" % ident)
        for n in party:
            if n not in known_agents:
                err.append("%s: counterparty %s is not an agent" % (ident, n))
        for key in ("reason", "project_effect"):
            if not isinstance(rule.get(key), str) or not rule.get(key).strip():
                err.append("%s: %s must be a non-empty string" % (ident, key))
        affected = rule.get("affected")
        if not isinstance(affected, list) or not affected or any(not isinstance(x, str) or not x for x in affected):
            err.append("%s: affected must be a non-empty list of domain names" % ident)
        notify = rule.get("notify") or []
        if not isinstance(notify, list) or "technical-director" not in notify:
            err.append("%s: notify must include technical-director" % ident)
        for n in notify if isinstance(notify, list) else []:
            if n not in known_agents:
                err.append("%s: notify %s is not an agent" % (ident, n))
    for n, v in agents.items():
        if not isinstance(v, dict) or "discipline" not in v:
            continue
        d = v.get("discipline")
        if not isinstance(d, str) or d not in DISCIPLINES:
            err.append("%s: discipline must be one of %s" % (n, ", ".join(DISCIPLINES)))
            continue
        covered = False
        for rule in rules:
            if isinstance(rule, dict) and (n in (rule.get("agents") or []) or d in (rule.get("disciplines") or [])):
                covered = True
        if not covered:
            warn.append("%s: discipline %s is not covered by any boundary rule" % (n, d))
    return err, warn
