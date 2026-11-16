---
name: day-end
description: "End of the working day — write the journal, release or hand over all locks, route open items, and refresh the previous-day digest and the three-level briefing."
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
