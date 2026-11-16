---
name: lock-status
description: "Show the file-lock board — owner, state (Edycja / Zablokowany / Wolny), queue — and clean expired locks. Does not pass a queue on expiry."
owners: [producer, devops-engineer]
argument-hint: "[path | --all | gc]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(python tools/locks.py *), Bash(python3 tools/locks.py *), Bash(py tools/locks.py *)
model: haiku
---

# Lock Status

Requirement fulfilled: **1/3 (safe parallel work in one tree)**. Read-only except `gc`, which only deletes locks already past their expiry.

## Steps
1. No argument: `python tools/locks.py board` and `python tools/locks.py list` (live), then `python tools/locks.py list --all` (includes EXPIRED). With a path: `python tools/locks.py status <path>` and `python tools/locks.py board <path>`.
2. `gc` argument: run `python tools/locks.py gc --dry-run`, show it, then `python tools/locks.py gc`. Expiry deletes the lock. It does not hand the file to the queue; those agents acquire again.
3. Report the board columns (Plik, Właściciel, Stan, Kolejka) plus task and expiry. Flag: locks expiring in < 15 min, EXPIRED locks, a non-empty queue, locks whose owner has no journal entry today (`production/journal/<today>.md`), CORRUPT lock files.
4. Never release another agent's lock. Suggest: message the owner, `/handoff`, or (lead only, expired/dead owner) `python tools/locks.py release <path> --owner <owner> --force`.
5. Before a merge of paths someone else might hold: `python tools/locks.py pre-merge <path>... --owner ME` (read-only; exit 1 means stop). Rollback (`python tools/locks.py rollback CH-id --owner ME`) is not this skill — it rewrites a file, and only while that change is still open.

A git worktree is not this registry. The board is the registry.

Lock protocol and hook behaviour: `.claude/rules/team-protocol.md`.

## Result
`COMPLETE` when the registry was read, `BLOCKED` when it could not be read.

## Rules
Read-only: this skill never edits files or locks (it only runs the listed `python tools/...` commands).

## Next step
Recommended next: `/team-status` for the wider picture.
