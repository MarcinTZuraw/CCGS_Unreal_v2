---
name: ue-designops-feedback-triage
description: "MUST use when player feedback must be routed (community / bug / design) and proven with a CCGS_DESIGNOPS FEEDBACK line. Do not open tickets, reply to players, or rewrite a playtest report template."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [community-manager, qa-lead, producer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Routing of existing player feedback into community, bug, or design queues. Complements `playtest-report` (structuring one playtest), `bug-triage` (open product bugs), `ue-designops-moderation` (rule breaks), and `ue-designops-retention-kpis` (quantitative retention).

# Player feedback triage

This skill routes existing player feedback. It does not run a new playtest, does not open tickets, and does not reply to players.

Each item needs a source quote or excerpt already in the input notes, a route of exactly one of `community`, `bug`, or `design`, and a short reason tied to that quote. Items that are rule-break reports are handed off as a note to `ue-designops-moderation` and are not judged here. Do not invent a theme that the notes do not support.

This is not `playtest-report` (that skill fills a playtest template) and not `bug-triage` (that skill re-prioritises an open bug list). A routed bug is a recommendation, not a filed ticket.

Proof line:

`CCGS_DESIGNOPS FEEDBACK pin=<5.7.4|5.8.4> items=<int> routed=<int> unsourced=<int>`

FAIL if the line is missing, `items` is 0, `routed` is less than `items`, or `unsourced` is greater than 0.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Feedback routing from existing notes | available (process) | available (process) |
| Opening tickets or player replies from this skill | forbidden | forbidden |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when existing player feedback must be routed and emit `CCGS_DESIGNOPS FEEDBACK`. Do NOT use it for: filling a playtest template (`playtest-report`), re-prioritising an open bug list (`bug-triage`), applying moderation rules (`ue-designops-moderation`), or defining retention KPIs (`ue-designops-retention-kpis`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing notes, inbox digest, or feedback file.
3. Extract each already-written item with a quote and a place in the file. Do not invent a theme.
4. Assign exactly one route (`community`, `bug`, or `design`) and a reason tied to the quote. Do not open a ticket and do not reply to a player. Rule-break reports are noted for moderation, not judged here.
5. Capture `CCGS_DESIGNOPS FEEDBACK`. FAIL if any item has no quote or no route.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a feedback item or a theme that the notes do not already contain.
- NEVER open a ticket, change an open bug list, or send a player reply from this skill.
- NEVER use this skill as a substitute for `playtest-report` templates or `bug-triage` priority boards.

### 4. Definition of Done (evidence required)

- Required evidence: the notes path, the item table (quote, place, route, reason), counts, and a `CCGS_DESIGNOPS FEEDBACK pin=... items=... routed=... unsourced=...` line.
- FAIL if the line is missing, `items` is 0, an item has no quote or no route, an item was invented, or a ticket/reply was sent.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every item has a quote and a place in the source notes
- [ ] Every item has exactly one route: community, bug, or design
- [ ] No ticket was opened and no player was messaged
- [ ] No theme was invented
- [ ] `CCGS_DESIGNOPS FEEDBACK` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Process check only. No feedback mailbox was contacted in this staging pass. |
| 5.8.4 | Same process check on 5.8.4. No feedback mailbox was contacted in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A playtest template with empty fields is not a routed item list.
- 5.8.4: Same as 5.7.4.
- Both pins: Do not file bugs here. Do not treat a retention KPI as a feedback route.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- Feedback notes as indicated in the task.

<!-- skill-contract:end -->
