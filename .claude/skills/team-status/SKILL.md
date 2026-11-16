---
name: team-status
description: "Team dashboard — journal activity, locks, handoffs, reviews, gaps, unread inboxes and silent agents across the whole hierarchy. MUST use when the status of all teams must be reported."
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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the status of all teams must be reported.

### 2. Mandatory steps (in order)

1. Read the inputs this skill names (project files, GDDs, sprint or team files) from disk; anything missing is logged with `python tools/ask.py` or `/gap-fill`, never guessed.
2. `python tools/team.py status`, `python tools/locks.py list`, `python tools/toolchain.py report` (missing program hook-ups; read-only) and `python ...
3. Read `production/journal/<today>.md` and `production/memory/previous-day.md` (say NOT READ if absent).
4. With `department:<lead>`, restrict to that lead and its direct reports (`production/team/hierarchy.json`).
5. Report in under 30 lines: agents active / silent today; live and expired locks; open handoffs older than 2 days; pending reviews older than 1 day; ...
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER report status without reading each team workspace.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the status report per team with blockers.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Each team is covered
- [ ] Blockers have owners
- [ ] Cross-team dependencies are shown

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
