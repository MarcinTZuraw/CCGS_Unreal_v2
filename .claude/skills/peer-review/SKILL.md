---
name: peer-review
description: "Mutual supervision of work — open or perform a review record routed by the hierarchy (reviewer sign-off + lateral peer review) with a concrete checklist. MUST use when another agent's work must be reviewed by a peer."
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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when another agent's work must be reviewed by a peer.

### 2. Mandatory steps (in order)

1. Read the inputs this skill names (project files, GDDs, sprint or team files) from disk; anything missing is logged with `python tools/ask.py` or `/gap-fill`, never guessed.
2. Apply the "Steps" section where the task touches it
3. Apply the "Rules" section where the task touches it
4. Apply the "Result" section where the task touches it
5. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER review your own work; NEVER pass without reading the artifact.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: a review note with findings, severity and verdict.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Findings cite file and line
- [ ] Each finding has a suggested fix
- [ ] The verdict matches the findings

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
