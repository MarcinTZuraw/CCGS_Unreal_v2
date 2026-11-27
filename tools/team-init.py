#!/usr/bin/env python3
"""team-init.py - add the team system (docs/TEAM-SYSTEM-SPEC.md) to ANY project. Idempotent, stdlib only.

  python tools/team-init.py [--target DIR] [--patch-agents] [--no-hooks] [--no-settings] [--no-deny] [--force] [--dry-run]

Copies the kit from the repo this script lives in into --target (default: current directory), creates the
production/ tree, per-agent workspaces, merges hooks into .claude/settings.json, appends .gitignore lines and
a CLAUDE.md block. Existing files are never overwritten (--force overwrites kit files except hierarchy.json).
Run it again any time: everything already present is reported as unchanged. New agents get workspaces on re-run.

.claude/settings.json: besides the hooks it merges a SAFE permissions.deny list (rm -rf, git push --force, git reset --hard,
git clean -f ...; Bash and PowerShell). Idempotent; adds only missing entries; never removes or reorders yours; skips an entry you
explicitly put in allow/ask; first change makes settings.json.bak-team-init. --no-deny opts out. Note: validate-push.sh only WARNS
on pushes - blocking a force push is the job of this deny list.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

SUBPROCESS_TIMEOUT = int(os.environ.get("CCGS_INIT_TIMEOUT") or 120)  # seconds per team.py call

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT_FILES = [
    "tools/locks.py", "tools/team.py", "tools/team-init.py", "tools/test_locks.py", "tools/toolchain.py", "tools/test_toolchain.py",
    "tools/step.py", "tools/gate_precheck.py", "tools/test_step.py", "tools/test_gate_precheck.py", "tools/test_concurrency.py", "tools/ask.py", "tools/test_ask.py",
    "tools/agent_mech.py", "tools/wgl.py",
    "tools/boundaries.py", "tools/memory_levels.py", "tools/governance.py", "tools/data_order.py",
    "tools/test_boundaries.py", "tools/test_memory_levels.py", "tools/test_governance.py",
    ".claude/rules/responsibility-boundaries.md",
    "production/team/boundaries.json", "production/team/departments.json",
    "production/impacts/README.md", "production/agreements/README.md", "production/memory/README.md",
    "production/truth/README.md", "production/truth/approval.json", "production/tasks/README.md", "production/wugiel/README.md",
    "PROJECT_TRUTH.md",
    ".claude/hooks/lock-guard.sh", ".claude/hooks/team-start.sh", ".claude/rules/team-protocol.md", ".claude/rules/toolchain-protocol.md", "production/toolchain.json",
    "docs/TEAM-SYSTEM.md", "docs/TEAM-SYSTEM-SPEC.md", "docs/TASK-CARD.md",
    "production/team/hierarchy.json", "production/team/protected-paths.txt",
    "production/handoffs/_TEMPLATE.md", "production/reviews/_TEMPLATE.md",
    "production/gaps/_TEMPLATE.md", "production/journal/_TEMPLATE.md",
    ".claude/docs/templates/world-location-sheet.md", ".claude/docs/templates/narrative-character-sheet.md",
]
KIT_SKILLS = ["day-start", "day-end", "handoff", "peer-review", "gap-fill", "lock-status", "team-status", "toolchain-setup", "toolchain-check"]
KEEP_DIRS = ["production/team", "production/journal", "production/locks", "production/handoffs",
             "production/reviews", "production/gaps", "production/questions", "production/memory"]
GITIGNORE = ["# team system runtime state", "production/locks/*.lock", "production/locks/*.tmp", "production/locks/*.dead-*", "production/locks/*.takeover", "production/locks/*.lck", "production/locks/.guard-heartbeat",
             "production/memory/previous-day.md", "production/*.tmp", "production/*.lck",
             "production/checkpoints/*.tmp", "production/checkpoints/*.lck", "production/STOP", "*.bak-team-init",
             "production/memory/briefing/", "production/locks/changes/",
             "production/impacts/IM-*.json", "production/impacts/_BOARD.md", "production/impacts/.write.lck", "production/impacts/*.tmp",
             "production/agreements/AG-*.json", "production/agreements/*.tmp"]
HOOK_START = 'bash "${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/team-start.sh"'
HOOK_BASH = 'bash "${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/lock-guard.sh" guard-bash'
HOOK_GUARD = 'bash "${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/lock-guard.sh"'
HOOK_MCP_MATCHER = "mcp__.*__(write|edit|create|move|delete|remove|rename).*"  # JS regex (Claude Code hooks docs, "Match MCP tools")
FAIL_CLOSED = {"onFailure": "block"}  # Claude Code v2.1.295+: a guard that cannot start / times out blocks the call (hooks docs)
ALLOW = ["Bash(python tools/team.py *)", "Bash(python tools/locks.py *)", "Bash(py tools/team.py *)", "Bash(py tools/locks.py *)", "Bash(python tools/toolchain.py *)", "Bash(py tools/toolchain.py *)",
         "Bash(python tools/step.py *)", "Bash(py tools/step.py *)", "Bash(python tools/gate_precheck.py *)", "Bash(py tools/gate_precheck.py *)",
         # Windows PowerShell tool (no Git Bash): same commands, same word-boundary form (Claude Code permissions docs, "PowerShell")
         "PowerShell(python tools/team.py *)", "PowerShell(python tools/locks.py *)", "PowerShell(py tools/team.py *)", "PowerShell(py tools/locks.py *)",
         "PowerShell(python tools/toolchain.py *)", "PowerShell(py tools/toolchain.py *)", "PowerShell(python tools/step.py *)", "PowerShell(py tools/step.py *)",
         "PowerShell(python tools/gate_precheck.py *)", "PowerShell(py tools/gate_precheck.py *)",
         # v1.3.0 draft: the question register is called before every question to the producer (no prompt for it)
         "Bash(python tools/ask.py *)", "Bash(py tools/ask.py *)", "PowerShell(python tools/ask.py *)", "PowerShell(py tools/ask.py *)",
         # mechanical agent duties (spec 23): read-only, run before the LLM step
         "Bash(python tools/agent_mech.py *)", "Bash(py tools/agent_mech.py *)", "PowerShell(python tools/agent_mech.py *)", "PowerShell(py tools/agent_mech.py *)",
         # local bridge bridge (spec 24): never starts the game
         "Bash(python tools/wgl.py *)", "Bash(py tools/wgl.py *)", "PowerShell(python tools/wgl.py *)", "PowerShell(py tools/wgl.py *)"]


def build_deny():
    """Project-neutral safe deny list (Claude Code permission patterns; deny always wins over allow)."""
    rm = ["rm -rf *", "rm -fr *", "rm -r -f *", "rm -f -r *", "rm -Rf *", "rm -fR *", "rm -R -f *", "rm -f -R *",
          "rm --recursive --force*", "rm --force --recursive*", "rm -r --force*", "rm -R --force*", "rm --force -r*", "rm --force -R*",
          "rm --recursive -f*", "rm -f --recursive*"]
    git = ["git push --force*", "git push -f *", "git push *--force*", "git push * -f*", "git push * +*", "git * push *--force*",
           "git *push* -f*", "git *push* -uf*", "git *push* +*", "git reset --hard*", "git *reset *--hard*",
           "git clean* --force*", "git *clean* --force*", "git clean* -f*", "git *clean* -f*"]
    letters = ["d", "x", "X", "q"]
    clusters = set()  # flag clusters with 'f' NOT first; '-f*' itself covers every cluster that starts with f

    def grow(prefix, used):
        for ch in letters:
            if ch in used or (ch in "xX" and (set("xX") & used)):
                continue
            seq = prefix + [ch]
            for pos in range(1, len(seq) + 1):
                clusters.add("".join(seq[:pos] + ["f"] + seq[pos:]))
            if len(seq) < 2:
                grow(seq, used | {ch})
    grow([], set())
    git += ["git clean* -%s*" % c for c in sorted(clusters)] + ["git *clean* -%s*" % c for c in sorted(clusters)]
    out = ["Bash(%s)" % x for x in rm + git]
    out += ["PowerShell(Remove-Item *-Recurse*)", "PowerShell(Remove-Item * -r*)", "PowerShell(Remove-Item -r*)"]
    out += ["PowerShell(%s)" % x for x in git]
    seen, res = set(), []
    for x in out:
        if x not in seen:
            seen.add(x)
            res.append(x)
    return res


DENY = build_deny()
CLAUDE_BLOCK = """
<!-- team-system -->
## Team System (work journal, file locks, handoffs, supervision)

Every agent has a workspace `production/team/<agent>/` (role, authority, reports-to, inbox/outbox, notes).
**Start each session with `/day-start`, end with `/day-end`.** `/day-start` reads `production/memory/briefing/<agent>.md` (personal, team, project). Lock files before editing
(`python tools/locks.py acquire <path> --owner <agent> --task <id>`), hand over with `/handoff`, get reviewed with
`/peer-review`, log missing data with `/gap-fill`, see `/team-status` and `/lock-status`.
Rules: `.claude/rules/team-protocol.md`. Spec: `docs/TEAM-SYSTEM-SPEC.md`. User doc: `docs/TEAM-SYSTEM.md`.
**Before any task:** `python tools/step.py status --strict`, `python tools/step.py validate`, `python tools/gate_precheck.py step --agent <you>`; any non-zero exit = stop, report what is missing, log a gap. `step.py ok` needs proof (`--files`, `--evidence` or `--verify "<cmd>"`). Handoffs are task cards (`docs/TASK-CARD.md`).
**Questions, not guesses / Pytania zamiast zgadywania:** missing or unclear data = one specific question to the producer via `python tools/ask.py find|ask` (register `production/questions/<section>.md`; reuse an existing answer).
**No invention / Zakaz wymyślania:** create only what the task card and existing design docs/assets define; never invent roles, mechanics, content or assets or bring them from outside the project - log a gap and escalate; refuse a card whose output is outside the project.
C++ agents do not edit `design/narrative/`. `ai-programmer` does not edit audio paths without a grant from `audio-director` (`python tools/team.py boundary`). `technical-director` reads the effect on the whole project: `python tools/team.py boundary impacts`.
Approved facts live in `PROJECT_TRUTH.md` (`python tools/team.py truth check`). WuGieL reports to the directorate, not to programmers. Fill a gap only with `--source`.
Writes under `production/{team,journal,handoffs,reviews,gaps,questions,memory,locks}/` made through these tools need no separate approval prompt.
"""
AG_START, AG_END = "<!-- team-system:start -->", "<!-- team-system:end -->"
report = []


def note(kind, path):
    report.append((kind, path))


def copy_file(rel, args, tgt):
    s, d = os.path.join(SRC, rel), os.path.join(tgt, rel)
    if not os.path.isfile(s):
        note("missing-in-kit", rel)
        return
    if os.path.exists(d):
        if args.force and os.path.basename(rel) != "hierarchy.json" and not same(s, d):
            if not args.dry_run:
                shutil.copy2(s, d)
            note("overwritten", rel)
        else:
            note("unchanged", rel)
        return
    if not args.dry_run:
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(s, d)
    note("created", rel)


def filter_hierarchy_skills(tgt, args):
    """A hierarchy.json created by this run may only list skills that exist in the project (engine skills are not part of the kit)."""
    fp = os.path.join(tgt, "production", "team", "hierarchy.json")
    if args.dry_run or not os.path.isfile(fp):
        return
    text = read(fp)
    try:
        data = json.loads(text.lstrip("\ufeff"))
    except ValueError:
        return
    sd = os.path.join(tgt, ".claude", "skills")
    removed = 0
    for v in data.get("agents", {}).values():
        if isinstance(v, dict) and isinstance(v.get("skills"), list):
            keep = [s for s in v["skills"] if os.path.isfile(os.path.join(sd, s, "SKILL.md"))]
            removed += len(v["skills"]) - len(keep)
            v["skills"] = keep
    if removed:
        eol = "\r\n" if "\r\n" in text else "\n"
        write(fp, json.dumps(data, indent=2, ensure_ascii=False).replace("\n", eol) + eol)
        note("updated", "production/team/hierarchy.json (dropped %d skill reference(s) not present in the project)" % removed)


def same(a, b):
    with open(a, "rb") as f1, open(b, "rb") as f2:
        return f1.read() == f2.read()


def read(fp):
    with open(fp, "r", encoding="utf-8", errors="surrogateescape", newline="") as f:
        return f.read()


def write(fp, text):
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w", encoding="utf-8", errors="surrogateescape", newline="") as f:
        f.write(text)


def merge_settings(tgt, args):
    fp = os.path.join(tgt, ".claude", "settings.json")
    try:
        data = json.loads(read(fp).lstrip("\ufeff")) if os.path.exists(fp) else {}
        if not isinstance(data, dict):
            raise ValueError("top level is not an object")
    except ValueError as e:
        note("SKIPPED", ".claude/settings.json is not valid JSON (%s) - wire the hooks by hand, see docs/TEAM-SYSTEM-SPEC.md section 5.4/13" % e)
        return
    before = json.dumps(data, sort_keys=True)
    skipped_deny = 0
    hooks = data.setdefault("hooks", {}) if not args.no_hooks else {}
    if not isinstance(hooks, dict) or any(not isinstance(gs, list) or any(not isinstance(g, dict) or not isinstance(g.get("hooks", []), list)
                                                                           or any(not isinstance(h, dict) for h in g.get("hooks", [])) for g in gs)
                                          for gs in hooks.values()):
        note("SKIPPED", ".claude/settings.json: hooks is not {event: [{matcher, hooks: [{...}]}]} - left as is, wire the hooks by hand (spec 5.4/13)")
        return
    for groups in hooks.values():  # upgrade v1 commands: an empty $CLAUDE_PROJECT_DIR (known Claude Code bug) must fall back to the cwd
        for g in groups:
            for h in g.get("hooks", []):
                c = h.get("command", "")
                if c.startswith('bash "$CLAUDE_PROJECT_DIR/.claude/hooks/') and ("team-start.sh" in c or "lock-guard.sh" in c):
                    h["command"] = c.replace('"$CLAUDE_PROJECT_DIR/', '"${CLAUDE_PROJECT_DIR:-.}/', 1)
    cmds = lambda ev: [h.get("command") for g in hooks.get(ev, []) for h in g.get("hooks", [])]
    if HOOK_START not in cmds("SessionStart"):
        groups = hooks.setdefault("SessionStart", [])
        entry = {"type": "command", "command": HOOK_START, "timeout": 10}
        if groups and groups[0].get("matcher", "") == "":
            groups[0].setdefault("hooks", []).append(entry)
        else:
            groups.append({"matcher": "", "hooks": [entry]})
    for g in hooks.get("PreToolUse", []):  # upgrade: the guard must also see NotebookEdit (tool_input.notebook_path)
        if g.get("matcher") == "Write|Edit|MultiEdit" and any(h.get("command") == HOOK_GUARD for h in g.get("hooks", [])):
            g["matcher"] = "Write|Edit|MultiEdit|NotebookEdit"
    if HOOK_GUARD not in cmds("PreToolUse"):
        hooks.setdefault("PreToolUse", []).append(
            {"matcher": "Write|Edit|MultiEdit|NotebookEdit", "hooks": [dict({"type": "command", "command": HOOK_GUARD, "timeout": 10}, **FAIL_CLOSED)]})
    if not any(g.get("matcher") == HOOK_MCP_MATCHER for g in hooks.get("PreToolUse", [])):
        hooks.setdefault("PreToolUse", []).append(
            {"matcher": HOOK_MCP_MATCHER, "hooks": [dict({"type": "command", "command": HOOK_GUARD, "timeout": 10}, **FAIL_CLOSED)]})
    if HOOK_BASH not in cmds("PreToolUse"):
        hooks.setdefault("PreToolUse", []).append(
            {"matcher": "Bash|PowerShell", "hooks": [dict({"type": "command", "command": HOOK_BASH, "timeout": 10}, **FAIL_CLOSED)]})
    for g in hooks.get("PreToolUse", []):  # upgrade: the lock guards are fail-closed (an explicit user "onFailure" is kept)
        for h in g.get("hooks", []):
            if h.get("command") in (HOOK_GUARD, HOOK_BASH) and "onFailure" not in h:
                h["onFailure"] = "block"
    perms = data.setdefault("permissions", {})
    perms_ok = isinstance(perms, dict) and isinstance(perms.setdefault("allow", []), list)
    if not perms_ok:  # the hooks merged above are still written (before, they were silently dropped here)
        note("SKIPPED", ".claude/settings.json: permissions is not an object with an allow list - left as is, add the allow/deny rules by hand")
        perms = {"allow": []}
    allow = perms["allow"]
    if perms_ok and not args.no_hooks:
        for a in ALLOW:
            if a not in allow:
                allow.append(a)
    if perms_ok and not args.no_deny:
        deny = perms.setdefault("deny", [])
        if not isinstance(deny, list):
            note("SKIPPED", ".claude/settings.json: permissions.deny is not a list - deny rules not merged")
        else:
            user_said_yes = set(x for x in allow + (perms.get("ask") if isinstance(perms.get("ask"), list) else []) if isinstance(x, str))
            for d in DENY:
                if d in deny:
                    continue
                if d in user_said_yes:
                    skipped_deny += 1  # the user explicitly allowed/asks for exactly this: respect it
                    continue
                deny.append(d)
    if json.dumps(data, sort_keys=True) == before:
        note("unchanged", ".claude/settings.json (hooks, allow, deny)")
        return
    if not args.dry_run:
        if os.path.exists(fp) and not os.path.exists(fp + ".bak-team-init"):
            shutil.copy2(fp, fp + ".bak-team-init")
        write(fp, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    def n_deny(d):
        p = d.get("permissions") if isinstance(d, dict) else None
        x = p.get("deny") if isinstance(p, dict) else None
        return len(x) if isinstance(x, list) else 0
    added = n_deny(data) - n_deny(json.loads(before))
    note("updated", ".claude/settings.json (hooks + allow + %d deny rule(s)%s; backup .bak-team-init)" % (
        max(added, 0), ", %d skipped because you allow/ask them explicitly" % skipped_deny if skipped_deny else ""))


def nl(text, block):
    return block.replace("\n", "\r\n") if "\r\n" in text else block


def append_once(fp, marker, block, args, label):
    text = read(fp) if os.path.exists(fp) else ""
    if marker in text:
        note("unchanged", label)
        return
    if not args.dry_run:
        write(fp, text.rstrip("\r\n") + nl(text, "\n" + block) if text else block.lstrip("\n"))
    note("updated" if text else "created", label)


def gitignore_sync(fp, marker, lines, args, label):
    """Idempotent: add every missing line separately, under the marker (appends the whole block if no marker)."""
    text = read(fp) if os.path.exists(fp) else ""
    eol = "\r\n" if "\r\n" in text else "\n"
    parts = text.splitlines(keepends=True)
    present = set(p.strip() for p in parts)
    idx = next((i for i, p in enumerate(parts) if p.strip() == marker), None)
    if idx is None:
        block = [marker] + [l for l in lines if l != marker and l not in present]
        if not args.dry_run:
            write(fp, text.rstrip("\r\n") + eol + eol + eol.join(block) + eol if text else eol.join(block) + eol)
        note("updated" if text else "created", label)
        return
    add = [l for l in lines if l != marker and l not in present]
    if not add:
        note("unchanged", label)
        return
    j = idx + 1
    while j < len(parts) and parts[j].strip() and not parts[j].lstrip().startswith("#"):
        j += 1
    if j > 0 and not parts[j - 1].endswith(("\n", "\r")):
        parts[j - 1] += eol
    parts[j:j] = [l + eol for l in add]
    if not args.dry_run:
        write(fp, "".join(parts))
    note("updated", label + " (+%d line(s))" % len(add))


def patch_agents(tgt, args):
    h = {}
    hp = os.path.join(tgt, "production", "team", "hierarchy.json")
    if os.path.exists(hp):
        try:  # BOM-tolerant and no traceback on a damaged hierarchy (the other readers already were)
            h = json.loads(read(hp).lstrip("\ufeff")).get("agents", {})
        except (ValueError, AttributeError) as e:
            note("SKIPPED", "production/team/hierarchy.json is not valid JSON (%s) - agents patched with the default skills" % e)
            h = {}
        if not isinstance(h, dict):
            h = {}
    ad = os.path.join(tgt, ".claude", "agents")
    if not os.path.isdir(ad):
        return
    for f in sorted(os.listdir(ad)):
        if not f.endswith(".md"):
            continue
        name, fp = f[:-3], os.path.join(ad, f)
        text = read(fp)
        if AG_START in text:
            note("unchanged", ".claude/agents/" + f)
            continue
        ent = h.get(name) if isinstance(h.get(name), dict) else {}
        skills = [s for s in (ent.get("skills") if isinstance(ent.get("skills"), list) else ["day-start", "day-end", "handoff", "lock-status"])
                  if os.path.isdir(os.path.join(tgt, ".claude", "skills", s))]
        block = ("\n%s\n## Team workspace and skills\n"
                 "Your workspace: `production/team/%s/` (role, authority, reports-to, escalation, inbox/outbox). "
                 "Start with `/day-start`, end with `/day-end`. Lock files before editing (`python tools/locks.py acquire <path> --owner %s --task <id>`), "
                 "hand work over with `/handoff`, ask for supervision with `/peer-review`, log missing data with `/gap-fill`. Rules: `.claude/rules/team-protocol.md`.\n"
                 "Assigned skills: %s\n%s\n") % (AG_START, name, name, ", ".join("`/%s`" % s for s in skills), AG_END)
        if not args.dry_run:
            write(fp, text.rstrip("\r\n") + nl(text, "\n" + block))
        note("updated", ".claude/agents/" + f)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", default=os.getcwd())
    ap.add_argument("--patch-agents", action="store_true", help="append a marker-delimited team block to every agent file")
    ap.add_argument("--no-hooks", action="store_true")
    ap.add_argument("--no-settings", action="store_true", help="do not touch .claude/settings.json at all")
    ap.add_argument("--no-deny", action="store_true", help="do not merge the safe permissions.deny list (rm -rf, git push --force, reset --hard, clean -f)")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError, ValueError):
            pass
    tgt = os.path.abspath(a.target)
    if not os.path.isdir(tgt):
        print("target does not exist: " + tgt, file=sys.stderr)
        return 2
    files = list(KIT_FILES) + [".claude/skills/%s/SKILL.md" % s for s in KIT_SKILLS]
    if a.no_hooks:
        files = [f for f in files if "/hooks/" not in f]
    hier_new = not os.path.exists(os.path.join(tgt, "production", "team", "hierarchy.json"))
    for rel in files:
        copy_file(rel, a, tgt)
    if hier_new:  # only a file we just created; an existing user hierarchy is never rewritten
        filter_hierarchy_skills(tgt, a)
    for d in KEEP_DIRS:
        gk = os.path.join(tgt, d, ".gitkeep")
        if not os.path.exists(gk) and not os.path.exists(os.path.join(tgt, d, "_TEMPLATE.md")):
            if not a.dry_run:
                write(gk, "")
            note("created", d + "/.gitkeep")
    if not a.no_settings and not (a.no_hooks and a.no_deny):
        merge_settings(tgt, a)
    gitignore_sync(os.path.join(tgt, ".gitignore"), GITIGNORE[0], GITIGNORE, a, ".gitignore")
    append_once(os.path.join(tgt, "CLAUDE.md"), "<!-- team-system -->", CLAUDE_BLOCK, a, "CLAUDE.md (Team System block)")
    if a.patch_agents:
        patch_agents(tgt, a)
    if not a.dry_run:
        py = sys.executable or "python"
        for sub_cmd in ("workspaces", "index"):
            try:
                r = subprocess.run([py, os.path.join(tgt, "tools", "team.py"), "--root", tgt, sub_cmd],
                                   capture_output=True, text=True, timeout=SUBPROCESS_TIMEOUT)
            except subprocess.TimeoutExpired:
                note("FAILED", "team.py %s timed out after %d s - run it by hand: python tools/team.py %s" % (sub_cmd, SUBPROCESS_TIMEOUT, sub_cmd))
                continue
            except OSError as e:
                note("FAILED", "team.py %s could not start: %s" % (sub_cmd, e))
                continue
            if sub_cmd == "workspaces" or r.returncode != 0:
                note("ok" if r.returncode == 0 else "FAILED", (r.stdout.strip() or r.stderr.strip() or "team.py " + sub_cmd))
    counts = {}
    for k, _ in report:
        counts[k] = counts.get(k, 0) + 1
    for k, p in report:
        if k != "unchanged":
            print("%-14s %s" % (k, p))
    print("team-init%s: %s" % (" (dry run)" if a.dry_run else "", ", ".join("%d %s" % (v, k) for k, v in sorted(counts.items()))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
