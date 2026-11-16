---
name: lock-status
description: "Show file locks — who holds what, until when, which are expired or conflicting — and clean expired ones."
argument-hint: "[path | --all | gc]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(python tools/locks.py *), Bash(python3 tools/locks.py *), Bash(py tools/locks.py *)
model: haiku
---

# Lock Status

Requirement fulfilled: **1/3 (safe parallel work in one tree)**. Read-only except `gc`, which only deletes locks already past their expiry.

## Steps
1. No argument: `python tools/locks.py list` (live) and `python tools/locks.py list --all` (includes EXPIRED). With a path: `python tools/locks.py status <path>`.
2. `gc` argument: run `python tools/locks.py gc --dry-run`, show it, then `python tools/locks.py gc`.
3. Report a table: path, owner, task, expires (in minutes), purpose. Flag: locks expiring in < 15 min, EXPIRED locks, locks whose owner has no journal entry today (`production/journal/<today>.md`), CORRUPT lock files.
4. Never release another agent's lock. Suggest: message the owner, `/handoff`, or (lead only, expired/dead owner) `python tools/locks.py release <path> --owner <owner> --force`.

Lock protocol and hook behaviour: `.claude/rules/team-protocol.md`.

## Result
`COMPLETE` when the registry was read, `BLOCKED` when it could not be read.

## Rules
Read-only: this skill never edits files or locks (it only runs the listed `python tools/...` commands).

## Next step
Recommended next: `/team-status` for the wider picture.
