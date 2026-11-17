---
name: ue-designops-live-event-gdd
description: "MUST use when one live event's GDD (goals, timing, rewards, exit) must be proven with a CCGS_DESIGNOPS EVENTGDD line. Do not invent a season calendar, battle-pass track, or new reward rows."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [live-ops-designer, game-designer, economy-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** GDD for a single live event (goal, window, rewards, exit rules). Complements `ue-designops-season-cadence` (where the event sits on the calendar), `ue-designops-battle-pass` (season track), `ue-designops-source-sink` (economy rates), and `design-system` (generic GDD authoring).

# Live event GDD

This skill completes or checks one existing live-event GDD. It does not date a whole season and it does not design a battle pass.

Required sections, filled only from the existing document or marked as missing: goal (one sentence), player-facing name already in the source, start and end already written, eligibility, rewards already named, fail or exit condition, and what happens to unclaimed rewards. A missing section is a gap, not a new invention.

Rewards named in the GDD must point at an existing row, curve, or document entry. Do not add a loot row here (`ue-designops-loot-datatables`) and do not retune source/sink rates here (`ue-designops-source-sink`). If the event is already a slot on a season calendar, cite that slot; do not rewrite the calendar.

Proof line:

`CCGS_DESIGNOPS EVENTGDD pin=<5.7.4|5.8.4> event=<name> sections=<int>/7 rewards_named=<int> rewards_sourced=<int>`

FAIL if the line is missing, `sections` is less than 7, the event has no written start or end, or `rewards_sourced` is less than `rewards_named`.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Event GDD as a document | available (process) | available (process) |
| New loot or currency rows authored here | forbidden | forbidden |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when one live event's GDD must emit `CCGS_DESIGNOPS EVENTGDD`. Do NOT use it for: season calendars (`ue-designops-season-cadence`), battle-pass tracks (`ue-designops-battle-pass`), source/sink rate models (`ue-designops-source-sink`), or generic system GDD authoring (`design-system`) except as a cited source.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing event GDD, the event name, and any calendar slot or reward table already cited.
3. Check the seven required sections (goal, name, start, end, eligibility, rewards, exit/unclaimed). Mark a missing section as a gap; do not invent it.
4. For every named reward, record a source path or row. Count `rewards_sourced` only when that source already exists. Do not add DataTable rows here.
5. Capture `CCGS_DESIGNOPS EVENTGDD`. FAIL if fewer than seven sections are present or any named reward is unsourced.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a reward, start date, or end date that the GDD does not already carry.
- NEVER add or edit `UDataTable` / `UCurveTable` rows in this skill.
- NEVER rewrite a season calendar or a battle-pass track here.

### 4. Definition of Done (evidence required)

- Required evidence: the event name, the seven-section checklist with paths, the named-versus-sourced reward counts, and a `CCGS_DESIGNOPS EVENTGDD pin=... event=... sections=... rewards_named=... rewards_sourced=...` line.
- FAIL if the line is missing, `sections` is less than 7, start or end is missing, a named reward has no source, or a new reward was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] All seven required sections are present or explicitly marked missing (and then FAIL)
- [ ] Start and end are written in the source
- [ ] Every named reward has an existing source
- [ ] No calendar or battle-pass rewrite was performed
- [ ] `CCGS_DESIGNOPS EVENTGDD` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Document check only. Reward pointers may cite existing `UDataTable` rows verified on this pin, but this skill does not author them. A live event was not executed in this staging pass. |
| 5.8.4 | Same document check on 5.8.4. A live event was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A missing eligibility section is a FAIL, not a default of 'everyone'.
- 5.8.4: Same as 5.7.4.
- Both pins: Do not treat a season slot name as a complete event GDD. Do not invent loot rows to make `rewards_sourced` match.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- Event GDD path as indicated in the task; reward sources as existing tables or documents in this repository.

<!-- skill-contract:end -->
