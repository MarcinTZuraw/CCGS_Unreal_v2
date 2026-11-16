---
name: team-status
description: "Team dashboard — journal activity, locks, handoffs, reviews, gaps, unread inboxes and silent agents across the whole hierarchy."
owners: [producer]
argument-hint: "[department:<lead>]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(python tools/team.py *), Bash(python tools/locks.py *), Bash(python3 tools/team.py *), Bash(python3 tools/locks.py *), Bash(py tools/team.py *), Bash(py tools/locks.py *), Bash(python tools/toolchain.py *), Bash(python3 tools/toolchain.py *), Bash(py tools/toolchain.py *)
model: haiku
---

# Team Status

Requirement fulfilled: **5 (oversight at every level)**. Read-only.

## Steps
1. `python tools/team.py status`, `python tools/locks.py list`, `python tools/toolchain.py report` (missing program hook-ups; read-only) and `python tools/team.py boundary impacts`.
2. Read `production/journal/<today>.md` and `production/memory/previous-day.md` (say NOT READ if absent).
3. With `department:<lead>`, restrict to that lead and its direct reports (`production/team/hierarchy.json`).
4. Report in under 30 lines: agents active / silent today; live and expired locks; open handoffs older than 2 days; pending reviews older than 1 day; open gaps by level;
   unread inbox counts; boundary events (`forbid`, or an agreement still `requested`); the single most urgent thing a lead should do. Suggest `/day-start`, `/gap-fill`, `/peer-review` where they apply.
   The technical director is the reader of the boundary board. A refused write is not done work.

## Result
`COMPLETE` when the report is produced, `NOT ASSESSED` for parts that could not be read.

## Rules
Read-only: this skill never edits files or locks (it only runs the listed `python tools/...` commands).

## Next step
Recommended next: `/day-start` (or `/handoff` for stuck work).
