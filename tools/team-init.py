#!/usr/bin/env python3
"""team-init.py - add the team system (docs/TEAM-SYSTEM-SPEC.md) to ANY project. Idempotent, stdlib only.

  python tools/team-init.py [--target DIR] [--patch-agents] [--no-hooks] [--no-settings] [--force] [--dry-run]

Copies the kit from the repo this script lives in into --target (default: current directory), creates the
production/ tree, per-agent workspaces, merges hooks into .claude/settings.json, appends .gitignore lines and
a CLAUDE.md block. Existing files are never overwritten (--force overwrites kit files except hierarchy.json).
Run it again any time: everything already present is reported as unchanged. New agents get workspaces on re-run.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT_FILES = [
    "tools/locks.py", "tools/team.py", "tools/boundaries.py", "tools/memory_levels.py", "tools/governance.py", "tools/team-init.py",
    "tools/test_locks.py", "tools/test_boundaries.py", "tools/test_memory_levels.py", "tools/test_governance.py",
    "tools/toolchain.py", "tools/test_toolchain.py",
    ".claude/hooks/lock-guard.sh", ".claude/hooks/team-start.sh", ".claude/rules/team-protocol.md",
    ".claude/rules/toolchain-protocol.md", ".claude/rules/responsibility-boundaries.md",
    "production/toolchain.json", "production/team/boundaries.json", "production/team/departments.json",
    "production/impacts/README.md", "production/agreements/README.md", "production/memory/README.md",
    "production/truth/README.md", "production/truth/approval.json", "production/tasks/README.md", "production/wugiel/README.md",
    "PROJECT_TRUTH.md", "production/gaps/GAP-001-pin-silnika.md",
    "docs/TEAM-SYSTEM.md", "docs/TEAM-SYSTEM-SPEC.md",
    "production/team/hierarchy.json",
    "production/handoffs/_TEMPLATE.md", "production/reviews/_TEMPLATE.md",
    "production/gaps/_TEMPLATE.md", "production/journal/_TEMPLATE.md",
]
KIT_SKILLS = ["day-start", "day-end", "handoff", "peer-review", "gap-fill", "lock-status", "team-status", "toolchain-setup", "toolchain-check"]
KEEP_DIRS = ["production/team", "production/journal", "production/locks", "production/handoffs",
             "production/reviews", "production/gaps", "production/memory"]
GITIGNORE = ["# team system runtime state", "production/locks/*.lock", "production/locks/*.tmp", "production/locks/*.dead-*", "production/locks/*.takeover", "production/locks/*.lck", "production/locks/.guard-heartbeat",
             "production/memory/previous-day.md", "production/memory/briefing/",
             "production/locks/changes/",
             "production/impacts/IM-*.json", "production/impacts/_BOARD.md", "production/impacts/.write.lck", "production/impacts/*.tmp",
             "production/agreements/AG-*.json", "production/agreements/*.tmp"]
HOOK_START = 'bash "${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/team-start.sh"'
HOOK_BASH = 'bash "${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/lock-guard.sh" guard-bash'
HOOK_GUARD = 'bash "${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/lock-guard.sh"'
ALLOW = ["Bash(python tools/team.py *)", "Bash(python tools/locks.py *)", "Bash(py tools/team.py *)", "Bash(py tools/locks.py *)", "Bash(python tools/toolchain.py *)", "Bash(py tools/toolchain.py *)"]
CLAUDE_BLOCK = """
<!-- team-system -->
## Team System (work journal, file locks, handoffs, supervision)

Every agent has a workspace `production/team/<agent>/` (role, authority, reports-to, inbox/outbox, notes).
**Start each session with `/day-start`, end with `/day-end`.** `/day-start` reads `production/memory/briefing/<agent>.md` (personal, team, project). Lock files before editing
(`python tools/locks.py acquire <path> --owner <agent> --task <id>`), hand over with `/handoff`, get reviewed with
`/peer-review`, log missing data with `/gap-fill`, see `/team-status` and `/lock-status`.
Rules: `.claude/rules/team-protocol.md`. Spec: `docs/TEAM-SYSTEM-SPEC.md`. User doc: `docs/TEAM-SYSTEM.md`.
C++ agents do not edit `design/narrative/`. `ai-programmer` does not edit audio paths without a grant from `audio-director` (`python tools/team.py boundary`). `technical-director` reads the effect on the whole project: `python tools/team.py boundary impacts`.
Approved facts live in `PROJECT_TRUTH.md` (`python tools/team.py truth check`). WuGieL reports to the directorate, not to programmers. Fill a gap only with `--source`.
Writes under `production/{team,journal,handoffs,reviews,gaps,memory,locks}/` made through these tools need no separate approval prompt.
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
    hooks = data.setdefault("hooks", {})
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
    if HOOK_GUARD not in cmds("PreToolUse"):
        hooks.setdefault("PreToolUse", []).append(
            {"matcher": "Write|Edit|MultiEdit", "hooks": [{"type": "command", "command": HOOK_GUARD, "timeout": 10}]})
    if HOOK_BASH not in cmds("PreToolUse"):
        hooks.setdefault("PreToolUse", []).append(
            {"matcher": "Bash|PowerShell", "hooks": [{"type": "command", "command": HOOK_BASH, "timeout": 10}]})
    allow = data.setdefault("permissions", {}).setdefault("allow", [])
    for a in ALLOW:
        if a not in allow:
            allow.append(a)
    if json.dumps(data, sort_keys=True) == before:
        note("unchanged", ".claude/settings.json (hooks)")
        return
    if not args.dry_run:
        if os.path.exists(fp) and not os.path.exists(fp + ".bak-team-init"):
            shutil.copy2(fp, fp + ".bak-team-init")
        write(fp, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    note("updated", ".claude/settings.json (hooks + allow; backup .bak-team-init)")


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
        h = json.loads(read(hp)).get("agents", {})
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
        skills = [s for s in h.get(name, {}).get("skills", ["day-start", "day-end", "handoff", "lock-status"])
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
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    tgt = os.path.abspath(a.target)
    if not os.path.isdir(tgt):
        print("target does not exist: " + tgt, file=sys.stderr)
        return 2
    files = list(KIT_FILES) + [".claude/skills/%s/SKILL.md" % s for s in KIT_SKILLS]
    if a.no_hooks:
        files = [f for f in files if "/hooks/" not in f]
    for rel in files:
        copy_file(rel, a, tgt)
    for d in KEEP_DIRS:
        gk = os.path.join(tgt, d, ".gitkeep")
        if not os.path.exists(gk) and not os.path.exists(os.path.join(tgt, d, "_TEMPLATE.md")):
            if not a.dry_run:
                write(gk, "")
            note("created", d + "/.gitkeep")
    if not a.no_hooks and not a.no_settings:
        merge_settings(tgt, a)
    gitignore_sync(os.path.join(tgt, ".gitignore"), GITIGNORE[0], GITIGNORE, a, ".gitignore")
    append_once(os.path.join(tgt, "CLAUDE.md"), "<!-- team-system -->", CLAUDE_BLOCK, a, "CLAUDE.md (Team System block)")
    if a.patch_agents:
        patch_agents(tgt, a)
    if not a.dry_run:
        py = sys.executable or "python"
        r = subprocess.run([py, os.path.join(tgt, "tools", "team.py"), "--root", tgt, "workspaces"], capture_output=True, text=True)
        note("ok" if r.returncode == 0 else "FAILED", (r.stdout.strip() or r.stderr.strip()))
        subprocess.run([py, os.path.join(tgt, "tools", "team.py"), "--root", tgt, "index"], capture_output=True)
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
