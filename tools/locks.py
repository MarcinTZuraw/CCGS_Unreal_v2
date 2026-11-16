#!/usr/bin/env python3
"""locks.py - file-lock registry for the team system (stdlib only, Windows friendly).

Locks live in production/locks/<sanitized-path>~<hash8>.lock (JSON). One lock per
file (or directory prefix when the path ends with '/'). Locks expire; expired locks
are ignored and removed by `gc`. See docs/TEAM-SYSTEM-SPEC.md section 5.

Commands:
  acquire <path>... --owner A --task T [--ttl MIN] [--purpose TEXT] [--state editing|locked]
  release <path>... | --all   --owner A [--force]
  status  [<path>] [--owner A]
  list    [--all] [--json]
  board   [<path>...]          Polish table: Plik, Właściciel, Stan (Edycja / Zablokowany / Wolny)
  pre-merge <path>... --owner A
  changes [--status S] [--json]
  rollback <CH-id> --owner A [--force]
  gc      [--dry-run] [--quiet]
  guard   (PreToolUse hook mode for Write/Edit: JSON on stdin)
  guard-bash (PreToolUse hook for Bash/PowerShell: blocks find -delete, find -exec rm, xargs rm only)

Exit codes: 0 ok, 1 conflict / locked by another owner / responsibility boundary / pre-merge block / rollback refused,
2 usage or I/O error.
A conflict still prints LOCKED on stderr and exits 1. The caller is appended to that lock's queue.
Release with an empty queue deletes the lock. Release with a queue passes it to the first waiter.
Git worktrees are not this registry: they isolate a working tree, they do not lock a path. See section 5.6.
A boundary refusal (docs/TEAM-SYSTEM-SPEC.md section 19) writes no lock. The guard enforces the same
rules when the caller is known, including when CCGS_LOCK_MODE=off. CCGS_BOUNDARY_MODE=off skips only that check.
A governance refusal (section 21) also writes no lock. CCGS_TRUTH_MODE=off skips only that check.
Missing production/team/departments.json allows the write.
"""
import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boundaries as B  # noqa: E402
import governance as G  # noqa: E402

LOCK_DIR = os.path.join("production", "locks")
CHANGE_DIR = os.path.join(LOCK_DIR, "changes")
DEFAULT_TTL_MIN = 120
MAX_TTL_MIN = 1440
SNAPSHOT_MAX = 1 << 20
LOCK_STATES = ("editing", "locked")
GUARD_GRACE_S = 10   # a lock file younger than this that cannot be parsed is "being written", not corrupt
EXEMPT_PREFIXES = (
    "production/locks/", "production/team/", "production/journal/",
    "production/handoffs/", "production/reviews/", "production/gaps/",
    "production/memory/", "production/session-state/", "production/session-logs/",
    ".claude/agent-memory/", ".git/",
)


def utcnow():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    try:
        return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except Exception:
        return None


def find_root(arg=None):
    if arg:
        return os.path.abspath(arg)
    env = os.environ.get("CCGS_ROOT") or os.environ.get("CLAUDE_PROJECT_DIR")
    if env and os.path.isdir(env):
        return os.path.abspath(env)
    cur = os.getcwd()
    while True:
        if os.path.isdir(os.path.join(cur, ".claude")) or os.path.isfile(os.path.join(cur, "project.yaml")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return os.getcwd()
        cur = parent


def fix_path(p):
    """Spec form: NFC, forward slashes (also for Windows backslash input on any OS)."""
    return unicodedata.normalize("NFC", p.replace("\\", "/"))


def norm_rel(root, path):
    """Repo-relative POSIX path; trailing '/' marks a directory lock."""
    path = fix_path(path)
    if not path.strip() or "\0" in path:
        raise ValueError("empty or invalid path")
    ap = path if os.path.isabs(path) or re.match(r"^[A-Za-z]:/", path) else os.path.join(root, path)
    is_dir = path.endswith("/") or os.path.isdir(ap)
    try:
        rel = fix_path(os.path.relpath(os.path.abspath(ap), root))
    except ValueError:  # other drive on Windows
        raise ValueError("path is outside the project root: " + path)
    if rel.startswith("../") or rel == "..":
        raise ValueError("path is outside the project root: " + path)
    if rel == ".":
        raise ValueError("refusing to lock the whole project root")
    return rel + "/" if is_dir and not rel.endswith("/") else rel


def lock_name(rel):
    key = rel.rstrip("/").lower()
    base = re.sub(r"[^a-z0-9._-]+", "_", key.replace("/", "__"))[:100]
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:8]
    return "%s%s~%s.lock" % (base, "__DIR" if rel.endswith("/") else "", h)


def locks_dir(root):
    d = os.path.join(root, LOCK_DIR)
    os.makedirs(d, exist_ok=True)
    return d


def read_lock(fp):
    for attempt in range(3):
        try:
            with open(fp, "r", encoding="utf-8") as f:
                d = json.load(f)
            if (not isinstance(d, dict) or not isinstance(d.get("path"), str) or not isinstance(d.get("owner"), str)
                    or not isinstance(d.get("expires", ""), str)):
                return None
            return d
        except FileNotFoundError:
            return None
        except PermissionError:  # Windows: file briefly locked by a concurrent replace
            time.sleep(0.03)
        except Exception:
            return None
    return None


def young(fp, secs=GUARD_GRACE_S):
    try:
        return (time.time() - os.path.getmtime(fp)) < secs
    except OSError:
        return False


def safe_remove(fp):
    for attempt in range(6):
        try:
            os.remove(fp)
            return True
        except FileNotFoundError:
            return False
        except PermissionError:
            time.sleep(0.05)
    return False


def safe_replace(src, dst):
    for attempt in range(8):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            time.sleep(0.05)
    os.replace(src, dst)


@contextlib.contextmanager
def takeover_guard(fp):
    """Serialises takeover/gc of one lock file. Yields True when held, False when another process holds it."""
    g = fp + ".takeover"
    held = False
    for attempt in range(2):
        try:
            fd = os.open(g, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            held = True
            break
        except FileExistsError:
            if young(g, 10):
                break
            safe_remove(g)
    try:
        yield held
    finally:
        if held:
            safe_remove(g)


def is_expired(d, now=None):
    exp = parse_iso(d.get("expires", ""))
    return exp is None or exp <= (now or utcnow())


def all_locks(root):
    """[(filepath, data_or_None)] for every .lock file."""
    d = os.path.join(root, LOCK_DIR)
    out = []
    if os.path.isdir(d):
        for n in sorted(os.listdir(d)):
            if n.endswith(".lock"):
                fp = os.path.join(d, n)
                out.append((fp, read_lock(fp)))
    return out


def overlaps(a, b):
    a, b = fix_path(a).lower(), fix_path(b).lower()
    if a == b:
        return True
    if a.endswith("/") and b.startswith(a):
        return True
    if b.endswith("/") and a.startswith(b):
        return True
    return False


def foreign_conflicts(root, rel, owner, skip_file=None):
    now = utcnow()
    res = []
    for fp, d in all_locks(root):
        if d is None or fp == skip_file or is_expired(d, now):
            continue
        if d["owner"] != owner and overlaps(d["path"], rel):
            res.append(d)
    return res


def write_new(fp, data):
    fd = os.open(fp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def replace_data(fp, data):
    tmp = fp + ".%s.tmp" % uuid.uuid4().hex[:8]
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    safe_replace(tmp, fp)


def role_label(agent):
    if not agent or agent == "—":
        return "—"
    acronyms = {"ai": "AI", "qa": "QA", "ui": "UI", "ux": "UX", "npc": "NPC",
                "ue": "UE", "vfx": "VFX", "gas": "GAS"}
    parts = []
    for p in str(agent).split("-"):
        if p:
            parts.append(acronyms.get(p, p[:1].upper() + p[1:]))
    return " ".join(parts) or "—"


def fresh_lock(rel, owner, task, purpose, now, ttl, state):
    return {
        "path": rel, "owner": owner, "task": task, "purpose": purpose,
        "started": iso(now), "expires": iso(now + dt.timedelta(minutes=ttl)),
        "state": state if state in LOCK_STATES else "editing",
        "queue": [], "change_id": "",
    }


def carry_hold(data, cur, state):
    """Renewal keeps the original start, the wait queue and the open change."""
    data["started"] = cur.get("started", data["started"])
    data["queue"] = [x for x in (cur.get("queue") or []) if isinstance(x, dict) and x.get("agent")]
    data["change_id"] = cur.get("change_id") or ""
    if state not in LOCK_STATES:
        prev = cur.get("state")
        data["state"] = prev if prev in LOCK_STATES else "editing"
    return data


def board_state(d):
    waiting = [x for x in (d.get("queue") or []) if isinstance(x, dict) and x.get("agent")]
    if waiting or d.get("state") == "locked":
        return "Zablokowany"
    return "Edycja"


def changes_dir(root):
    d = os.path.join(root, CHANGE_DIR)
    os.makedirs(d, exist_ok=True)
    return d


def next_change_id(root):
    n = 0
    d = os.path.join(root, CHANGE_DIR)
    if os.path.isdir(d):
        for name in os.listdir(d):
            m = re.match(r"CH-(\d+)\.json$", name)
            if m:
                n = max(n, int(m.group(1)))
    return "CH-%04d" % (n + 1)


def read_change(root, cid):
    if not isinstance(cid, str) or not re.fullmatch(r"CH-\d+", cid):
        return None
    fp = os.path.join(root, CHANGE_DIR, cid + ".json")
    try:
        with open(fp, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(d, dict) or d.get("id") != cid:
        return None
    return d


def write_change(root, rec):
    replace_data(os.path.join(changes_dir(root), rec["id"] + ".json"), rec)


def close_change(root, cid, status, extra=None):
    rec = read_change(root, cid) if cid else None
    if not rec or rec.get("status") != "open":
        return
    rec["status"] = status
    rec["closed"] = iso(utcnow())
    if extra:
        rec.update(extra)
    try:
        write_change(root, rec)
    except OSError:
        pass


def drop_change(root, cid):
    if not cid:
        return
    base = os.path.join(root, CHANGE_DIR, cid)
    safe_remove(base + ".json")
    safe_remove(base + ".before")


def iter_changes(root):
    d = os.path.join(root, CHANGE_DIR)
    if not os.path.isdir(d):
        return
    for name in sorted(os.listdir(d)):
        if name.endswith(".json"):
            rec = read_change(root, name[:-5])
            if rec:
                yield rec


def abs_inside(root, rel):
    rel = fix_path(rel).rstrip("/")
    if not rel or rel.startswith("../") or "/../" in "/%s/" % rel:
        raise ValueError("path is outside the project root")
    target = os.path.abspath(os.path.join(root, *rel.split("/")))
    base = os.path.abspath(root)
    if os.path.commonpath([base, target]) != base:
        raise ValueError("path is outside the project root")
    return target


def open_change(root, rel, owner, task):
    """Snapshot a small text file. Missing, binary, huge and directory paths get a record without bytes."""
    try:
        rec = {
            "path": rel, "owner": owner, "task": task, "status": "open",
            "started": iso(utcnow()), "snapshot": False, "existed": False, "reason": "",
        }
        blob = None
        if rel.endswith("/"):
            rec["reason"] = "directory"
        else:
            target = abs_inside(root, rel)
            if os.path.isfile(target):
                if os.path.getsize(target) > SNAPSHOT_MAX:
                    rec["reason"] = "too-large"
                    rec["existed"] = True
                else:
                    with open(target, "rb") as f:
                        blob = f.read()
                    if b"\x00" in blob[:8192]:
                        rec["reason"] = "binary"
                        rec["existed"] = True
                        blob = None
                    else:
                        rec["snapshot"] = True
                        rec["existed"] = True
            elif os.path.exists(target):
                rec["reason"] = "not-a-file"
            else:
                rec["reason"] = "absent"
        for _ in range(5):
            cid = next_change_id(root)
            rec["id"] = cid
            if rec["snapshot"] and blob is not None:
                with open(os.path.join(changes_dir(root), cid + ".before"), "wb") as f:
                    f.write(blob)
            try:
                write_new(os.path.join(changes_dir(root), cid + ".json"), rec)
                return cid
            except FileExistsError:
                continue
    except (OSError, ValueError):
        return ""
    return ""


def supersede_foreign_changes(root, rel, owner):
    for rec in list(iter_changes(root) or []):
        if rec.get("status") == "open" and rec.get("owner") != owner and overlaps(rec.get("path", ""), rel):
            close_change(root, rec.get("id"), "superseded")


def attach_change(root, rel, owner, task):
    supersede_foreign_changes(root, rel, owner)
    cid = open_change(root, rel, owner, task)
    if not cid:
        return ""
    fp = os.path.join(locks_dir(root), lock_name(rel))
    cur = read_lock(fp)
    if cur and cur.get("owner") == owner:
        cur["change_id"] = cid
        try:
            replace_data(fp, cur)
        except OSError:
            pass
    return cid


def enqueue(root, rel, waiter, task):
    """Append waiter to the live overlapping lock. Best-effort: a lost race still leaves the LOCKED result."""
    try:
        now = utcnow()
        for fp, d in all_locks(root):
            if not d or is_expired(d, now) or not overlaps(d["path"], rel) or d.get("owner") == waiter:
                continue
            q = [x for x in (d.get("queue") or []) if isinstance(x, dict) and x.get("agent")]
            if any(x.get("agent") == waiter for x in q):
                return d
            q.append({"agent": waiter, "task": (task or "-")[:80], "since": iso(now)})
            d["queue"] = q
            replace_data(fp, d)
            return d
    except OSError:
        return None
    return None


def hierarchy_owner(root, rel):
    fp = os.path.join(root, "production", "team", "hierarchy.json")
    try:
        with open(fp, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError):
        return "—"
    agents = doc.get("agents") if isinstance(doc, dict) else None
    if not isinstance(agents, dict):
        return "—"
    rel_key = fix_path(rel).lower().rstrip("/")
    best, best_len = "—", -1
    for name, v in agents.items():
        if not isinstance(v, dict):
            continue
        for prefix in v.get("owns") or []:
            p = fix_path(str(prefix)).lower().rstrip("/")
            if p and (rel_key == p or rel_key.startswith(p + "/")) and len(p) > best_len:
                best, best_len = str(name), len(p)
    return best


@contextlib.contextmanager
def overlap_guard(root, wait=8.0):
    """One acquirer at a time, so a directory lock and a file under it cannot both survive."""
    g = os.path.join(locks_dir(root), ".overlap.lck")
    end = time.time() + wait
    held = False
    while time.time() < end:
        try:
            fd = os.open(g, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            held = True
            break
        except FileExistsError:
            if not young(g, 10):
                safe_remove(g)
                continue
            time.sleep(0.01)
    try:
        yield held
    finally:
        if held:
            safe_remove(g)


def acquire_one(root, rel, owner, task, ttl, purpose, state=None):
    with overlap_guard(root) as held:
        if not held:
            return "conflict", {"owner": "?", "path": rel, "expires": "?", "task": "?"}
        return acquire_one_locked(root, rel, owner, task, ttl, purpose, state)


def acquire_one_locked(root, rel, owner, task, ttl, purpose, state=None):
    """Returns (status, data) status in created|renewed|conflict."""
    ld = locks_dir(root)
    fp = os.path.join(ld, lock_name(rel))
    now = utcnow()
    data = fresh_lock(rel, owner, task, purpose, now, ttl, state)
    conf = foreign_conflicts(root, rel, owner)
    if conf:
        return "conflict", conf[0]
    for attempt in range(3):
        try:
            write_new(fp, data)
            break
        except FileExistsError:
            cur = read_lock(fp)
            if cur is None:
                if not os.path.exists(fp):
                    continue
                if young(fp):  # being written by another process right now
                    return "conflict", {"owner": "?", "path": rel, "expires": "?", "task": "?"}
            elif not is_expired(cur, now):
                if cur["owner"] == owner:
                    carry_hold(data, cur, state)
                    replace_data(fp, data)
                    return "renewed", data
                return "conflict", cur
            # expired or corrupt: take over under the guard so two takers cannot both win
            with takeover_guard(fp) as held:
                if not held:
                    return "conflict", {"owner": "?", "path": rel, "expires": "?", "task": "?"}
                again = read_lock(fp)
                if (again is None and not young(fp)) or (again is not None and is_expired(again, utcnow())):
                    safe_remove(fp)
                elif again is not None and again["owner"] == owner:
                    carry_hold(data, again, state)
                    replace_data(fp, data)
                    return "renewed", data
                elif again is not None:
                    return "conflict", again
    else:
        return "conflict", {"owner": "?", "path": rel, "expires": "?", "task": "?"}
    # directory-prefix race: after creating, yield to an older overlapping foreign lock
    mine = (data["started"], owner)
    for other in foreign_conflicts(root, rel, owner, skip_file=fp):
        if (other.get("started", ""), other["owner"]) <= mine:
            safe_remove(fp)
            return "conflict", other
    return "created", data


def cmd_acquire(a):
    root = find_root(a.root)
    owner = a.owner or os.environ.get("CCGS_AGENT") or "session"
    ttl = max(1, min(a.ttl, MAX_TTL_MIN))
    state = getattr(a, "state", None)
    done, rc = [], 0
    for p in a.paths:
        try:
            rel = norm_rel(root, p)
        except ValueError as e:
            print("ERROR: %s" % e, file=sys.stderr)
            rc = 2
            break
        try:
            dec = B.decide(root, owner, rel)
        except ValueError as e:
            print("ERROR: %s" % e, file=sys.stderr)
            rc = 2
            break
        if dec["verdict"] != "allow":
            try:
                B.note_decision(root, owner, rel, dec, task=a.task or "-")
            except (OSError, ValueError) as e:
                print("ERROR: impact log: %s" % e, file=sys.stderr)
            print(B.explain(dec, owner), file=sys.stderr)
            rc = 1
            break
        elif dec.get("via") == "agreement":
            try:
                B.note_decision(root, owner, rel, dec, task=a.task or "-")
            except (OSError, ValueError) as e:
                print("ERROR: impact log: %s" % e, file=sys.stderr)
        if (os.environ.get("CCGS_TRUTH_MODE") or "enforce").lower() != "off":
            try:
                gdec = G.decide(root, owner, rel)
            except ValueError as e:
                print("ERROR: %s" % e, file=sys.stderr)
                rc = 2
                break
            if gdec["verdict"] != "allow":
                print(G.explain(gdec), file=sys.stderr)
                rc = 1
                break
        st, d = acquire_one(root, rel, owner, a.task or "-", ttl, a.purpose or "", state)
        if st == "conflict":
            if d.get("owner") not in (None, "", "?", owner):
                queued = enqueue(root, rel, owner, a.task or "-")
                if queued and any(isinstance(x, dict) and x.get("agent") == owner for x in (queued.get("queue") or [])):
                    print("QUEUED %s behind %s" % (owner, queued.get("owner")), file=sys.stderr)
            print("LOCKED %s by %s (task %s) until %s" % (rel, d.get("owner"), d.get("task"), d.get("expires")), file=sys.stderr)
            rc = 1
            break
        cid = attach_change(root, rel, owner, a.task or "-") if st == "created" else ""
        done.append((rel, st, cid))
        print("%s %s (owner=%s, expires %s)" % (st.upper(), rel, owner, d["expires"]))
    if rc:  # all-or-nothing: undo the locks created in this call (a renewed lock stays)
        for rel, st, cid in done:
            if st == "created":
                safe_remove(os.path.join(locks_dir(root), lock_name(rel)))
                drop_change(root, cid)
    return rc


def queue_agents(d):
    return [x.get("agent") for x in (d.get("queue") or []) if isinstance(x, dict) and x.get("agent") and x.get("agent") != d.get("owner")]


def release_held(root, fp, d, force_drop):
    """Empty queue: delete the lock. A live queue passes the file to the first waiter. Expiry never promotes."""
    queue = queue_agents(d)
    cid = d.get("change_id") or ""
    if force_drop or is_expired(d) or not queue:
        extra = {"queue_dropped": queue} if queue else None
        close_change(root, cid, "expired" if is_expired(d) else "released", extra)
        safe_remove(fp)
        return "RELEASED %s" % d["path"]
    close_change(root, cid, "released")
    nxt = queue[0]
    rest = queue[1:]
    nxt_item = next(x for x in (d.get("queue") or []) if isinstance(x, dict) and x.get("agent") == nxt)
    now = utcnow()
    data = fresh_lock(d["path"], nxt, nxt_item.get("task") or "-", "passed from %s" % d.get("owner"), now, DEFAULT_TTL_MIN, "editing")
    data["queue"] = [x for x in (d.get("queue") or []) if isinstance(x, dict) and x.get("agent") in rest]
    replace_data(fp, data)
    cid2 = open_change(root, d["path"], nxt, data["task"])
    if cid2:
        cur = read_lock(fp)
        if cur and cur.get("owner") == nxt:
            cur["change_id"] = cid2
            try:
                replace_data(fp, cur)
            except OSError:
                pass
    return "PASSED %s to %s" % (d["path"], nxt)


def cmd_release(a):
    root = find_root(a.root)
    owner = a.owner or os.environ.get("CCGS_AGENT") or "session"
    rc = 0
    if a.all:
        for fp, d in all_locks(root):
            if d is not None and d["owner"] == owner:
                print(release_held(root, fp, d, force_drop=False))
        return 0
    for p in a.paths:
        try:
            rel = norm_rel(root, p)
        except ValueError as e:
            print("ERROR: %s" % e, file=sys.stderr)
            return 2
        fp = os.path.join(locks_dir(root), lock_name(rel))
        d = read_lock(fp) if os.path.exists(fp) else None
        if not os.path.exists(fp):
            print("NOT LOCKED %s" % rel)
        elif d is None:
            safe_remove(fp)
            print("RELEASED %s" % rel)
        elif d["owner"] != owner and not a.force and not is_expired(d):
            print("REFUSED %s is held by %s (use --force as an authorised lead)" % (rel, d["owner"]), file=sys.stderr)
            rc = 1
        else:
            print(release_held(root, fp, d, force_drop=d["owner"] != owner))
    return rc


def fmt(d, now):
    state = "EXPIRED" if is_expired(d, now) else "live"
    return "%-7s %-14s task=%-10s until %s  %s%s" % (
        state, d["owner"], d.get("task", "-"), d.get("expires"), d["path"],
        ("  # " + d["purpose"]) if d.get("purpose") else "")


def cmd_status(a):
    root = find_root(a.root)
    now = utcnow()
    if a.path:
        rel = norm_rel(root, a.path)
        hits = [d for fp, d in all_locks(root) if d and not is_expired(d, now) and overlaps(d["path"], rel)]
        if not hits:
            print("FREE %s" % rel)
            return 0
        for d in hits:
            print(fmt(d, now))
        if a.owner and all(d["owner"] == a.owner for d in hits):
            return 0
        return 1
    return cmd_list(argparse.Namespace(root=a.root, all=False, json=False))


def cmd_list(a):
    root = find_root(a.root)
    now = utcnow()
    rows = [d for fp, d in all_locks(root) if d is not None and (a.all or not is_expired(d, now))]
    bad = [fp for fp, d in all_locks(root) if d is None]
    if a.json:
        print(json.dumps({"locks": rows, "corrupt": [os.path.basename(b) for b in bad]}, indent=2))
        return 0
    if not rows and not bad:
        print("No live locks.")
    for d in rows:
        print(fmt(d, now))
    for b in bad:
        print("CORRUPT %s" % os.path.basename(b))
    return 0


def cmd_gc(a):
    root = find_root(a.root)
    now = utcnow()
    n = 0
    d = os.path.join(root, LOCK_DIR)
    if not os.path.isdir(d):
        return 0
    for name in sorted(os.listdir(d)):
        fp = os.path.join(d, name)
        try:
            if name.endswith(".lock"):
                data = read_lock(fp)
                stale = (data is None and not young(fp, 60)) or (data is not None and is_expired(data, now))
                if not stale:
                    continue
                if a.dry_run:
                    n += 1
                    if not a.quiet:
                        print("WOULD REMOVE %s" % name)
                    continue
                with takeover_guard(fp) as held:
                    if not held:
                        continue
                    again = read_lock(fp)  # re-check: the owner may have renewed it meanwhile
                    if (again is None and not young(fp, 60)) or (again is not None and is_expired(again, utcnow())):
                        # Expiry does not promote the queue. Waiters must acquire again.
                        if again and again.get("change_id"):
                            dropped = queue_agents(again)
                            close_change(root, again.get("change_id"), "expired", {"queue_dropped": dropped} if dropped else None)
                        if safe_remove(fp):
                            n += 1
                            if not a.quiet:
                                print("REMOVED %s" % name)
            elif (".tmp" in name or ".dead-" in name or name.endswith(".takeover")) and not young(fp, 60):
                n += 1
                if not a.dry_run:
                    safe_remove(fp)
        except OSError:
            continue
    if not a.quiet:
        print("gc: %d item(s) %s" % (n, "found" if a.dry_run else "removed"))
    return 0


def heartbeat(a):
    """Record that the hook actually ran (hooks can be silently skipped by the harness: team.py status shows this)."""
    try:
        root = find_root(a.root)
        os.makedirs(os.path.join(root, LOCK_DIR), exist_ok=True)
        with open(os.path.join(root, LOCK_DIR, ".guard-heartbeat"), "w", encoding="utf-8") as f:
            f.write(iso(utcnow()) + "\n")
    except Exception:
        pass


def cmd_guard(a):
    """PreToolUse hook. Fail-open: any internal error => exit 0."""
    try:
        mode = (os.environ.get("CCGS_LOCK_MODE") or "block").lower()
        heartbeat(a)
        raw = ""
        if sys.stdin is not None and not sys.stdin.isatty():
            raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        data = json.loads(raw.lstrip("\ufeff")) if raw.strip() else {}
        if not isinstance(data, dict):
            return 0
        ti = data.get("tool_input") or {}
        if not isinstance(ti, dict):
            return 0
        p = ti.get("file_path") or ti.get("notebook_path")
        if not p:
            return 0
        root = find_root(a.root)
        if not isinstance(p, str) or not os.path.isdir(root):
            return 0
        try:
            rel = norm_rel(root, p)
        except ValueError:
            return 0
        low = rel.lower()
        if any(low.startswith(x) for x in EXEMPT_PREFIXES):
            return 0
        caller = data.get("agent_type") or os.environ.get("CCGS_AGENT")
        caller = caller if isinstance(caller, str) and caller else None
        who = caller or "session"
        if caller and (os.environ.get("CCGS_BOUNDARY_MODE") or "enforce").lower() != "off":
            dec = B.decide(root, caller, rel)
            if dec["verdict"] != "allow" or dec.get("via") == "agreement":
                try:
                    B.note_decision(root, caller, rel, dec, task="-")
                except (OSError, ValueError):
                    pass
            if dec["verdict"] != "allow":
                print(B.explain(dec, caller), file=sys.stderr)
                return 2
        if caller and (os.environ.get("CCGS_TRUTH_MODE") or "enforce").lower() != "off":
            try:
                gdec = G.decide(root, caller, rel)
            except ValueError as e:
                print("ERROR: %s" % e, file=sys.stderr)
                return 2
            if gdec["verdict"] != "allow":
                print(G.explain(gdec), file=sys.stderr)
                return 2
        if mode == "off":
            return 0
        now = utcnow()
        held = [d for fp, d in all_locks(root) if d and not is_expired(d, now) and overlaps(d["path"], rel)]
        foreign = [d for d in held if d["owner"] != who]
        mine = [d for d in held if d["owner"] == who]
        if foreign and not mine:
            d = foreign[0]
            msg = "LOCK: %s is locked by %s (task %s) until %s. Do not edit it; hand off or wait: python tools/locks.py status %s" % (
                rel, d["owner"], d.get("task"), d.get("expires"), rel)
            if caller and mode != "warn":
                print(msg, file=sys.stderr)
                return 2
            emit_context(msg + " (caller unknown or warn mode: advisory only)")
            return 0
        if not held and mode == "require" and caller:
            print("LOCK: acquire a lock first: python tools/locks.py acquire %s --owner %s --task <id>" % (rel, caller), file=sys.stderr)
            return 2
        if not held and mode == "warn":  # default is silent: advisories on every edit would flood the model's context
            emit_context("No lock held on %s. Team rule: acquire before editing: python tools/locks.py acquire %s --owner <agent> --task <id>; release when done." % (rel, rel))
        return 0
    except Exception:
        return 0


DESTRUCTIVE = (
    re.compile(r"(^|[;&|(]\s*)find\b[^;&|]*\s-delete\b"),
    re.compile(r"(^|[;&|(]\s*)find\b[^;&|]*-exec(dir)?\s+(rm|del|unlink|rmdir)\b"),
    re.compile(r"\bxargs(\s+-\S+(\s+[^\s-]\S*)?)*\s+(sudo\s+)?(rm|del|unlink|rmdir)\b"),
)


def strip_quoted(cmd):
    """Remove quoted strings and heredoc bodies so words inside commit messages or code never match."""
    cmd = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?\n\1\b", " ", cmd, flags=re.S)
    cmd = re.sub(r"'[^']*'", "''", cmd)
    return re.sub(r'"(?:\\.|[^"\\])*"', '""', cmd)


def is_destructive_bulk_delete(cmd):
    bare = strip_quoted(cmd)
    return any(p.search(bare) for p in DESTRUCTIVE)


def cmd_guard_bash(a):
    """PreToolUse hook for Bash/PowerShell: blocks only bulk deletes (find -delete, find -exec rm, xargs rm).
    Everything else (git branch -d, commit messages containing 'del', code with 'except ... as e:') is allowed. Fail-open."""
    try:
        if (os.environ.get("CCGS_LOCK_MODE") or "block").lower() == "off":
            return 0
        heartbeat(a)
        raw = ""
        if sys.stdin is not None and not sys.stdin.isatty():
            raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        data = json.loads(raw.lstrip("\ufeff")) if raw.strip() else {}
        ti = data.get("tool_input") if isinstance(data, dict) else None
        cmd = ti.get("command") if isinstance(ti, dict) else None
        if isinstance(cmd, str) and is_destructive_bulk_delete(cmd):
            print("BLOCKED: bulk delete (find -delete / find -exec rm / xargs rm) is not allowed; delete named files one by one "
                  "after `python tools/locks.py acquire`, or ask the user.", file=sys.stderr)
            return 2
        return 0
    except Exception:
        return 0


def emit_context(text):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": text}}))


def cmd_board(a):
    root = find_root(a.root)
    now = utcnow()
    rows, covered = [], []
    for _fp, d in all_locks(root):
        if not d or is_expired(d, now):
            continue
        q = [role_label(x.get("agent")) for x in (d.get("queue") or []) if isinstance(x, dict) and x.get("agent")]
        rows.append((d["path"], role_label(d.get("owner")), board_state(d), ", ".join(q) if q else "—"))
        covered.append(d["path"])
    for p in a.paths or []:
        rel = norm_rel(root, p)
        if any(overlaps(c, rel) for c in covered):
            continue
        who = hierarchy_owner(root, rel)
        rows.append((rel, role_label(who), "Wolny", "—"))
        covered.append(rel)
    if not rows:
        print("(brak blokad)")
        return 0
    headers = ("Plik", "Właściciel", "Stan", "Kolejka")
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    def line(cells):
        return "  ".join(cells[i].ljust(widths[i]) for i in range(len(cells))).rstrip()

    print(line(headers))
    print(line(tuple("-" * w for w in widths)))
    for row in rows:
        print(line(row))
    return 0


def cmd_pre_merge(a):
    root = find_root(a.root)
    owner = a.owner or os.environ.get("CCGS_AGENT") or "session"
    now = utcnow()
    bad = []
    for p in a.paths:
        rel = norm_rel(root, p)
        for _fp, d in all_locks(root):
            if d and not is_expired(d, now) and d.get("owner") != owner and overlaps(d.get("path", ""), rel):
                bad.append("LOCK %s held by %s until %s" % (d.get("path"), d.get("owner"), d.get("expires")))
        for rec in iter_changes(root):
            if rec.get("status") == "open" and rec.get("owner") != owner and overlaps(rec.get("path", ""), rel):
                bad.append("CHANGE %s open by %s on %s" % (rec.get("id"), rec.get("owner"), rec.get("path")))
    if bad:
        for line in bad:
            print(line, file=sys.stderr)
        print("PRE-MERGE BLOCKED", file=sys.stderr)
        return 1
    print("PRE-MERGE OK")
    return 0


def cmd_changes(a):
    root = find_root(a.root)
    rows = [r for r in iter_changes(root) if not a.status or r.get("status") == a.status]
    if a.json:
        print(json.dumps({"changes": rows}, indent=2, ensure_ascii=False))
        return 0
    if not rows:
        print("No change records.")
        return 0
    for r in rows:
        snap = "snapshot" if r.get("snapshot") else (r.get("reason") or "no-snapshot")
        print("%s  %-12s %-18s %s  %s" % (r.get("id"), r.get("status"), r.get("owner"), r.get("path"), snap))
    return 0


def cmd_rollback(a):
    root = find_root(a.root)
    owner = a.owner or os.environ.get("CCGS_AGENT") or "session"
    rec = read_change(root, a.change_id)
    if not rec:
        print("ERROR: no change record %s" % a.change_id, file=sys.stderr)
        return 2
    if rec.get("status") != "open":
        print("REFUSED %s is %s (rollback only while the change is open)" % (rec["id"], rec.get("status")), file=sys.stderr)
        return 1
    if rec.get("owner") != owner and not a.force:
        print("REFUSED %s belongs to %s" % (rec["id"], rec.get("owner")), file=sys.stderr)
        return 1
    rel = rec.get("path") or ""
    now = utcnow()
    for _fp, d in all_locks(root):
        if d and not is_expired(d, now) and overlaps(d.get("path", ""), rel) and d.get("owner") != owner and not a.force:
            print("REFUSED %s is held by %s" % (rel, d.get("owner")), file=sys.stderr)
            return 1
    try:
        target = abs_inside(root, rel) if not str(rel).endswith("/") else None
    except ValueError as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2
    if not rec.get("snapshot"):
        if rec.get("reason") == "absent" and target and not os.path.isdir(target):
            if os.path.isfile(target):
                os.remove(target)
            rec["status"] = "reverted"
            rec["closed"] = iso(utcnow())
            write_change(root, rec)
            print("REVERTED %s %s (removed; it did not exist at acquire)" % (rec["id"], rel))
            return 0
        print("REFUSED %s has no snapshot (%s)" % (rec["id"], rec.get("reason") or "no-snapshot"), file=sys.stderr)
        return 1
    blob_path = os.path.join(root, CHANGE_DIR, rec["id"] + ".before")
    if not os.path.isfile(blob_path):
        print("REFUSED %s snapshot file is missing" % rec["id"], file=sys.stderr)
        return 1
    with open(blob_path, "rb") as f:
        blob = f.read()
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "wb") as f:
        f.write(blob)
    rec["status"] = "reverted"
    rec["closed"] = iso(utcnow())
    write_change(root, rec)
    print("REVERTED %s %s" % (rec["id"], rel))
    return 0


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):  # Polish characters must not crash a cp1250/cp852 console
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(prog="locks.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="project root (default: auto-detect)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("acquire"); s.add_argument("paths", nargs="+"); s.add_argument("--owner"); s.add_argument("--task")
    s.add_argument("--ttl", type=int, default=DEFAULT_TTL_MIN, help="minutes (default 120, max 1440)"); s.add_argument("--purpose")
    s.add_argument("--state", choices=LOCK_STATES, default=None, help="editing (Edycja) or locked (Zablokowany)")
    s.set_defaults(fn=cmd_acquire)
    s = sub.add_parser("release"); s.add_argument("paths", nargs="*"); s.add_argument("--owner"); s.add_argument("--all", action="store_true"); s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_release)
    s = sub.add_parser("status"); s.add_argument("path", nargs="?"); s.add_argument("--owner"); s.set_defaults(fn=cmd_status)
    s = sub.add_parser("list"); s.add_argument("--all", action="store_true"); s.add_argument("--json", action="store_true"); s.set_defaults(fn=cmd_list)
    s = sub.add_parser("board"); s.add_argument("paths", nargs="*"); s.set_defaults(fn=cmd_board)
    s = sub.add_parser("pre-merge"); s.add_argument("paths", nargs="+"); s.add_argument("--owner"); s.set_defaults(fn=cmd_pre_merge)
    s = sub.add_parser("changes"); s.add_argument("--status", default=""); s.add_argument("--json", action="store_true"); s.set_defaults(fn=cmd_changes)
    s = sub.add_parser("rollback"); s.add_argument("change_id"); s.add_argument("--owner"); s.add_argument("--force", action="store_true"); s.set_defaults(fn=cmd_rollback)
    s = sub.add_parser("gc"); s.add_argument("--dry-run", action="store_true"); s.add_argument("--quiet", action="store_true"); s.set_defaults(fn=cmd_gc)
    s = sub.add_parser("guard"); s.set_defaults(fn=cmd_guard)
    s = sub.add_parser("guard-bash"); s.set_defaults(fn=cmd_guard_bash)
    a = ap.parse_args(argv)
    if a.cmd == "release" and not a.all and not a.paths:
        ap.error("release needs paths or --all")
    try:
        return a.fn(a)
    except (OSError, ValueError) as e:
        print("ERROR: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
