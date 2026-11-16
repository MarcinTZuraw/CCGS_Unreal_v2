---
name: lock-status
description: "Show the file-lock board — owner, state (Edycja / Zablokowany / Wolny), queue — and clean expired locks. Does not pass a queue on expiry. MUST use when the file-lock board must be read or cleaned."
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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the file-lock board must be read or cleaned.

### 2. Mandatory steps (in order)

1. Read the inputs this skill names (project files, GDDs, sprint or team files) from disk; anything missing is logged with `python tools/ask.py` or `/gap-fill`, never guessed.
2. No argument: `python tools/locks.py board` and `python tools/locks.py list` (live), then `python tools/locks.py list --all` (includes EXPIRED). With ...
3. `gc` argument: run `python tools/locks.py gc --dry-run`, show it, then `python tools/locks.py gc`. Expiry deletes the lock. It does not hand the file ...
4. Report the board columns (Plik, Właściciel, Stan, Kolejka) plus task and expiry. Flag: locks expiring in < 15 min, EXPIRED locks, a non-empty queue, ...
5. Never release another agent's lock. Suggest: message the owner, `/handoff`, or (lead only, expired/dead owner) `python tools/locks.py release <path> ...
6. Before a merge of paths someone else might hold: `python tools/locks.py pre-merge <path>... --owner ME` (read-only; exit 1 means stop). Rollback ...
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER break another agent's live lock; only expired locks are cleaned.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the `python tools/locks.py` board output before and after cleanup.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Owner, state and queue are shown for every lock
- [ ] Expired locks are released with a log line
- [ ] Queues are not reordered

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Engine-agnostic process; applies unchanged. |
| 5.8.4 | Engine-agnostic process; applies unchanged. |

### 7. Common mistakes / API pitfalls per pin

- Both pins: this process does not call engine APIs; when its output names an Unreal feature, take its status from that feature skill's section 6, never from memory.
- Mixing evidence from a 5.7.4 build and a 5.8.4 build in one report is a mistake: record the pin on every evidence item.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- No external source: the steps above are CCGS process rules; any engine fact added later MUST cite a versioned Epic doc URL.
<!-- skill-contract:end -->
