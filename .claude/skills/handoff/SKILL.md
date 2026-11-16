---
name: handoff
description: "Hand a complete task to another agent — goal, context, files, locks, acceptance criteria, open questions — so the receiver can continue with no questions."
argument-hint: "to:<agent> task:<id-or-title> [files:<paths>]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(python tools/team.py *), Bash(python tools/locks.py *), Bash(python3 tools/team.py *), Bash(python3 tools/locks.py *), Bash(py tools/team.py *), Bash(py tools/locks.py *)
model: sonnet
---

# Handoff

Requirement fulfilled: **4 (full task handoff)**, 3 (cross-tier data exchange), 1 (the receiver works in its own workspace).

## Steps

1. **Validate the receiver.** `python tools/team.py review who <receiver>` / `production/team/hierarchy.json`. Vertical handoffs go to a direct report
   or to the reports-to; lateral ones need a peer. Skipping a tier needs the lead's name in the handoff (coordination rule 1).
2. **Collect facts** (read, do not guess): the files you touched (`git status`/`git diff --stat`), your live locks (`python tools/locks.py list`), the story/ADR/GDD paths, last test result.
3. **Create the record:** `python tools/team.py handoff new --from ME --to RECEIVER --task <id> --slug <short> --locks "<paths>"`.
   It writes `production/handoffs/HO-*.md` from `_TEMPLATE.md` and drops a message in the receiver's inbox.
4. **Fill every section** of the file (Goal, Context, Files with per-file state, Locks held, Acceptance criteria as testable checkboxes, Open questions, Next owner).
   An empty section is a defect: write "none" and why, or log the missing data with `/gap-fill`.
5. **Transfer locks.** Release each lock as ME (`python tools/locks.py release <path> --owner ME`) only when the receiver is ready to acquire; for long edits
   keep the lock until the receiver accepts, then release immediately after `handoff set <id> accepted`.
6. **Journal:** `python tools/team.py journal ME "Handoff <id> to RECEIVER" --kind handoff`.
7. **Supervision:** request `/peer-review` if the work is not yet reviewed.
8. **Receiver side** (when invoked as the receiver): read the handoff, run `handoff set <id> accepted` or `rejected` with a reason in Open questions, acquire locks, work, then `handoff set <id> done` and notify the sender.

## Output
Handoff id and path, receiver, files and locks transferred, open questions count.

- Toolchain (v1.2): if the receiver needs an asset program (hierarchy `tools`), check `python tools/toolchain.py require --agent <receiver> --category <C>` and mention an exit 3 in the handoff Open questions.

## Result
`COMPLETE` when the record is filled and accepted, `BLOCKED` when the receiver is unknown or a section cannot be filled.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: the receiver runs `/day-start` and then `python tools/team.py handoff set <id> accepted`.
