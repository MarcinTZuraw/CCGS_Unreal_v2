---
name: day-end
description: "End of the working day — write the journal, release or hand over all locks, route open items, and refresh the previous-day digest and the three-level briefing. MUST use when an agent finishes its working day."
owners: [producer]
argument-hint: "[as:<agent-name>] [--all-agents]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(python tools/team.py *), Bash(python tools/locks.py *), Bash(python3 tools/team.py *), Bash(python3 tools/locks.py *), Bash(py tools/team.py *), Bash(py tools/locks.py *)
model: sonnet
---

# Day End

Requirement fulfilled: **2 (memory for the next day)**, 4 (nothing is lost between owners), 5 (journal is the audit trail).

Identity as in `/day-start` (`ME`). With `--all-agents` (producer/lead only) repeat steps 1-4 for every agent that held a lock or has an open item.

## Steps

1. **Journal.** For ME append, one call per item, using `python tools/team.py journal ME "<text>" --kind <kind>`:
   - `done` — what finished (repo paths, task/story id, evidence)
   - `decision` — decisions taken and why
   - `blocker` — what blocks and who can unblock
   - `next` — exactly where the next session must start (this feeds tomorrow's memory)
   Derive entries from facts (git diff, files you edited, handoffs you created) — never from memory alone.
2. **Locks.** `python tools/locks.py list`; for each lock owned by ME: work finished → `release <path> --owner ME`;
   work unfinished → `/handoff` it (receiver acquires) or renew with a short TTL and write a `next` entry naming the file. Never leave a lock without a journal line.
3. **Open items.** Unanswered inbox messages: reply or journal why not. Unfilled gaps you found: `/gap-fill`. Review you started: set its status.
4. **Memory.** Run `python tools/team.py memory --date <tomorrow YYYY-MM-DD>` so `production/memory/previous-day.md` is for tomorrow
   (the SessionStart hook also regenerates it if it is stale). Then `python tools/team.py briefing ME` so the three-level report includes today's journal. Run `python tools/team.py index`.
   A mistake, a decision or a piece of experience that is not already a journal line: `python tools/team.py note personal --agent ME --kind mistake|decision|experience --text "..."`. Do not copy every journal line into a note; the briefing reads the journal itself.
5. **Report** (max 15 lines): journal entries written, locks released/handed over/kept (with reason), open items carried, memory file path.

## Rules
- Do not commit; do not write outside `production/` in this skill.
- If a lock belongs to another agent, do not release it — message the owner; a lead may `release --force` only after the TTL is clearly dead and says so in the journal.

## Result
`COMPLETE` once journal, locks and memory are done, `BLOCKED` if a lock cannot be released.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/day-start` in the next session.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an agent finishes its working day.

### 2. Mandatory steps (in order)

1. Read the inputs this skill names (project files, GDDs, sprint or team files) from disk; anything missing is logged with `python tools/ask.py` or `/gap-fill`, never guessed.
2. Journal. For ME append, one call per item, using `python tools/team.py journal ME "<text>" --kind <kind>`:
3. Locks. `python tools/locks.py list`; for each lock owned by ME: work finished → `release <path> --owner ME`;
4. Open items. Unanswered inbox messages: reply or journal why not. Unfilled gaps you found: `/gap-fill`. Review you started: set its status.
5. Memory. Run `python tools/team.py memory --date <tomorrow YYYY-MM-DD>` so `production/memory/previous-day.md` is for tomorrow
6. Report (max 15 lines): journal entries written, locks released/handed over/kept (with reason), open items carried, memory file path.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER leave a lock held without handing it over or releasing it.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the journal entry, released or handed-over locks (`python tools/locks.py` output) and the refreshed previous-day digest.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every open item is routed to an owner with a task card
- [ ] No locks remain held by the agent unless handed over with a note
- [ ] The journal lists evidence paths for work done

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
- Repository: `tools/team.py`
<!-- skill-contract:end -->
