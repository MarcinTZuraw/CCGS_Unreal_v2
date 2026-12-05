#!/usr/bin/env python3
"""step.py - checkpoints, 2-attempt limit and STOP for agent work (stdlib only).
Spec: docs/TEAM-SYSTEM-SPEC.md section 21 (v1.3.0 draft). Same file name and interface as the Godot variant.

  begin <id> --agent A --step "title" [--category C] [--paths p1,p2] [--title T] [--stage S]
                                  start the next step of checkpoint <id> (creates it); precheck: STOP, stage order, toolchain, locks.
                                  Stage order (tools/data_order.py): --stage S, or the stage whose outputs cover --paths, must be
                                  open: the agent owns it, the author's scenario is approved for it and unchanged, PROJECT_TRUTH.md
                                  is approved, every upstream handoff is accepted and stamped with the current scenario version.
                                  Closed => exit 1, reason stage_<cause> (data.problems); no switch. Scenario first: until the whole
                                  scenario is approved every begin is refused except kit-only --paths.
  attempt <id> [--agent A]        register attempt 1 or 2 of the current step (a 3rd call = STOP)
  fail <id> --note TEXT           the attempt failed; the 2nd failure => STOP (gap + journal + production/STOP)
  ok <id> [--files f1,f2] [--evidence p1,p2] [--verify "CMD"] [--note T] [--final]
                                  the step passed: record SHA-256 of the files, close the step (--final closes the task).
                                  Definition of done (v1.3.0 draft): at least one of --files, --evidence (existing files:
                                  test report, log, screenshot) or --verify (a command run here; exit 0 required) - else
                                  exit 2 "no_evidence". --verify non-zero/timeout = exit 1, nothing written. CCGS_DOD=off opts out.
  status [<id>] [--strict]        one checkpoint or the summary; --strict: exit 1 while STOP is active
  stop --reason TEXT [--by A]     manual STOP (production/STOP + gap)
  resume [--id ID] [--by producer|user]
                                  producer only: archive production/STOP, re-open the stopped step with a fresh budget
  verify <id> [--step N]          compare the files recorded by `ok` with the disk (exit 1 on drift)
  validate                        check every production/checkpoints/*.json (exit 2 on invalid data)

Global: --root DIR (also accepted after the sub-command), --json (also accepted before it): stdout is exactly one JSON object
{"ok": bool, "code": int, "message": str, "data": {...}}; without --json the message goes to stdout (ok) or stderr (refused).
Exit codes: 0 ok | 1 refused / attempt limit / STOP active | 2 bad argument or data | 3 not ready (toolchain / login).
Checkpoints: production/checkpoints/<id>.json (id = ^[a-z0-9][a-z0-9-]{0,63}$). STOP file: production/STOP.
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
import time
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locks as L  # noqa: E402
import team as T  # noqa: E402
import toolchain as TC  # noqa: E402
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

ENC = "utf-8"
SPEC = "1.3"
MAX_ATTEMPTS = 2
EXIT_OK, EXIT_REFUSED, EXIT_BAD, EXIT_NOT_READY = 0, 1, 2, 3
CP_STATUSES = ("open", "stopped", "done")
STEP_STATUSES = ("in-progress", "ok", "stopped")
RESULTS = ("pending", "fail", "ok")
MAX_NOTE = 2000
MAX_TITLE = 200
MAX_FILES = 200


class Bad(Exception):
    """Exit 2: bad argument or unusable data."""

    def __init__(self, message, data=None):
        Exception.__init__(self, message)
        self.data = data or {}


class Res(object):
    def __init__(self, ok, code, message, data=None, lines=None):
        self.ok, self.code, self.message = ok, code, message
        self.data = data if data is not None else {}
        self.lines = lines or []


def good(message, data=None, lines=None):
    return Res(True, EXIT_OK, message, data, lines)


def refuse(reason, message, data=None, code=EXIT_REFUSED, lines=None):
    d = {"reason": reason}
    d.update(data or {})
    return Res(False, code, message, d, lines)


# ---------------------------------------------------------------- argument parsing
class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Bad(message)


def not_ready_questions(res):
    """Exit 3 = data missing: data.questions = [{section, check, question, why}] (same shape as gate_precheck / Godot)."""
    checks = res.data.get("checks") or []
    try:
        import gate_precheck as GP
        qs = GP.suggested_questions(checks) if checks else []
    except ImportError:
        qs = []
    if not qs:
        what = res.data.get("reason") or "not_ready"
        qs = [{"section": "production", "check": what,
               "question": "%s What is missing, and how should it be provided?" % res.message.rstrip(),
               "why": "the step cannot start or continue without it (%s)" % what}]
    return qs


def emit(res, as_json, out=None, err=None):
    out = out or sys.stdout
    err = err or sys.stderr
    if res.code == EXIT_NOT_READY and "questions" not in res.data:
        res.data["questions"] = not_ready_questions(res)
        res.lines = list(res.lines) + ["QUESTION for producer [%s]: %s" % (q["section"], q["question"]) for q in res.data["questions"]]
    if as_json:
        print(json.dumps({"ok": res.ok, "code": res.code, "message": res.message, "data": res.data}, ensure_ascii=False), file=out)
        return
    s = out if res.ok else err
    print(res.message, file=s)
    for ln in res.lines:
        print(ln, file=s)


def cli_main(prog, doc, register, argv=None):
    """Shared entry point of step.py and gate_precheck.py (same envelope, same exit codes)."""
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError, ValueError):
            pass
    argv = list(sys.argv[1:] if argv is None else argv)
    want_json = "--json" in argv
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", dest="json")
    common.add_argument("--root", dest="root_sub")
    ap = Parser(prog=prog, description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    ap.add_argument("--json", action="store_true", dest="json_top")
    sub = ap.add_subparsers(dest="cmd", required=True, parser_class=Parser)

    def add(name, fn, *flags):
        s = sub.add_parser(name, parents=[common])
        for f, kw in flags:
            s.add_argument(f, **kw)
        s.set_defaults(fn=fn)
        return s
    register(add)
    try:
        a = ap.parse_args(argv)
        want_json = want_json or a.json or a.json_top
        root = L.find_root(a.root_sub or a.root)
        res = a.fn(a, root)
    except Bad as e:
        res = Res(False, EXIT_BAD, "ERROR: %s" % e, dict({"reason": "bad_argument_or_data"}, **e.data))  # a Bad may carry its own reason (ok without proof: no_evidence)
    except TimeoutError as e:  # checkpoint mutex busy (CCGS_MUTEX_WAIT): nothing was written, retry later
        res = Res(False, EXIT_REFUSED, "REFUSED (busy): %s" % e, {"reason": "busy"})
    except PermissionError as e:
        res = Res(False, EXIT_BAD, "ERROR: %s" % e, {"reason": "not_permitted"})
    except (OSError, ValueError) as e:
        res = Res(False, EXIT_BAD, "ERROR: %s" % e, {"reason": "bad_argument_or_data"})
    emit(res, want_json)
    return res.code


# ---------------------------------------------------------------- small helpers
def now_iso():
    return L.iso(L.utcnow())


def clean_text(s, limit, what, required=True):
    s = T.one_line(s or "")
    if required and not s:
        raise Bad("%s must not be empty" % what)
    if len(s) > limit:
        raise Bad("%s is longer than %d characters" % (what, limit))
    return s


def resolve_agent(a, required=True, root=None):
    ag = getattr(a, "agent", None) or os.environ.get("CCGS_AGENT")
    if not ag:
        if required:
            raise Bad("agent required (--agent or env CCGS_AGENT)")
        return None
    ag = T.check_name(ag)
    # v1.3.0 draft (parity with the Godot edition): a name without .claude/agents/<name>.md is refused, never guessed.
    if root and ag != "user":
        adir = os.path.join(root, ".claude", "agents")
        if os.path.isdir(adir) and not os.path.isfile(os.path.join(adir, ag + ".md")):
            raise Bad("unknown agent %r (no .claude/agents/%s.md); use an existing agent name or 'user'" % (ag, ag))
    return ag


def split_csv(s):
    return [x.strip() for x in (s or "").split(",") if x.strip()]


def parse_paths(root, s, limit=MAX_FILES):
    out = []
    for p in split_csv(s):
        try:
            rel = L.norm_rel(root, p)
        except ValueError as e:
            raise Bad(str(e))
        if rel not in out:
            out.append(rel)
    if len(out) > limit:
        raise Bad("too many paths (max %d)" % limit)
    return out


def sha256_of(fp):
    h = hashlib.sha256()
    for i in range(TC._RETRIES):
        try:
            with open(fp, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            return h.hexdigest()
        except PermissionError:
            if i == TC._RETRIES - 1:
                raise
            h = hashlib.sha256()
            time.sleep(TC._RETRY_SLEEP)


def hash_files(root, rels):
    out = {}
    for rel in rels:
        fp = os.path.join(root, *rel.rstrip("/").split("/"))
        if rel.endswith("/") or os.path.isdir(fp):
            raise Bad("%s is a directory; record files, not directories" % rel)
        if not os.path.isfile(fp):
            raise Bad("file not found: %s" % rel)
        out[rel] = sha256_of(fp)
    return out


def atomic_write(fp, text):
    """UTF-8, LF; temp file in the same directory, flush+fsync, os.replace retried on Windows PermissionError
    (TC._RETRIES x TC._RETRY_SLEEP = 100 x 50 ms). The temp file never survives a failure (write error, full disk, retry exhausted)."""
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    tmp = "%s.%d.%s.tmp" % (fp, os.getpid(), uuid.uuid4().hex[:8])
    try:
        with open(tmp, "w", encoding=ENC, newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        for i in range(TC._RETRIES):
            try:
                os.replace(tmp, fp)
                return
            except PermissionError:  # Windows: target briefly open by a reader / AV scanner / indexer
                if i == TC._RETRIES - 1:
                    raise
                time.sleep(TC._RETRY_SLEEP)
    finally:
        if os.path.exists(tmp):
            L.safe_remove(tmp)


def read_json(fp, what):
    txt = TC._read_text(fp)
    if txt is None:
        return None
    try:
        return json.loads(txt)
    except ValueError as e:
        raise Bad("%s is not valid JSON: %s" % (what, e))


# ---------------------------------------------------------------- checkpoint files
def cp_dir(root):
    return os.path.join(root, "production", "checkpoints")


def cp_file(root, cid):
    return os.path.join(cp_dir(root), cid + ".json")


def stop_file(root):
    return os.path.join(root, "production", "STOP")


def cp_errors(d, cid):
    e = []
    if not isinstance(d, dict):
        return ["not a JSON object"]
    if d.get("id") != cid:
        e.append("id %r does not match the file name %r" % (d.get("id"), cid))
    if d.get("status") not in CP_STATUSES:
        e.append("status %r not in %s" % (d.get("status"), "|".join(CP_STATUSES)))
    if not isinstance(d.get("agent"), str) or not T.NAME_RE.match(d.get("agent")):
        e.append("agent is not a valid name")
    ma = d.get("max_attempts", MAX_ATTEMPTS)
    if not isinstance(ma, int) or isinstance(ma, bool) or not 1 <= ma <= MAX_ATTEMPTS:
        e.append("max_attempts %r not in 1..%d" % (ma, MAX_ATTEMPTS))
    steps = d.get("steps")
    if not isinstance(steps, list):
        return e + ["steps is not a list"]
    for i, st in enumerate(steps, 1):
        if not isinstance(st, dict) or st.get("n") != i:
            e.append("step %d: missing or out-of-order 'n'" % i)
            continue
        if st.get("status") not in STEP_STATUSES:
            e.append("step %d: bad status %r" % (i, st.get("status")))
        if not isinstance(st.get("title"), str):
            e.append("step %d: title is not a string" % i)
        at = st.get("attempts")
        if not isinstance(at, list) or len(at) > MAX_ATTEMPTS or any(not isinstance(x, dict) or x.get("result") not in RESULTS for x in at):
            e.append("step %d: bad attempts" % i)
        if st.get("status") in ("in-progress", "stopped") and i != len(steps):
            e.append("step %d: unfinished step is not the last one" % i)
        if not isinstance(st.get("files", {}), dict):
            e.append("step %d: files is not an object" % i)
    return e


def load_cp(root, cid, must=False):
    d = read_json(cp_file(root, cid), "production/checkpoints/%s.json" % cid)
    if d is None:
        if must:
            raise Bad("no checkpoint %r (production/checkpoints/%s.json); start one with: step.py begin" % (cid, cid))
        return None
    errs = cp_errors(d, cid)
    if errs:
        raise Bad("production/checkpoints/%s.json is invalid: %s" % (cid, "; ".join(errs)))
    return d


def save_cp(root, cp):
    cp["updated"] = now_iso()
    atomic_write(cp_file(root, cp["id"]), TC.dumps(cp))


def cur_step(cp):
    if cp["steps"] and cp["steps"][-1]["status"] in ("in-progress", "stopped"):
        return cp["steps"][-1]
    return None


def n_failed(st):
    return sum(1 for x in st["attempts"] if x["result"] == "fail")


def summary(cp):
    st = cp["steps"][-1] if cp["steps"] else None
    return {"id": cp["id"], "agent": cp["agent"], "title": cp.get("title", ""), "status": cp["status"],
            "step": st["n"] if st else 0, "step_title": st["title"] if st else "", "step_status": st["status"] if st else "",
            "attempts_used": len(st["attempts"]) if st else 0, "attempts_left": max(0, limit(cp) - len(st["attempts"])) if st and st["status"] == "in-progress" else 0,
            "max_attempts": limit(cp), "gap": cp.get("gap"), "updated": cp.get("updated", "")}


def guard_owner(cp, agent):
    if agent and agent != cp["agent"]:
        return refuse("not_owner", "REFUSED: checkpoint %r belongs to agent %r, not %r." % (cp["id"], cp["agent"], agent), {"owner": cp["agent"]})
    return None


# ---------------------------------------------------------------- STOP file
def read_stop(root):
    fp = stop_file(root)
    if not os.path.exists(fp):
        return None
    txt = TC._read_text(fp)
    if txt is None:
        return None
    try:
        d = json.loads(txt)
        if isinstance(d, dict):
            return d
    except ValueError:
        pass
    return {"corrupt": True, "raw": txt[:200]}      # unreadable STOP still blocks (fail closed)


def write_stop(root, info):
    """Exclusive create: the first STOP wins. Returns True when this call created it."""
    fp = stop_file(root)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    for i in range(TC._RETRIES):
        try:
            fd = os.open(fp, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            return False
        except PermissionError:
            if i == TC._RETRIES - 1:
                raise
            time.sleep(TC._RETRY_SLEEP)
    with os.fdopen(fd, "w", encoding=ENC, newline="\n") as f:
        f.write(TC.dumps(info))
        f.flush()
        os.fsync(f.fileno())
    return True


def stop_text(stop):
    if not stop:
        return ""
    if stop.get("corrupt"):
        return "production/STOP exists but is unreadable"
    return "production/STOP by %s: %s%s" % (stop.get("by", "?"), stop.get("reason", "?"), (" (%s)" % stop["gap"]) if stop.get("gap") else "")


def stop_refusal(stop):
    return refuse("stop_active", "REFUSED (STOP active): %s. Do not start another attempt; the producer clears it with: "
                  "python tools/step.py resume --by producer" % stop_text(stop), {"stop": stop})


# ---------------------------------------------------------------- gap / journal / message side effects of a STOP
def known_agents(root):
    try:
        return set(T.agent_names(root))
    except OSError:
        return set()


def find_open_gap(root, title):
    for f, fm, _ in T.list_docs(T.P(root, "production", "gaps"), "GAP-"):
        if fm.get("title") == title and fm.get("status") in ("open", "assigned"):
            return f[:-3]
    return None


def quiet_team(root, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = T.main(["--root", root] + list(args))
    return rc, buf.getvalue().strip()


def raise_stop(root, cid, agent, step_n, step_title, reason, title, need, by):
    """gap (deduplicated by title) + production/STOP + journal + inbox message. Returns (gap_id, stop_created, warnings)."""
    warns = []
    names = known_agents(root)
    gid = None
    try:
        gid = T.gap_add(root, "project", "producer", by if by in names else "user", title, need, quiet=True, dedupe=True)
        if gid is None:
            gid = find_open_gap(root, title)
    except (OSError, ValueError) as e:
        warns.append("gap not written: %s" % e)
    created = write_stop(root, {"version": 1, "spec": SPEC, "id": cid, "agent": agent, "by": by, "step": step_n, "step_title": step_title,
                                "reason": reason, "gap": gid, "at": now_iso()})
    if agent in names or agent == "user":
        rc, out = quiet_team(root, "journal", agent, "STOP: %s (checkpoint %s)%s" % (reason, cid, (", " + gid) if gid else ""), "--kind", "blocker")
        if rc != 0:
            warns.append("journal entry not written: %s" % out[:200])
    else:
        warns.append("journal entry skipped: %r is not a known agent" % agent)
    if agent in names and "producer" in names and agent != "producer":
        try:
            T.send(root, agent, "producer", "STOP: %s" % title, "%s\nCheckpoint: production/checkpoints/%s.json\nGap: %s\n"
                   "Resume (producer only): python tools/step.py resume --id %s --by producer" % (need, cid, gid or "-", cid), kind="gap", ref=gid or "")
        except Exception as e:  # noqa: BLE001 - a missing inbox must never hide the STOP itself
            warns.append("producer message not sent: %s" % e)
    return gid, created, warns


def held_locks(root, agent):
    now = L.utcnow()
    return sorted(d["path"] for fp, d in L.all_locks(root) if d and d["owner"] == agent and not L.is_expired(d, now))


def limit(cp):
    """Attempt budget of this checkpoint: the task card's 'Attempt budget' (1 or 2) stored at begin, else MAX_ATTEMPTS."""
    m = cp.get("max_attempts") if isinstance(cp, dict) else None
    return m if isinstance(m, int) and not isinstance(m, bool) and 1 <= m <= MAX_ATTEMPTS else MAX_ATTEMPTS


def card_budget(root, card, agent):
    """Attempt budget from task card `card` (production/handoffs/HO-*.md); its Who must be `agent`."""
    d = os.path.join(root, "production", "handoffs")
    hit = T.find_doc(d, "HO-", card)
    if hit is None:
        raise Bad("no single task card %r in production/handoffs/" % card)
    secs = T.md_sections(hit[2])
    who = T.real_content(secs.get("Who", "")).strip().strip("`")
    if who != agent:
        raise Bad("task card %s is for %r, not %r" % (hit[0][:-3], who, agent))
    raw = T.real_content(secs.get("Attempt budget", "")).strip()
    if raw not in [str(i) for i in range(1, MAX_ATTEMPTS + 1)]:
        raise Bad("task card %s: Attempt budget must be 1..%d (found %r)" % (hit[0][:-3], MAX_ATTEMPTS, raw))
    return int(raw)


def do_stop(root, cp, st, reason):
    """Mark the step and the checkpoint stopped (caller holds the checkpoint mutex and saves)."""
    st["status"] = "stopped"
    cp["status"] = "stopped"
    cp["stopped_at"] = now_iso()
    cp["stop_reason"] = reason
    notes = "; ".join("attempt %d: %s" % (x["n"], x.get("note") or "(no note)") for x in st["attempts"])
    title = "STOP %s step %d failed %d attempts" % (cp["id"], st["n"], limit(cp))
    need = ("Agent %s failed step %d (%s) of checkpoint %s %d times and stopped. %s. Files: %s. "
            "Decide: change the approach or the criteria (owner approval), then python tools/step.py resume --id %s --by producer."
            % (cp["agent"], st["n"], st["title"], cp["id"], limit(cp), notes, ", ".join(st.get("paths") or []) or "-", cp["id"]))
    gid, created, warns = raise_stop(root, cp["id"], cp["agent"], st["n"], st["title"], reason, title, need, cp["agent"])
    if gid:
        cp["gap"] = gid
    return gid, created, warns


def stop_result(root, cp, st, gid, created, warns, why):
    locks = held_locks(root, cp["agent"])
    msg = "STOP: %s Gap %s%s. Do not start attempt %d. Release or hand off your locks%s, return to the last checkpoint, wait for the producer." % (
        why, gid or "(none)", "" if created else " (production/STOP already existed)", limit(cp) + 1,
        (" (" + ", ".join(locks) + ")") if locks else "")
    return refuse("attempt_limit", msg, {"id": cp["id"], "step": st["n"], "gap": gid, "stop_created": created, "locks_held": locks,
                                       "attempts": st["attempts"], "warnings": warns})


# ---------------------------------------------------------------- commands
def cmd_begin(a, root):
    cid = T.check_name(a.id, "checkpoint id")
    agent = resolve_agent(a, root=root)
    title = clean_text(a.step, MAX_TITLE, "step title")
    category = a.category
    if category and category not in TC.CATEGORIES:
        raise Bad("unknown category %r (allowed: %s)" % (category, ", ".join(TC.CATEGORIES)))
    paths = parse_paths(root, a.paths)
    budget = None
    if a.budget is not None:
        if a.budget not in [str(i) for i in range(1, MAX_ATTEMPTS + 1)]:
            raise Bad("--budget must be 1..%d" % MAX_ATTEMPTS)
        budget = int(a.budget)
    if a.card:
        cb = card_budget(root, a.card, agent)
        if budget is not None and budget != cb:
            raise Bad("--budget %d contradicts the task card's Attempt budget %d" % (budget, cb))
        budget = cb
    stop = read_stop(root)
    if stop:
        return stop_refusal(stop)
    if os.environ.get("CCGS_LOAD_GUARD", "1") != "0":
        try:
            import ccgs_load as CL
            held = [x for x in CL.live_steps(root) if x.get("id") != cid]
            if len(held) >= CL.MAX_LIVE:
                return refuse(
                    "host_busy",
                    "REFUSED: %s agent steps already in progress (cap %s). Finish one before starting another so Unreal and the desk stay responsive."
                    % (len(held), CL.MAX_LIVE),
                    {"live_steps": held, "max_live_steps": CL.MAX_LIVE},
                    code=EXIT_NOT_READY,
                )
        except Exception:
            pass
    r = stage_order_refusal(root, cid, agent, getattr(a, "stage", None), paths)
    if r:
        return r
    import gate_precheck as GP
    with T.mutex(cp_file(root, cid)):
        cp = load_cp(root, cid)
        created = cp is None
        if created:
            cp = {"version": 1, "spec": SPEC, "id": cid, "agent": agent, "title": clean_text(a.title, MAX_TITLE, "title", required=False) or cid,
                  "status": "open", "created": now_iso(), "updated": now_iso(), "max_attempts": budget or MAX_ATTEMPTS, "gap": None, "steps": []}
        else:
            r = guard_owner(cp, agent)
            if r:
                return r
            if budget is not None and budget != limit(cp):
                raise Bad("checkpoint %r already has an attempt budget of %d (requested %d)" % (cid, limit(cp), budget))
            if cp["status"] != "open":
                return refuse("checkpoint_" + cp["status"], "REFUSED: checkpoint %r is %s%s." % (
                    cid, cp["status"], "; the producer must resume it (python tools/step.py resume --id %s --by producer)" % cid if cp["status"] == "stopped" else ""),
                    {"id": cid, "gap": cp.get("gap")})
            if cur_step(cp):
                st = cur_step(cp)
                return refuse("step_in_progress", "REFUSED: step %d (%s) of %r is still in progress; close it with `ok` or `fail` first." % (st["n"], st["title"], cid),
                              {"id": cid, "step": st["n"]})
        checks = GP.step_checks(root, agent, category=category, paths=paths, with_stop=False)
        bad = [c for c in checks if c["status"] == GP.FAIL]
        nr = [c for c in checks if c["status"] in (GP.NOT_READY, GP.NOT_ASSESSED)]
        if bad or nr:
            first = (bad or nr)[0]
            lines = [first.get("detail", "")] if first.get("detail") else []
            return refuse("precheck_" + first["id"].split(":")[0], "REFUSED: %s: %s" % (first["id"], first["message"]),
                          {"id": cid, "checks": checks}, code=EXIT_REFUSED if bad else EXIT_NOT_READY, lines=lines)
        n = len(cp["steps"]) + 1
        cp["steps"].append({"n": n, "title": title, "status": "in-progress", "started": now_iso(), "finished": None, "category": category,
                            "paths": paths, "attempts": [], "files": {}})
        save_cp(root, cp)
    return good("OK: %s step %d \"%s\" started (%d attempts allowed)." % (cid, n, title, limit(cp)),
                {"id": cid, "agent": agent, "step": n, "title": title, "created": created, "attempts_used": 0, "attempts_left": limit(cp), "max_attempts": limit(cp), "checks": checks})


def stage_order_refusal(root, cid, agent, stage_id, paths):
    """None when the step may start; a refusal when its stage is closed (out of order). The stage is --stage or, without
    it, every stage whose outputs cover one of --paths. No pipeline file => no stage check. With the pipeline file the
    scenario-first gate and the stage gates cannot be switched off by the caller."""
    if D is None:
        miss = data_order_missing(root)
        if miss:
            return refuse("stage_pipeline_unreadable", miss, {"stage": stage_id, "problems": []})
        if stage_id:
            raise Bad("--stage %s: tools/data_order.py is missing" % stage_id)
        return None
    pipe = D.load_pipeline(root)
    if stage_id and not pipe["stages"]:
        raise Bad("--stage %s: %s has no stage list" % (stage_id, pipe["source"]))
    if stage_id and not D.stage_by_id(pipe, stage_id):
        raise Bad("unknown stage %r (stages: %s)" % (stage_id, ", ".join(s["id"] for s in pipe["stages"])))
    # Scenario first (hard gate, no flag or environment variable switches it off): until the author's whole scenario is
    # approved and unchanged, no agent begins any step - except kit maintenance whose --paths are all outside game data.
    sf = D.scenario_first(root, pipe) if agent not in D.authors(pipe) else None
    if sf:
        kit_only = bool(paths) and not stage_id and not any(
            D.is_enforced(pipe, p) or D.stage_of(pipe, p) for p in paths)
        if not kit_only:
            return refuse("stage_" + sf["problem"], "REFUSED: " + D.explain_scenario_first(sf),
                          {"id": cid, "stage": stage_id, "problems": [{"reason": sf["problem"], "detail": c} for c in
                                                                       [x["code"] + ": " + x["detail"] for x in sf.get("completeness") or []] or [sf["problem"]]]})
    if D.stage_mode(pipe) == "off":
        return None
    if stage_id:
        if not D.stage_by_id(pipe, stage_id):
            raise Bad("unknown stage %r (stages: %s)" % (stage_id, ", ".join(s["id"] for s in pipe["stages"])))
        ids = [stage_id]
    else:
        ids = []
        for p in paths or []:
            s = D.stage_of(pipe, p)
            if s and s["id"] not in ids:
                ids.append(s["id"])
    for sid in ids:
        ok, probs = D.stage_gate(root, sid, agent, pipe)
        if not ok:
            return refuse("stage_" + probs[0]["reason"], "REFUSED: " + D.explain_gate(sid, probs),
                          {"id": cid, "stage": sid, "problems": probs})
    return None


def open_step(cp, a_agent):
    r = guard_owner(cp, a_agent)
    if r:
        return None, r
    if cp["status"] != "open":
        return None, refuse("checkpoint_" + cp["status"], "REFUSED: checkpoint %r is %s." % (cp["id"], cp["status"]), {"id": cp["id"], "gap": cp.get("gap")})
    st = cur_step(cp)
    if not st:
        return None, refuse("no_step", "REFUSED: checkpoint %r has no step in progress; start one with: step.py begin" % cp["id"], {"id": cp["id"]})
    return st, None


def cmd_attempt(a, root):
    cid = T.check_name(a.id, "checkpoint id")
    agent = resolve_agent(a, required=False, root=root)
    stop = read_stop(root)
    if stop:
        return stop_refusal(stop)
    with T.mutex(cp_file(root, cid)):
        cp = load_cp(root, cid, must=True)
        st, r = open_step(cp, agent)
        if r:
            return r
        implicit = False
        if st["attempts"] and st["attempts"][-1]["result"] == "pending":
            last = st["attempts"][-1]
            last.update(result="fail", finished=now_iso(), note=last.get("note") or "no result recorded before the next attempt (counted as failed)")
            implicit = True
        if n_failed(st) >= limit(cp):
            gid, created, warns = do_stop(root, cp, st, "attempt limit reached (%d failed attempts on step %d)" % (limit(cp), st["n"]))
            save_cp(root, cp)
            return stop_result(root, cp, st, gid, created, warns, "attempt %d was requested after %d failure(s) (budget %d)." % (limit(cp) + 1, limit(cp), limit(cp)))
        n = len(st["attempts"]) + 1
        st["attempts"].append({"n": n, "started": now_iso(), "finished": None, "result": "pending", "note": ""})
        save_cp(root, cp)
    left = limit(cp) - n
    return good("OK: %s step %d attempt %d/%d started%s." % (cid, st["n"], n, limit(cp), " (previous attempt had no result: counted as failed)" if implicit else ""),
                {"id": cid, "step": st["n"], "attempt": n, "attempts_used": n, "attempts_left": left, "implicit_fail": implicit})


def cmd_fail(a, root):
    cid = T.check_name(a.id, "checkpoint id")
    agent = resolve_agent(a, required=False, root=root)
    note = clean_text(a.note, MAX_NOTE, "--note")
    with T.mutex(cp_file(root, cid)):
        cp = load_cp(root, cid, must=True)
        st, r = open_step(cp, agent)
        if r:
            return r
        if st["attempts"] and st["attempts"][-1]["result"] == "pending":
            st["attempts"][-1].update(result="fail", finished=now_iso(), note=note)
        else:
            st["attempts"].append({"n": len(st["attempts"]) + 1, "started": now_iso(), "finished": now_iso(), "result": "fail", "note": note, "implicit": True})
        used = n_failed(st)
        if used >= limit(cp):
            gid, created, warns = do_stop(root, cp, st, "attempt limit reached (%d failed attempts on step %d)" % (limit(cp), st["n"]))
            save_cp(root, cp)
            return stop_result(root, cp, st, gid, created, warns, "attempt %d of step %d failed (%s)." % (used, st["n"], note[:120]))
        save_cp(root, cp)
    return good("OK: %s step %d attempt %d/%d recorded as failed; %d attempt left. Change the approach; do not weaken the test or the criterion." % (
        cid, st["n"], used, limit(cp), limit(cp) - used), {"id": cid, "step": st["n"], "attempts_used": used, "attempts_left": limit(cp) - used})


VERIFY_TAIL = 2000


def dod_required():
    return (os.environ.get("CCGS_DOD") or "").strip().lower() not in ("off", "0", "no", "false")


def split_verify_command(cmd):
    """Split a --verify command into argv without invoking a shell.

    posix=False keeps Windows backslashes, but it also keeps the surrounding
    quotes, so CreateProcess looks for a file named `"C:\\...\\python.exe"`.
    Strip one matching quote pair from each token after that split.
    """
    import shlex
    if os.name != "nt":
        argv = shlex.split(cmd)
    else:
        argv = []
        for token in shlex.split(cmd, posix=False):
            if len(token) >= 2 and token[0] == token[-1] and token[0] in "\"'":
                token = token[1:-1]
            argv.append(token)
    if not argv or not argv[0]:
        raise ValueError("verify command produced empty argv")
    return argv


def run_verify(root, cmd):
    """Run the --verify command in the project root (argv, not a shell). Returns (rc, seconds, tail) or raises on timeout."""
    try:
        limit = float(os.environ.get("CCGS_VERIFY_TIMEOUT") or 900)
    except ValueError:
        limit = 900.0
    t0 = time.time()
    if isinstance(cmd, str):
        run_cmd = split_verify_command(cmd)
    else:
        run_cmd = cmd
    try:
        p = subprocess.run(run_cmd, shell=False, cwd=root, capture_output=True, timeout=limit, stdin=subprocess.DEVNULL)
    except OSError as exc:
        # The command never started. That is a failed verify (exit 1), not a bad argument (exit 2).
        return 127, round(time.time() - t0, 2), str(exc)
    out = (p.stdout or b"") + (p.stderr or b"")
    return p.returncode, round(time.time() - t0, 2), out[-VERIFY_TAIL:].decode("utf-8", "replace")


def cmd_ok(a, root):
    cid = T.check_name(a.id, "checkpoint id")
    agent = resolve_agent(a, required=False, root=root)
    note = clean_text(a.note, MAX_NOTE, "--note", required=False)
    rels = parse_paths(root, a.files)
    ev_rels = parse_paths(root, a.evidence)
    vcmd = clean_text(a.verify, MAX_NOTE, "--verify", required=False)
    if dod_required() and not (rels or ev_rels or vcmd):
        raise Bad("definition of done: `ok` needs proof - pass --files (the changed files), --evidence (a test report, log or "
                  "screenshot) or --verify \"<command>\" (run here, exit 0 required); CCGS_DOD=off opts out", {"reason": "no_evidence"})
    stop = read_stop(root)
    if stop:
        return stop_refusal(stop)
    evidence = hash_files(root, ev_rels)
    with T.mutex(cp_file(root, cid)):  # owner / open step checked BEFORE running --verify (no command for a foreign or closed step)
        _, r = open_step(load_cp(root, cid, must=True), agent)
    if r:
        return r
    verify = None
    if vcmd:
        try:
            rc, secs, tail = run_verify(root, vcmd)
        except subprocess.TimeoutExpired:
            return refuse("verify_timeout", "REFUSED: --verify did not finish in time (CCGS_VERIFY_TIMEOUT); the step stays open. "
                          "Record the attempt with: step.py fail %s --note ..." % cid, {"id": cid, "verify": vcmd})
        verify = {"cmd": vcmd, "rc": rc, "seconds": secs}
        if rc != 0:
            return refuse("verify_failed", "REFUSED: --verify exited %d; the step stays open. Fix it, or record the attempt with: "
                          "step.py fail %s --note ..." % (rc, cid), {"id": cid, "verify": dict(verify, tail=tail)})
    with T.mutex(cp_file(root, cid)):
        cp = load_cp(root, cid, must=True)
        st, r = open_step(cp, agent)
        if r:
            return r
        stop = read_stop(root)  # STOP raised while --verify ran
        if stop:
            return stop_refusal(stop)
        files = hash_files(root, rels)
        if st["attempts"] and st["attempts"][-1]["result"] == "pending":
            st["attempts"][-1].update(result="ok", finished=now_iso(), note=note)
        else:
            st["attempts"].append({"n": len(st["attempts"]) + 1, "started": now_iso(), "finished": now_iso(), "result": "ok", "note": note, "implicit": True})
        st.update(status="ok", finished=now_iso(), files=files)
        if evidence:
            st["evidence"] = evidence
        if verify:
            st["verify"] = verify
        if note:
            st["note"] = note
        if a.final:
            cp["status"] = "done"
        save_cp(root, cp)
    return good("OK: %s step %d passed (checkpoint of %d file(s) recorded)%s." % (cid, st["n"], len(files), "; task closed" if a.final else ""),
                {"id": cid, "step": st["n"], "files": files, "evidence": evidence, "verify": verify, "task_done": bool(a.final),
                 "attempts_used": len(st["attempts"])})


def cmd_stop(a, root):
    reason = clean_text(a.reason, MAX_NOTE, "--reason")
    by = a.by or os.environ.get("CCGS_AGENT") or "user"
    T.check_name(by, "agent name")
    stop = read_stop(root)
    if stop:
        return good("OK: STOP was already active (%s); nothing changed." % stop_text(stop), {"stop": stop, "stop_created": False})
    title = "STOP manual %s" % reason[:80]
    gid, created, warns = raise_stop(root, "manual", by, 0, "", reason, title,
                                     "STOP raised by %s: %s. Resume (producer only): python tools/step.py resume --by producer" % (by, reason), by)
    return good("OK: STOP raised by %s. Gap %s. Agents must not start new attempts until the producer resumes." % (by, gid or "(none)"),
                {"stop_created": created, "gap": gid, "warnings": warns})


def cmd_resume(a, root):
    by = TC.producer_only(a.by)
    cid = T.check_name(a.id, "checkpoint id") if a.id else None
    stop = read_stop(root)
    target = cid or (stop.get("id") if stop and stop.get("id") not in (None, "manual") and T.NAME_RE.match(str(stop.get("id"))) else None)
    if target and cid:
        load_cp(root, target, must=True)
    if not target and not stop:
        return good("OK: nothing to resume (no production/STOP, no checkpoint named).", {"resumed": [], "stop_archived": None})
    archived = None
    reopened = []
    if target:
        with T.mutex(cp_file(root, target)):
            cp = load_cp(root, target)
            if cp is not None and cp["status"] == "stopped":
                st = cp["steps"][-1]
                st["previous_attempts"] = list(st.get("previous_attempts", [])) + st["attempts"]
                st.update(attempts=[], status="in-progress")
                cp["status"] = "open"
                cp.pop("stop_reason", None)
                cp.setdefault("resumed", []).append({"at": now_iso(), "by": by, "step": st["n"]})
                save_cp(root, cp)
                reopened.append(target)
            elif cid:
                return refuse("not_stopped", "REFUSED: checkpoint %r is not stopped (status %s)." % (cid, cp["status"]), {"id": cid})
    if stop:
        hist = os.path.join(cp_dir(root), "_stop-history")
        os.makedirs(hist, exist_ok=True)
        dest = os.path.join(hist, "%s-%s-STOP.json" % (T.now_stamp(), uuid.uuid4().hex[:4]))
        try:
            L.safe_replace(stop_file(root), dest)
            archived = os.path.relpath(dest, root).replace(os.sep, "/")
        except FileNotFoundError:
            archived = None            # a concurrent resume archived it first
    return good("OK: resumed by %s. STOP archived to %s; re-opened: %s. Each re-opened step has a fresh budget of %d attempts; the gap stays open until you set it (team.py gap set <id> filled)." % (
        by, archived or "(none)", ", ".join(reopened) or "(no checkpoint)", MAX_ATTEMPTS),
        {"resumed": reopened, "stop_archived": archived, "gap": (stop or {}).get("gap")})


def cmd_status(a, root):
    stop = read_stop(root)
    if a.id:
        cid = T.check_name(a.id, "checkpoint id")
        cp = load_cp(root, cid, must=True)
        res = good("%s: %s, step %d \"%s\" (%s), attempts %d/%d%s" % (
            cid, cp["status"], len(cp["steps"]), cp["steps"][-1]["title"] if cp["steps"] else "-", cp["steps"][-1]["status"] if cp["steps"] else "-",
            len(cp["steps"][-1]["attempts"]) if cp["steps"] else 0, limit(cp), ("; gap " + cp["gap"]) if cp.get("gap") else ""),
            {"stop": stop, "checkpoint": cp, "summary": summary(cp)})
    else:
        items, invalid = [], []
        d = cp_dir(root)
        for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if n.endswith(".json") and T.NAME_RE.match(n[:-5]):
                try:
                    cp = load_cp(root, n[:-5])
                    if cp:
                        items.append(summary(cp))
                except Bad as e:
                    invalid.append({"id": n[:-5], "error": str(e)})
        lines = ["  %-24s %-8s %-8s step %d %s attempts %d/%d%s" % (i["id"], i["agent"], i["status"], i["step"], i["step_status"] or "-", i["attempts_used"], i["max_attempts"],
                                                                  (" " + i["gap"]) if i["gap"] else "") for i in items]
        lines += ["  INVALID %s: %s" % (x["id"], x["error"]) for x in invalid]
        res = good("STOP: %s; %d checkpoint(s)%s." % (stop_text(stop) if stop else "not active", len(items), (", %d invalid" % len(invalid)) if invalid else ""),
                   {"stop": stop, "checkpoints": items, "invalid": invalid}, lines)
    if a.strict and stop:
        res.ok, res.code = False, EXIT_REFUSED
        res.data["reason"] = "stop_active"
    return res


def cmd_verify(a, root):
    cid = T.check_name(a.id, "checkpoint id")
    cp = load_cp(root, cid, must=True)
    oks = [s for s in cp["steps"] if s["status"] == "ok"]
    if a.step is not None:
        oks = [s for s in oks if s["n"] == a.step]
    if not oks:
        return refuse("no_ok_step", "REFUSED: %r has no passed step%s to verify." % (cid, (" numbered %d" % a.step) if a.step is not None else ""), {"id": cid})
    st = oks[-1]
    drift = []
    for rel, h in sorted(st.get("files", {}).items()):
        fp = os.path.join(root, *rel.split("/"))
        cur = sha256_of(fp) if os.path.isfile(fp) else None
        if cur != h:
            drift.append({"path": rel, "recorded": h, "now": cur})
    data = {"id": cid, "step": st["n"], "files": len(st.get("files", {})), "drift": drift}
    if drift:
        return refuse("drift", "DRIFT: %d of %d file(s) of step %d differ from the checkpoint: %s." % (len(drift), data["files"], st["n"], ", ".join(x["path"] for x in drift)), data)
    return good("OK: %d file(s) of step %d match the checkpoint." % (data["files"], st["n"]), data)


def cmd_validate(a, root):
    d = cp_dir(root)
    errs, n = [], 0
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not name.endswith(".json"):
            continue
        n += 1
        cid = name[:-5]
        if not T.NAME_RE.match(cid):
            errs.append("%s: file name is not a valid checkpoint id" % name)
            continue
        try:
            load_cp(root, cid)
        except Bad as e:
            errs.append(str(e))
    stop = read_stop(root)
    if stop and stop.get("corrupt"):
        errs.append("production/STOP is unreadable (still blocks)")
    if errs:
        return Res(False, EXIT_BAD, "INVALID: %d problem(s) in %d checkpoint file(s)" % (len(errs), n), {"reason": "invalid_data", "errors": errs}, ["  " + e for e in errs])
    return good("OK: %d checkpoint file(s) valid." % n, {"checkpoints": n, "stop": stop})


def register(add):
    S = {"action": "store_true"}
    add("begin", cmd_begin, ("id", {}), ("--agent", {}), ("--step", {"required": True}), ("--category", {}), ("--paths", {}), ("--title", {}),
        ("--budget", {}), ("--card", {}), ("--stage", {}))
    add("attempt", cmd_attempt, ("id", {}), ("--agent", {}))
    add("fail", cmd_fail, ("id", {}), ("--agent", {}), ("--note", {"required": True}))
    add("ok", cmd_ok, ("id", {}), ("--agent", {}), ("--files", {}), ("--evidence", {}), ("--verify", {}), ("--note", {}), ("--final", S))
    add("status", cmd_status, ("id", {"nargs": "?"}), ("--strict", S))
    add("stop", cmd_stop, ("--reason", {"required": True}), ("--by", {}))
    add("resume", cmd_resume, ("--id", {}), ("--by", {}))
    add("verify", cmd_verify, ("id", {}), ("--step", {"type": int}))
    add("validate", cmd_validate)


def main(argv=None):
    return cli_main("step.py", __doc__, register, argv)


if __name__ == "__main__":
    sys.exit(main())
