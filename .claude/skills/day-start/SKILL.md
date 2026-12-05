---
name: day-start
description: "Start of the working day for an agent — read the three-level briefing (personal, team, project), inbox, live locks and open gaps/handoffs/reviews, then write today's plan into the journal. MUST use when an agent begins its working day."
owners: [producer]
argument-hint: "[as:<agent-name>] (default: the agent you are, else producer)"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(python tools/team.py *), Bash(python tools/locks.py *), Bash(python3 tools/team.py *), Bash(python3 tools/locks.py *), Bash(py tools/team.py *), Bash(py tools/locks.py *), Bash(python tools/toolchain.py *), Bash(python3 tools/toolchain.py *), Bash(py tools/toolchain.py *)
model: sonnet
---

# Day Start

Requirement fulfilled: **2 (previous-day memory)**, 3 (inbox exchange), 7 (gaps). Read-mostly; the only
writes are today's journal entries and message archiving, which need no approval (team-protocol rule).

Identity: `as:<agent>` argument, else your own agent name, else `producer`. Call it `ME` below.

## Steps

0. **Launch gate.** Run `python tools/td_launch.py allow-start`. Then `python tools/ccgs_load.py check --agent ME` (exit 3 = wait; do not stack another agent on Unreal). Non-zero td-launch: if ME is not
   `technical-director`, STOP and say studio START waits for that post's web research
   and update. If ME is `technical-director`, WebSearch then `td_launch.py research` and
   `update` before the rest of this skill.
1. **Refresh state.** Run `python tools/locks.py gc` (drops expired locks; it does not hand a lock to whoever was waiting), `python tools/team.py memory`
   (rebuilds `production/memory/previous-day.md` from the latest journal before today) and `python tools/team.py briefing ME`
   (writes `production/memory/briefing/ME.md`: personal memory, team memory, project memory).
2. **Read, in this order** (stop reading a file that does not exist; say so in the report):
   - `PROJECT_TRUTH.md` — the approved project state. Run `python tools/team.py truth check`. A failed check means the file is not current. A missing file is NOT READ.
   - `production/memory/briefing/ME.md` — the three levels. An empty line means nothing was recorded, not a fact about the project. Verify every path it names. The briefing points at `PROJECT_TRUTH.md` when that file exists.
   - `production/memory/previous-day.md` — the English team digest of the previous journal day
   - `production/team/ME/README.md` and `notes.md` — your role, authority, reports-to, owned paths
   - `python tools/team.py inbox ME` — unread messages (add `--mark-read` once handled)
   - `python tools/locks.py list` — live locks; note any held by ME (resume or release) and any blocking your files
   - `python tools/team.py gap list --status open`, `handoff list --status open`, `review list --status pending` — filter to items owned by or addressed to ME
   - `production/session-state/active.md` if present (ephemeral checkpoint)
   - `python tools/toolchain.py report` — missing program hook-ups for asset creation (unassigned categories, logins not confirmed, agents that cannot work); show them in the report and, for the producer, suggest `/toolchain-setup`
   - If ME is `technical-director`: `python tools/team.py boundary impacts` — project-wide effects of C++ attempts on story docs and of NPC attempts on audio, including attempts that were refused. A row is not permission to edit.
3. **Triage.** Order work: (a) handoffs addressed to ME, (b) reviews ME owes, (c) carry-over [next] items, (d) gaps owned by ME, (e) new sprint work (`production/sprints/`, `/sprint-status`).
4. **Write the plan.** Show the plan to the user, then record it:
   `python tools/team.py journal ME "Plan: <1-3 lines>" --kind next` and one `--kind blocker` entry per blocker.
5. **Escalate.** A blocker owned by another agent: `python tools/team.py msg --from ME --to <owner> --subject "<short>" --body "<what you need, by when>"`.
   Unresolvable by the owner: message ME's reports-to (see README) — never skip a tier.
6. **Report** (max 25 lines): previous-day highlights, unread count handled, locks (mine/foreign/expired removed), open gaps/handoffs/reviews for ME, today's plan, anything that could not be read (NOT READ — file missing).

## Rules
- Never treat yesterday's memory as current truth: verify any file, path or state it names before acting.
- If `previous-day.md` says source_journal: none, say "no previous day on record" — do not invent one.

## Result
`COMPLETE` once the plan is journaled, `BLOCKED` if the team state cannot be read.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/handoff` (hand over unfinished work) or start on the plan, then `/day-end`.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an agent begins its working day.

### 2. Mandatory steps (in order)

1. Read the inputs this skill names (project files, GDDs, sprint or team files) from disk; anything missing is logged with `python tools/ask.py` or `/gap-fill`, never guessed.
2. Refresh state. Run `python tools/locks.py gc` (drops expired locks; it does not hand a lock to whoever was waiting), `python tools/team.py memory`
3. Read, in this order (stop reading a file that does not exist; say so in the report):
4. Triage. Order work: (a) handoffs addressed to ME, (b) reviews ME owes, (c) carry-over [next] items, (d) gaps owned by ME, (e) new sprint work ...
5. Write the plan. Show the plan to the user, then record it:
6. Escalate. A blocker owned by another agent: `python tools/team.py msg --from ME --to <owner> --subject "<short>" --body "<what you need, by when>"`.
7. Report (max 25 lines): previous-day highlights, unread count handled, locks (mine/foreign/expired removed), open gaps/handoffs/reviews for ME, ...
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER start work before reading the briefing, inbox and locks.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the briefing read-back (personal, team, project), inbox items, live locks and open gaps listed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] The agent confirms its tasks against the sprint board
- [ ] Conflicting locks are noticed before editing
- [ ] Unanswered questions are raised through tools/ask.py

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
