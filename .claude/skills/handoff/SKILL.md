---
name: handoff
description: "Hand a task to another agent as a validated task card (who, supervisor, goal, input/output files, done-when, out of scope, hand-to, escalate-to, attempt budget)."
owners: [producer]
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
3. **Create the task card** (format and Polish names: `docs/TASK-CARD.md`):
   `python tools/team.py handoff new --from ME --to RECEIVER --task <id> --slug <short> --goal "<one sentence>" --inputs <existing files>
   --outputs <files> --done-when "<command in backticks | exit 0 | output path>" --out-of-scope "<what not to do>" --hand-to <agent|user>
   --budget <1|2> [--supervisor <agent>] [--escalate-to <agent|user>] [--locks "<paths>"]`. A missing or invalid field = exit 2, nothing written.
4. **No invention:** the card asks only for what the existing design docs/assets define. If an input does not exist or the output is
   outside the project's scope, do not make it up: `team.py gap add ...` and escalate (the receiver rejects such a card with a reason).
5. **Transfer locks.** Release each lock as ME (`python tools/locks.py release <path> --owner ME`) only when the receiver is ready to acquire; for long edits
   keep the lock until the receiver accepts, then release immediately after `handoff set <id> accepted`.
6. **Journal:** `python tools/team.py journal ME "Handoff <id> to RECEIVER" --kind handoff`.
7. **Supervision:** request `/peer-review` if the work is not yet reviewed.
8. **Receiver side** (when invoked as the receiver): read the handoff, run `handoff set <id> accepted --by RECEIVER` or `rejected --by RECEIVER` with a reason in Open questions, acquire locks, work, then `handoff set <id> done --by RECEIVER` and notify the sender. Accept/done fail (exit 2) while any card field is missing or invalid (`handoff check <id>` lists them) and when anyone but the receiver tries.

## Output
Handoff id and path, receiver, files and locks transferred, open questions count.

## Result
`COMPLETE` when the record is filled and accepted, `BLOCKED` when the receiver is unknown or a section cannot be filled.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: the receiver runs `/day-start` and then `python tools/team.py handoff set <id> accepted --by <receiver>`.

## Toolchain
- If the handed-over task needs an asset (model, texture, animation, audio, music, VFX, UI art, video), the Context section names the category and the result of `python tools/toolchain.py require --agent <receiver> --category <c>`; the receiver re-runs it before accepting (`.claude/rules/toolchain-protocol.md`). Exit 3 = do not accept the asset part; log a gap.
