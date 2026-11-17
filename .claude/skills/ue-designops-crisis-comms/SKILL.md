---
name: ue-designops-crisis-comms
description: "MUST use when a crisis or incident communication plan (severity, owner, first-hour steps, player message) must be proven with a CCGS_DESIGNOPS CRISIS line. Do not publish, and do not write routine patch notes."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [community-manager, producer, release-manager]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Crisis and incident communication plan. Complements `patch-notes` (routine player notes), `hotfix` (engineering hotfix path), `launch-checklist` (launch comms items), and `ue-designops-moderation` (standing community rules).

# Crisis communication plan

This skill checks one existing crisis or incident comms plan, or records gaps in that plan. It does not publish a message and it does not write ordinary patch notes.

Required fields, filled only from the existing plan or marked missing: severity scale already written, decision owner, first-hour steps, player-facing holding message already drafted or explicitly absent, channels already named, and a follow-up or close condition. A missing field is a gap. Do not invent a holding message as if it had been approved.

This skill does not start a hotfix branch (`hotfix`) and does not post to any channel. Confirmation is required before any outgoing message, and this skill never sends one.

Proof line:

`CCGS_DESIGNOPS CRISIS pin=<5.7.4|5.8.4> incident=<name> severity=<set|missing> owner=<set|missing> first_hour=<int> holding=<set|missing|explicit-none>`

FAIL if the line is missing, `severity` is `missing`, `owner` is `missing`, or `first_hour` is 0.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Written crisis plan | available (process) | available (process) |
| Outgoing publish from this skill | forbidden | forbidden |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a crisis or incident communication plan must emit `CCGS_DESIGNOPS CRISIS`. Do NOT use it for: routine patch notes (`patch-notes`), hotfix engineering (`hotfix`), launch-day comms ticks (`launch-checklist`), or standing moderation rules (`ue-designops-moderation`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing plan or incident note, and the incident name if one is already written.
3. Record severity, owner, first-hour steps, holding message state, named channels, and the close or follow-up condition. Mark missing fields; do not invent an approved message.
4. Confirm that this pass will not publish or send anything. If a draft holding message exists, keep it as a draft pending confirmation.
5. Capture `CCGS_DESIGNOPS CRISIS`. FAIL if severity or owner is missing, or if `first_hour` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER publish, post, or send a player or press message from this skill.
- NEVER invent an approved holding message, a severity, or an owner that the plan does not already name.
- NEVER start a hotfix branch or rewrite patch notes here.

### 4. Definition of Done (evidence required)

- Required evidence: the incident or plan path, severity and owner state, the first-hour step list, holding-message state, channels, and a `CCGS_DESIGNOPS CRISIS pin=... incident=... severity=... owner=... first_hour=... holding=...` line.
- FAIL if the line is missing, severity or owner is missing, `first_hour` is 0, a message was published, or a holding message was invented as approved.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Severity and owner are written in the source
- [ ] At least one first-hour step is written
- [ ] Holding message is a cited draft, explicit-none, or missing (missing FAILs only if the plan claims one exists unsigned — still do not invent it)
- [ ] No message was published
- [ ] `CCGS_DESIGNOPS CRISIS` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Process check only. No engine comms API is required. No message was sent in this staging pass. |
| 5.8.4 | Same process check on 5.8.4. No message was sent in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A Discord or store post is not a plan. The plan must exist as a document in the repo or as the indicated file.
- 5.8.4: Same as 5.7.4.
- Both pins: Routine patch notes are not crisis comms. A hotfix ticket is not a first-hour comms step unless the plan says so.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- Crisis or incident plan as indicated in the task.

<!-- skill-contract:end -->
