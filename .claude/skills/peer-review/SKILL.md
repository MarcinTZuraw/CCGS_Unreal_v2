---
name: peer-review
description: "Mutual supervision of work — open or perform a review record routed by the hierarchy (reviewer sign-off + lateral peer review) with a concrete checklist."
owners: [lead-programmer, qa-lead]
argument-hint: "new <subject> | do <review-id> | list"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(python tools/team.py *), Bash(python tools/locks.py *), Bash(python3 tools/team.py *), Bash(python3 tools/locks.py *), Bash(py tools/team.py *), Bash(py tools/locks.py *)
model: sonnet
---

# Peer Review

Requirement fulfilled: **5 (mutual supervision)** and 6 (shared care for correctness). Not a replacement for `/code-review` or `/design-review`: run those as part of step 3 when they apply.

## Steps

### new <subject>
1. Identify the author (ME) and the files/changes. Check locks are released or recorded (`python tools/locks.py list`).
2. `python tools/team.py review new --from ME --slug <short> --subject "<subject>"` — the reviewer (reports-to) and the peer reviewer are taken from `production/team/hierarchy.json`; both get an inbox message.
3. List the files and acceptance criteria in the record. Journal it with `--kind review`.

### do <review-id>
1. Read the record, the author's handoff/journal entries and the changed files (`git diff`).
2. Walk the checklist in the record. For code add `/code-review`; for design `/design-review`; for UE assets the project's asset policy.
   A box is ticked only with evidence (file:line, test output, diff). No evidence → leave unticked and write why — never "looks fine".
3. Write findings (severity: blocker / major / minor) and a verdict in the record; set status:
   `python tools/team.py review set <id> approved --by ME` (only the record's reviewer may approve; needs Findings, Verdict, all boxes ticked, no NOT ASSESSED) or `changes-requested --by ME` (reviewer or peer reviewer). `review check <id>` shows what is missing.
4. Message the author the verdict; if the author and reviewer disagree, escalate to the shared parent (coordination rule 3).

### list
`python tools/team.py review list --status pending` and report items older than one day as overdue.

## Rules
- You may not review your own work. The peer reviewer must not be the author's direct report.
- A reviewer who cannot assess (missing files, no tests) records `NOT ASSESSED — <reason>` and logs a gap; it is not an approval.

## Result
`APPROVED`, `CONCERNS` or `BLOCKED` (reviewer verdict); `NOT ASSESSED` when an input could not be read.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/gap-fill` for anything the review found missing.
