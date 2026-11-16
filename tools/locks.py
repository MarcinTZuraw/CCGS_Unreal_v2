#!/usr/bin/env python3
"""locks.py - file-lock registry for the team system (stdlib only, Windows friendly).

Locks live in production/locks/<sanitized-path>~<hash8>.lock (JSON). One lock per
file (or directory prefix when the path ends with '/'). Locks expire; expired locks
are ignored and removed by `gc`. See docs/TEAM-SYSTEM-SPEC.md section 5.

Commands:
  acquire <path>... --owner A --task T [--ttl MIN] [--purpose TEXT]
  release <path>... | --all   --owner A [--force]
  status  [<path>] [--owner A]
  list    [--all] [--json]
  gc      [--dry-run] [--quiet]
  guard   (PreToolUse hook mode for Write/Edit/MultiEdit: JSON on stdin)
  guard-bash (PreToolUse hook for Bash/PowerShell: blocks bulk deletes AND shell writes (sed -i, tee, >, >>, cp/mv/rm,
              Set-Content ...) onto a path locked by another agent or on the protected-paths list)
  protected [<path>]  (print the protected-paths list; with a path: exit 1 when it is protected)

Honest limitation: the guard can only BLOCK when it knows who the caller is (hook field agent_type, or env CCGS_AGENT).
Without an identity it is advisory only. Shell analysis is a best-effort text scan, not a sandbox (see docs/TEAM-SYSTEM-SPEC.md 5.4).
Fail-closed (v1.3.0 draft): an unreadable hook payload, a missing project root or an internal error in guard/guard-bash
exits 2 (the tool call is blocked) with a message on stderr; CCGS_LOCK_MODE=off switches the guard off deliberately.

Exit codes: 0 ok, 1 conflict / locked by another owner, 2 usage or I/O error.
"""
import argparse
import contextlib
import datetime as dt
import fnmatch
import glob
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
import uuid

LOCK_DIR = os.path.join("production", "locks")
DEFAULT_TTL_MIN = 120
MAX_TTL_MIN = 1440
GUARD_GRACE_S = 10   # a lock file younger than this that cannot be parsed is "being written", not corrupt
EXEMPT_PREFIXES = (
    "production/locks/", "production/team/", "production/journal/",
    "production/handoffs/", "production/reviews/", "production/gaps/", "production/questions/",
    "production/memory/", "production/session-state/", "production/session-logs/",
    ".claude/agent-memory/", ".git/",
)

# Project-neutral default protected paths (spec 5.6). Basename patterns match at any depth; patterns with '/' are anchored at the
# project root ('**/' prefix = any depth); a trailing '/' means "everything below". Edits to a protected path are blocked (caller
# identified) unless the caller holds a lock it acquired explicitly on that exact path. Extend/relax per project in
# production/team/protected-paths.txt ('pattern' adds, '!pattern' removes a default or adds an exception, '#' comments).
PROTECTED_DEFAULT = (
    ".env", ".env.*", "*.pem", "*.key", "*.p12", "*.pfx", "*.jks", "*.keystore",
    "id_rsa", "id_rsa.*", "id_dsa", "id_dsa.*", "id_ecdsa", "id_ecdsa.*", "id_ed25519", "id_ed25519.*",
    ".netrc", ".pypirc", "credentials.json", "service-account*.json",
    "secrets/", "**/secrets/", ".git/", "**/.git/", ".ssh/", "**/.ssh/",
)
PROTECTED_SAFE = (".env.example", ".env.sample", ".env.template", ".env.dist", "*.pub")  # never protected by the defaults
PROTECTED_FILE = "production/team/protected-paths.txt"


def utcnow():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    try:
        return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except (ValueError, TypeError):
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
        except (OSError, ValueError):  # ValueError covers json.JSONDecodeError and UnicodeDecodeError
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


def acquire_one(root, rel, owner, task, ttl, purpose):
    """Returns (status, data) status in created|renewed|conflict."""
    ld = locks_dir(root)
    fp = os.path.join(ld, lock_name(rel))
    now = utcnow()
    data = {
        "path": rel, "owner": owner, "task": task, "purpose": purpose,
        "started": iso(now), "expires": iso(now + dt.timedelta(minutes=ttl)),
    }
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
                    data["started"] = cur.get("started", data["started"])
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
                    data["started"] = again.get("started", data["started"])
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
    done, rc = [], 0
    for p in a.paths:
        try:
            rel = norm_rel(root, p)
        except ValueError as e:
            print("ERROR: %s" % e, file=sys.stderr)
            rc = 2
            break
        st, d = acquire_one(root, rel, owner, a.task or "-", ttl, a.purpose or "")
        if st == "conflict":
            print("LOCKED %s by %s (task %s) until %s" % (rel, d.get("owner"), d.get("task"), d.get("expires")), file=sys.stderr)
            rc = 1
            break
        done.append((rel, st))
        print("%s %s (owner=%s, expires %s)" % (st.upper(), rel, owner, d["expires"]))
    if rc:  # all-or-nothing: undo the locks created in this call
        for rel, st in done:
            if st == "created":
                safe_remove(os.path.join(locks_dir(root), lock_name(rel)))
    return rc


def cmd_release(a):
    root = find_root(a.root)
    owner = a.owner or os.environ.get("CCGS_AGENT") or "session"
    rc = 0
    if a.all:
        for fp, d in all_locks(root):
            if d is not None and d["owner"] == owner:
                safe_remove(fp)
                print("RELEASED %s" % d["path"])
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
        elif d is not None and d["owner"] != owner and not a.force and not is_expired(d):
            print("REFUSED %s is held by %s (use --force as an authorised lead)" % (rel, d["owner"]), file=sys.stderr)
            rc = 1
        else:
            safe_remove(fp)
            print("RELEASED %s" % rel)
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
        if not os.path.isdir(root):
            return  # never create a missing project root as a side effect
        os.makedirs(os.path.join(root, LOCK_DIR), exist_ok=True)
        with open(os.path.join(root, LOCK_DIR, ".guard-heartbeat"), "w", encoding="utf-8") as f:
            f.write(iso(utcnow()) + "\n")
    except (OSError, ValueError):
        pass


def _seg_match(low, pat):
    pat = fix_path(pat).lower()
    anywhere = pat.startswith("**/")
    if anywhere:
        pat = pat[3:]
    is_dir = pat.endswith("/")
    pat = pat.rstrip("/")
    segs = low.rstrip("/").split("/")
    if "/" not in pat and not is_dir:
        return fnmatch.fnmatchcase(segs[-1], pat)
    ps = pat.split("/")
    if is_dir:
        for s in (range(0, len(segs) - len(ps) + 1) if anywhere else [0]):
            if len(segs) >= len(ps) and all(fnmatch.fnmatchcase(segs[s + i], ps[i]) for i in range(len(ps))):
                return True
        return False
    if anywhere:
        return any(fnmatch.fnmatchcase("/".join(segs[i:]), pat) for i in range(len(segs)))
    return fnmatch.fnmatchcase("/".join(segs), pat)


def load_protected(root):
    """(patterns, safe_patterns) = defaults adjusted by production/team/protected-paths.txt."""
    pats, safe = list(PROTECTED_DEFAULT), list(PROTECTED_SAFE)
    try:
        with open(os.path.join(root, *PROTECTED_FILE.split("/")), "r", encoding="utf-8-sig", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        lines = []
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("!"):
            neg = fix_path(s[1:].strip())
            if neg.lower() in [p.lower() for p in pats]:
                pats = [p for p in pats if p.lower() != neg.lower()]
            else:
                safe.append(neg)
        else:
            pats.append(fix_path(s))
    return pats, safe


def is_protected(root, rel):
    low = fix_path(rel).lower()
    pats, safe = load_protected(root)
    if any(_seg_match(low, s) for s in safe):
        return False
    return any(_seg_match(low, p) for p in pats)


def evaluate(root, rel, caller, mode):
    """Decide about one edit target. Returns None (allow) | ("block", msg) | ("advise", msg).
    Blocking needs a known caller: without identity every finding is advisory only."""
    low = rel.lower()
    who = caller or "session"
    now = utcnow()
    pmode = (os.environ.get("CCGS_PROTECTED_MODE") or "block").lower()
    can_block = bool(caller) and mode != "warn"
    unknown = ("" if caller else " (advisory only: caller not identified - no agent_type in the hook input and CCGS_AGENT unset, "
               "so this edit is NOT blocked; set CCGS_AGENT=<agent> to make the guard enforce)")
    held = [d for fp, d in all_locks(root) if d and not is_expired(d, now) and overlaps(d["path"], rel)]
    foreign = [d for d in held if d["owner"] != who]
    mine = [d for d in held if d["owner"] == who]
    if pmode != "off":
        if low.startswith("production/locks/"):
            lf = os.path.join(root, *rel.split("/"))
            d = read_lock(lf) if low.endswith(".lock") and os.path.isfile(lf) else None
            if d and d["owner"] != who and not is_expired(d, now):
                msg = "PROTECTED: %s is the lock record of %s; do not edit or delete another agent's lock by hand (python tools/locks.py release ... --force is the lead's tool)." % (rel, d["owner"])
                return ("block", msg) if can_block and pmode != "warn" else ("advise", msg + unknown)
        elif is_protected(root, rel) and not mine:
            msg = ("PROTECTED: %s is on the protected-paths list (secrets, key files, .git internals; list: python tools/locks.py protected). "
                   "If the change is really intended, acquire it explicitly first: python tools/locks.py acquire %s --owner <you> --task <id>" % (rel, rel))
            if not foreign:
                return ("block", msg) if can_block and pmode != "warn" else ("advise", msg + unknown)
    if any(low.startswith(x) for x in EXEMPT_PREFIXES):
        return None
    if foreign and not mine:
        d = foreign[0]
        msg = "LOCK: %s is locked by %s (task %s) until %s. Do not edit it; hand off or wait: python tools/locks.py status %s" % (
            rel, d["owner"], d.get("task"), d.get("expires"), rel)
        return ("block", msg) if can_block else ("advise", msg + (unknown or " (warn mode: advisory only)"))
    if not held and mode == "require" and caller:
        return ("block", "LOCK: acquire a lock first: python tools/locks.py acquire %s --owner %s --task <id>" % (rel, caller))
    if not held and mode == "warn":  # default is silent: advisories on every edit would flood the model's context
        return ("advise", "No lock held on %s. Team rule: acquire before editing: python tools/locks.py acquire %s --owner <agent> --task <id>; release when done." % (rel, rel))
    return None


def caller_of(data):
    caller = data.get("agent_type") or os.environ.get("CCGS_AGENT")
    return caller if isinstance(caller, str) and caller else None


# Path-like keys of tool_input that name a file a tool writes. Write/Edit/MultiEdit: file_path; NotebookEdit: notebook_path;
# MCP write tools (e.g. a filesystem server's write_file/edit_file/move_file/create_directory): path, destination/source, paths[].
PATH_KEYS = ("file_path", "notebook_path")
MCP_PATH_KEYS = ("path", "file_path", "destination", "source", "target", "new_path", "old_path", "paths")


def read_hook_input():
    """The hook payload as a dict. Raises HookInputError when stdin holds something that is not a JSON object;
    an empty stdin is {} (nothing to check)."""
    raw = ""
    if sys.stdin is not None and not sys.stdin.isatty():
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    if not raw.strip():
        return {}
    try:
        data = json.loads(raw.lstrip("\ufeff"))
    except ValueError as e:
        raise HookInputError("hook input is not valid JSON (%s)" % e)
    return data if isinstance(data, dict) else {}


class HookInputError(ValueError):
    pass


def fail_closed(what, e):
    """Fail-closed verdict for the PreToolUse guards: exit 2 blocks the tool call; stderr is the reason Claude sees."""
    print("lock-guard (%s): cannot check this call (%s: %s) - blocked (fail-closed). Fix the cause, or switch the guard off "
          "deliberately with CCGS_LOCK_MODE=off." % (what, type(e).__name__, e), file=sys.stderr)
    return 2


def guard_paths(data):
    """Write targets named in the payload (strings only)."""
    ti = data.get("tool_input") or {}
    if not isinstance(ti, dict):
        return []
    tool = data.get("tool_name") if isinstance(data.get("tool_name"), str) else ""
    keys = MCP_PATH_KEYS if tool.startswith("mcp__") else PATH_KEYS
    out = []
    for k in keys:
        v = ti.get(k)
        for x in (v if isinstance(v, list) else [v]):
            if isinstance(x, str) and x and x not in out:
                out.append(x)
    return out


def cmd_guard(a):
    """PreToolUse hook for Write/Edit/MultiEdit/NotebookEdit and MCP write tools. Fail-closed (v1.3.0 draft): an unreadable
    payload, a missing project root or any internal error => exit 2 with the reason on stderr. A payload without a write
    target, and a target outside the project, are allowed (nothing to guard)."""
    try:
        mode = (os.environ.get("CCGS_LOCK_MODE") or "block").lower()
        if mode == "off":
            return 0
        heartbeat(a)
        data = read_hook_input()
        paths = guard_paths(data)
        if not paths:
            return 0
        root = find_root(a.root)
        if not os.path.isdir(root):
            raise OSError("project root %r does not exist" % root)
        caller = caller_of(data)
        notes = []
        rels = []
        for p in paths:
            try:
                rels.append(norm_rel(root, p))
            except ValueError:
                pass
        st = stop_check(root, caller, rels=rels) if rels else None
        if st and st[0] == "block":
            print(st[1], file=sys.stderr)
            return 2
        if st:
            notes.append(st[1])
        for p in paths:
            try:
                rel = norm_rel(root, p)
            except ValueError:
                continue  # outside the project root: not ours to guard
            res = evaluate(root, rel, caller, mode)
            if res is None:
                continue
            if res[0] == "block":
                print(res[1], file=sys.stderr)
                return 2
            notes.append(res[1])
        if notes:
            emit_context(" | ".join(notes[:3]))
        return 0
    except Exception as e:  # noqa: BLE001 - fail-closed: whatever broke, the edit must not slip through unchecked
        return fail_closed("guard", e)


DESTRUCTIVE = (
    re.compile(r"(^|[;&|(]\s*)find\b[^;&|]*\s-delete\b"),
    re.compile(r"(^|[;&|(]\s*)find\b[^;&|]*-exec(dir)?\s+(rm|del|unlink|rmdir)\b"),
    re.compile(r"\bxargs(\s+-\S+(\s+[^\s-]\S*)?)*\s+(sudo\s+)?(rm|del|unlink|rmdir)\b"),
)


GIT_GLOBAL_WITH_VALUE = ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path")


def dangerous_git(words):
    """Reason string when a segment is `git push --force|-f|+refspec`, `git reset --hard` or `git clean -f` (any spelling the
    settings.json deny list targets, also after `cd x &&`, `env`, `git -C dir`), else None."""
    i = 0
    while i < len(words) and (re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[i]) or words[i].lower() in SH_WRAPPERS):
        i += 1
    if i >= len(words) or re.sub(r"\.exe$", "", re.split(r"[\\/]", words[i])[-1].lower()) != "git":
        return None
    j = i + 1
    while j < len(words) and words[j].startswith("-"):
        j += 2 if words[j] in GIT_GLOBAL_WITH_VALUE else 1
    if j >= len(words):
        return None
    sub, args = words[j].lower(), words[j + 1:]
    shorts = "".join(x[1:] for x in args if re.match(r"^-[A-Za-z]+$", x))
    if sub == "push" and (any(x == "--force" or x.startswith(("--force-with-lease", "--force-if-includes", "--force=")) or x == "--mirror"
                              or x.startswith("+") or (":" in x and x.split(":")[0].startswith("+")) for x in args) or "f" in shorts):
        return "git push --force / -f / +refspec / --mirror rewrites remote history"
    if sub == "reset" and "--hard" in args:
        return "git reset --hard discards uncommitted work"
    if sub == "clean" and ("--force" in args or "f" in shorts):
        return "git clean -f deletes untracked files"
    return None


INTERPRETERS = re.compile(r"^(python(\d+(\.\d+)*)?|py|pythonw|node|nodejs|deno|bun|perl|ruby|php)$")
# Calls that write, move or delete files from inline interpreter code (python -c, node -e, perl -e, ruby -e, php -r).
CODE_WRITES = re.compile(
    r"open\s*\([^,()]*,\s*(mode\s*=\s*)?['\"][rbt]*[wax+][rwxabt+]*['\"]|\.write_(text|bytes)\s*\(|\bos\.(remove|unlink|rename|replace|rmdir|removedirs|truncate)\s*\("
    r"|\bshutil\.(rmtree|move|copy\w*)\s*\(|\.(unlink|rmdir|rename|replace|touch)\s*\(|\bfs\.\w*(write|append|unlink|rm|rename|copy|truncate)\w*\s*\("
    r"|\.(writeFile|appendFile|unlink|rm|rmdir|rename|copyFile|truncate|createWriteStream)\w*\s*\(|\bFile\.(write|delete|open)|\bunlink\b|\bfile_put_contents\b|>\s*\$?\w|\bFileUtils\.")
CODE_STR = re.compile(r"\"((?:\\.|[^\"\\])*)\"|'((?:\\.|[^'\\])*)'")


def code_write_targets(code):
    """String literals of inline interpreter code that WRITES files (best effort: every literal is a candidate path; only
    the ones that resolve to a locked/protected path inside the project change the verdict)."""
    if not CODE_WRITES.search(code or ""):
        return []
    out = []
    for m in CODE_STR.finditer(code):
        v = m.group(1) if m.group(1) is not None else m.group(2)
        if v and len(v) < 400 and "\n" not in v and not re.match(r"^[wrabx+t]{1,3}$", v):
            out.append(v)
    return out


SUBST = (re.compile(r"\$\(((?:[^()]|\([^()]*\))*)\)"), re.compile(r"`([^`]*)`"))


def substitutions(cmd):
    """Bodies of $(...) and `...` outside single quotes (also inside double quotes, where the shell still runs them)."""
    bare = re.sub(r"'[^']*'", "''", cmd)
    out = []
    for rx in SUBST:
        out += [m.group(1) for m in rx.finditer(bare) if m.group(1).strip()]
    return out


def all_segment_words(cmd, depth=0):
    """Word lists of every simple command in cmd, including $(...)/backtick bodies and bash -c / sh -c / powershell -Command /
    cmd /c payloads (depth 2)."""
    out = []
    bodies = [cmd] + (substitutions(cmd) if depth < 2 else [])
    for body in bodies:
        for words, _ in shell_segments(body):
            out.append(words)
            if depth >= 2 or not words:
                continue
            base = re.sub(r"\.exe$", "", re.split(r"[\\/]", words[0])[-1].lower())
            for k, x in enumerate(words[1:-1], 1):
                xl = x.lower()
                if base in ("bash", "sh", "zsh", "dash", "ksh") and xl == "-c":
                    out += all_segment_words(words[k + 1], depth + 1)
                    break
                if (base in ("powershell", "pwsh") and xl in ("-c", "-command")) or (base == "cmd" and xl in ("/c", "/k")):
                    out += all_segment_words(" ".join(words[k + 1:]), depth + 1)
                    break
    return out


def strip_quoted(cmd):
    """Remove quoted strings and heredoc bodies so words inside commit messages or code never match."""
    cmd = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?\n\1\b", " ", cmd, flags=re.S)
    cmd = re.sub(r"'[^']*'", "''", cmd)
    return re.sub(r'"(?:\\.|[^"\\])*"', '""', cmd)


def is_destructive_bulk_delete(cmd):
    bare = strip_quoted(cmd)
    return any(p.search(bare) for p in DESTRUCTIVE)


SH_WRAPPERS = ("sudo", "command", "env", "nohup", "time", "exec", "builtin", "nice", "stdbuf")
SH_REMOVE = ("rm", "unlink", "rmdir", "del", "erase", "rd", "ri", "remove-item")
SH_COPY = ("cp", "install", "copy", "cpi", "copy-item")
SH_MOVE = ("mv", "move", "mi", "move-item")
PS_PATH_PARAMS = ("-path", "-literalpath", "-filepath", "-lp", "-destination")
PS_VALUE_PARAMS = ("-value", "-encoding", "-stream", "-filter", "-include", "-exclude", "-itemtype", "-name", "-newname",
                   "-credential", "-width", "-inputobject", "-type", "-s", "-n")
PS_WRITE = ("set-content", "add-content", "out-file", "clear-content", "new-item", "rename-item", "sc", "ac", "ni", "rni")
INPLACE = re.compile(r"^-[A-Za-z]*i(\.\S*)?$|^--in-place(=.*)?$")


def shell_segments(cmd):
    """Quote-aware split of a Bash/PowerShell command line into [(words, redirect_targets)]. No expansion is done."""
    cmd = re.sub(r"(<<-?\s*['\"]?(\w+)['\"]?[^\n]*)\n.*?\n[ \t]*\2[ \t]*(?=\n|$)", r"\1", cmd, flags=re.S)
    segs, words, redirs, buf = [], [], [], []
    st = {"in": False, "exp": None}

    def flush():
        if st["in"]:
            w = "".join(buf)
            if st["exp"] == "out":
                redirs.append(w)
            elif st["exp"] != "skip":
                words.append(w)
            st["exp"] = None
        buf.clear()
        st["in"] = False

    def endseg():
        nonlocal words, redirs
        flush()
        st["exp"] = None
        if words or redirs:
            segs.append((words, redirs))
        words, redirs = [], []

    i, n = 0, len(cmd)
    while i < n:
        c = cmd[i]
        if c == "'":
            j = cmd.find("'", i + 1)
            j = n if j < 0 else j
            buf.append(cmd[i + 1:j]); st["in"] = True; i = j + 1; continue
        if c == '"':
            j = i + 1
            while j < n and cmd[j] != '"':
                if cmd[j] == "\\" and j + 1 < n and cmd[j + 1] in '"\\':
                    j += 1
                buf.append(cmd[j]); j += 1
            st["in"] = True; i = j + 1; continue
        if c == "\\":
            if i + 1 < n and cmd[i + 1] == "\n":
                i += 2; continue
            buf.append(c); st["in"] = True; i += 1; continue
        if c == "#" and not st["in"]:
            while i < n and cmd[i] != "\n":
                i += 1
            continue
        if c in " \t\r":
            flush(); i += 1; continue
        if c == "\n" or c in ";|()":
            endseg(); i += 1; continue
        if c == "&":
            if i + 1 < n and cmd[i + 1] == ">":
                flush(); i += 1  # '&>' : same as '>'
                c = ">"
            else:
                endseg(); i += 1; continue
        if c == ">":
            if st["in"] and "".join(buf).isdigit():
                buf.clear(); st["in"] = False  # fd number such as 2>
            else:
                flush()
            i += 1
            while i < n and cmd[i] in ">|&":
                i += 1
            st["exp"] = "out"; continue
        if c == "<":
            flush(); i += 1
            while i < n and cmd[i] in "<-":
                i += 1
            st["exp"] = "skip"; continue
        buf.append(c); st["in"] = True; i += 1
    endseg()
    return segs


def _abs(root, cwd, tok):
    t = (tok or "").strip()
    if not t or t in ("-", "/dev/null", "nul", "NUL", "$null") or t.startswith("&") or t.isdigit() or "$" in t or "`" in t or t.startswith("~"):
        return None
    t = fix_path(t)
    if os.name == "nt":
        m = re.match(r"^/([A-Za-z])/(.*)$", t)
        if m:
            t = m.group(1).upper() + ":/" + m.group(2)
    if not (os.path.isabs(t) or re.match(r"^[A-Za-z]:/", t)):
        t = os.path.join(cwd or root, t)
    return t


def seg_targets(words, redirs, depth=0):
    """Raw path tokens a command segment would modify (best-effort)."""
    out = list(redirs)
    i = 0
    while i < len(words) and (re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[i]) or words[i].lower() in SH_WRAPPERS):
        i += 1
    if i >= len(words):
        return out
    base = re.sub(r"\.exe$", "", re.split(r"[\\/]", words[i])[-1].lower())
    args = words[i + 1:]
    pos = [x for x in args if not x.startswith("-")]
    if base in ("bash", "sh", "zsh", "dash", "ksh", "powershell", "pwsh") and depth < 2:
        for k, x in enumerate(args[:-1]):
            if x.lower() in ("-c", "-command"):
                for s2, r2 in shell_segments(" ".join(args[k + 1:]) if base in ("powershell", "pwsh") else args[k + 1]):
                    out += seg_targets(s2, r2, depth + 1)
        return out
    if base == "cmd" and depth < 2:
        for k, x in enumerate(args[:-1]):
            if x.lower() in ("/c", "/k"):
                for s2, r2 in shell_segments(" ".join(args[k + 1:])):
                    out += seg_targets(s2, r2, depth + 1)
        return out
    if INTERPRETERS.match(base):
        for k, x in enumerate(args[:-1]):
            if x in ("-c", "-e", "-E", "--eval", "-r", "-p") or re.match(r"^-[a-zA-Z]*[ce]$", x) and base in ("perl", "ruby"):
                out += code_write_targets(args[k + 1])
                break
        if base not in ("perl", "ruby"):  # perl -i / ruby -i in-place edits are handled below
            return out
    if base == "tee":
        out += pos
    elif base in ("sed", "gsed", "perl", "ruby") and any(INPLACE.match(x) for x in args):
        out += pos
    elif base == "dd":
        out += [x[3:] for x in args if x.startswith("of=")]
    elif base == "truncate":
        out += pos
    elif base == "git" and args and args[0] in ("mv", "rm", "restore"):
        out += [x for x in args[1:] if not x.startswith("-")]
    elif base == "git" and args and args[0] == "checkout" and "--" in args:
        out += args[args.index("--") + 1:]
    elif base in PS_WRITE or base in SH_REMOVE or base in SH_COPY or base in SH_MOVE:
        named, plain, skip = [], [], False
        for k, x in enumerate(args):
            if skip:
                skip = False
                continue
            xl = x.lower()
            if xl in PS_PATH_PARAMS and k + 1 < len(args):
                named.append((xl, args[k + 1])); skip = True
            elif xl in PS_VALUE_PARAMS and base not in ("cp", "mv", "rm"):
                skip = True
            elif xl in ("-t", "--target-directory") and k + 1 < len(args) and base in SH_COPY + SH_MOVE:
                named.append(("-destination", args[k + 1])); skip = True
            elif xl.startswith("--target-directory="):
                named.append(("-destination", x.split("=", 1)[1]))
            elif not x.startswith("-"):
                plain.append(x)
        split = lambda v: [s for s in v.split(",")] if base not in ("cp", "mv") else [v]
        dest = [v for k, v in named if k == "-destination"]
        paths = [s for k, v in named if k != "-destination" for s in split(v)]
        srcs = paths + [s for v in plain for s in split(v)]
        if base in SH_COPY or base in SH_MOVE:
            if dest:
                dst = dest[0]
            elif len(srcs) >= 2:
                dst, srcs = srcs[-1], srcs[:-1]
            else:
                dst = None
            if dst:
                out.append(("DST", dst, srcs))
            if base in SH_MOVE:
                out += srcs
        else:
            out += srcs
    return out


def shell_write_targets(root, cwd, cmd):
    """Repo-relative paths a shell command line would write/delete/overwrite (deduplicated)."""
    res, seen = [], set()

    def add(c):
        try:
            r = norm_rel(root, c)
        except ValueError:
            return
        if r and not r.endswith("/") and os.path.isdir(c):
            r += "/"  # deleting/overwriting a directory touches every lock below it (overlaps() is prefix-based)
        if r.lower() not in seen:
            seen.add(r.lower())
            res.append(r)
    segs = shell_segments(cmd)
    for body in substitutions(cmd):  # $(...) / `...`: the shell runs these too
        segs += shell_segments(body)
    for words, redirs in segs:
        for tok in seg_targets(words, redirs):
            if isinstance(tok, tuple):  # copy/move: onto a file, or (existing directory) the files land inside it
                dst = _abs(root, cwd, tok[1])
                if not dst:
                    continue
                if tok[1].endswith(("/", "\\")) or os.path.isdir(dst):
                    for s in tok[2]:
                        add(os.path.join(dst, re.split(r"[\\/]", s.rstrip("/\\"))[-1]))
                else:
                    add(dst)
                continue
            ap = _abs(root, cwd, tok)
            if not ap:
                continue
            if re.search(r"[*?\[]", ap) and not os.path.exists(ap):
                for g in sorted(glob.glob(ap))[:50]:
                    add(g)
            else:
                add(ap)
    return res


STOP_WRITE_OK = ("production/team/", "production/journal/", "production/gaps/", "production/questions/", "production/handoffs/", "production/memory/",
                 "production/session-state/", "production/locks/")
STOP_CMD_OK = re.compile(r"^\s*(?:(?:python3?|py)(?:\s+-3(?:\.\d+)?)?\s+(?:\./)?tools/(?:step|team|locks|gate_precheck|toolchain|ask)\.py"
                         r"|git\s+(?:status|diff|log|show))(?:\s|$)")


def stop_check(root, caller, rels=None, cmd=None):
    """v1.3.0 draft STOP guard (runs inside the lock-guard hook, no extra process). While production/STOP exists an identified
    agent other than producer/user may only run the kit tools (step/team/locks/gate_precheck/toolchain/ask.py) or git status/diff/log,
    and write only team records (production/{team,journal,gaps,handoffs,memory,session-state,locks}/). Returns None (allowed),
    ("block", msg) or ("advise", msg) for an unidentified caller. CCGS_STOP_GUARD=off disables it."""
    if (os.environ.get("CCGS_STOP_GUARD") or "").lower() == "off" or not os.path.exists(os.path.join(root, "production", "STOP")):
        return None
    if caller in ("producer", "user"):
        return None
    if cmd is not None:
        if STOP_CMD_OK.match(cmd) and not re.search(r"[;&|`$<>\n]", cmd):
            return None
        what = "command: %s" % one_line_cmd(cmd)
    else:
        if all(r.startswith(STOP_WRITE_OK) and ".." not in r.split("/") for r in rels or []):
            return None
        what = "write: %s" % ", ".join(rels or [])
    msg = ("STOP is active (production/STOP): work is halted until the producer resumes (`python tools/step.py resume --by producer`). "
           "Allowed now: tools/step.py|team.py|locks.py|gate_precheck.py|toolchain.py|ask.py, git status/diff/log, team records under production/. "
           "Report what is missing and wait. (refused %s)" % what)
    return ("block", msg) if caller else ("advise", msg + " [advisory: caller not identified]")


def cmd_guard_bash(a):
    """PreToolUse hook for Bash/PowerShell. Blocks always: (1) bulk deletes (find -delete, find -exec rm, xargs rm) and
    (1b, v1.3.0 draft) git push --force/-f/+refspec/--mirror, git reset --hard, git clean -f (same set as the deny list,
    but also after `cd x &&`, `git -C dir`, inside bash -c / $(...)). Blocks when the caller is identified (otherwise advisory):
    (2) shell writes (redirection > >> , tee, sed -i / perl -i, cp/mv/install onto a path, rm/unlink, dd of=, truncate,
    Set-Content/Add-Content/Out-File/Copy-Item/Move-Item/Remove-Item, git mv/rm/restore/checkout --, bodies of $(...) and
    backticks, bash -c / powershell -Command / cmd /c, and inline interpreter code such as python -c that writes files)
    whose target is locked by another agent or protected. Everything else is allowed. Best-effort text scan: variables,
    aliases, scripts and programs that write files are not seen. Fail-closed (exit 2) on an unreadable payload or an error."""
    try:
        mode = (os.environ.get("CCGS_LOCK_MODE") or "block").lower()
        if mode == "off":
            return 0
        heartbeat(a)
        data = read_hook_input()
        ti = data.get("tool_input")
        cmd = ti.get("command") if isinstance(ti, dict) else None
        if not isinstance(cmd, str):
            return 0
        if is_destructive_bulk_delete(cmd):
            print("BLOCKED: bulk delete (find -delete / find -exec rm / xargs rm) is not allowed; delete named files one by one "
                  "after `python tools/locks.py acquire`, or ask the user.", file=sys.stderr)
            return 2
        why = next((w for w in (dangerous_git(ws) for ws in all_segment_words(cmd)) if w), None)
        if why:
            print("BLOCKED: %s; ask the user to run it themselves if it is really intended. (blocked: %s)" % (why, one_line_cmd(cmd)), file=sys.stderr)
            return 2
        root = find_root(a.root)
        if not os.path.isdir(root):
            raise OSError("project root %r does not exist" % root)
        cwd = data.get("cwd") if isinstance(data.get("cwd"), str) and os.path.isdir(data.get("cwd")) else root
        caller = caller_of(data)
        notes = []
        st = stop_check(root, caller, cmd=cmd)
        if st and st[0] == "block":
            print(st[1], file=sys.stderr)
            return 2
        if st:
            notes.append(st[1])
        for rel in shell_write_targets(root, cwd, cmd):
            res = evaluate(root, rel, caller, mode)
            if res is None:
                continue
            if res[0] == "block":
                print(res[1] + " (blocked shell write: %s)" % one_line_cmd(cmd), file=sys.stderr)
                return 2
            notes.append(res[1])
        if notes:
            emit_context(" | ".join(notes[:3]))
        return 0
    except Exception as e:  # noqa: BLE001 - fail-closed: an unchecked shell write must not slip through
        return fail_closed("guard-bash", e)


def one_line_cmd(cmd, n=120):
    s = " ".join(cmd.split())
    return s if len(s) <= n else s[:n - 3] + "..."


def cmd_protected(a):
    root = find_root(a.root)
    if a.path:
        rel = norm_rel(root, a.path)
        hit = is_protected(root, rel)
        print("%s %s" % ("PROTECTED" if hit else "not protected", rel))
        return 1 if hit else 0
    pats, safe = load_protected(root)
    print("Protected paths (edits blocked unless the caller holds an explicit lock; project file: %s):" % PROTECTED_FILE)
    for p in pats:
        print("  " + p)
    print("Never protected by these defaults: " + ", ".join(safe))
    print("Also protected: lock records (production/locks/*.lock) owned by another agent.")
    return 0


def emit_context(text):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": text}}))


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):  # Polish characters must not crash a cp1250/cp852 console
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="locks.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="project root (default: auto-detect)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("acquire"); s.add_argument("paths", nargs="+"); s.add_argument("--owner"); s.add_argument("--task")
    s.add_argument("--ttl", type=int, default=DEFAULT_TTL_MIN, help="minutes (default 120, max 1440)"); s.add_argument("--purpose")
    s.set_defaults(fn=cmd_acquire)
    s = sub.add_parser("release"); s.add_argument("paths", nargs="*"); s.add_argument("--owner"); s.add_argument("--all", action="store_true"); s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_release)
    s = sub.add_parser("status"); s.add_argument("path", nargs="?"); s.add_argument("--owner"); s.set_defaults(fn=cmd_status)
    s = sub.add_parser("list"); s.add_argument("--all", action="store_true"); s.add_argument("--json", action="store_true"); s.set_defaults(fn=cmd_list)
    s = sub.add_parser("gc"); s.add_argument("--dry-run", action="store_true"); s.add_argument("--quiet", action="store_true"); s.set_defaults(fn=cmd_gc)
    s = sub.add_parser("guard"); s.set_defaults(fn=cmd_guard)
    s = sub.add_parser("guard-bash"); s.set_defaults(fn=cmd_guard_bash)
    s = sub.add_parser("protected"); s.add_argument("path", nargs="?"); s.set_defaults(fn=cmd_protected)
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
