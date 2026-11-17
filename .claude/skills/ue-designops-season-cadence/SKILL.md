---
name: ue-designops-season-cadence
description: "MUST use when a season calendar or content cadence must be proven with a CCGS_DESIGNOPS SEASON line. Do not invent battle-pass tracks, live-event GDD sections, or a social-post calendar."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [live-ops-designer, producer, community-manager]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Live-ops calendar and drop cadence (dates, slots, cadence window). Complements `ue-designops-live-event-gdd` (one event's GDD), `ue-designops-battle-pass` (track and economy), `ue-designops-social-calendar` (player-facing posts), and `content-audit` (planned vs built counts).

# Season calendar and content cadence

This skill dates and spaces live content. It does not write a single event's GDD, a battle-pass track, or a social-post calendar.

A season calendar is one existing document (or a dated table in the repo) that lists drops for one named season or window: date, slot name, content type already named in the source, and owner. A cadence is the written gap between drops (days) for that same window. Empty dates, invented slots, and a year-long calendar that the input did not name are out of scope.

No engine type is required to date a calendar. If a drop's rewards already live in a `UDataTable` or `UCurveTable`, point at the existing row or curve and leave evaluation to `ue-designops-loot-datatables`. Do not invent a season subsystem, a scheduler actor, or a CVar that starts events.

Proof line:

`CCGS_DESIGNOPS SEASON pin=<5.7.4|5.8.4> window=<name> slots=<int> dated=<int> cadence_days=<int> gaps=<int>`

FAIL if the line is missing, `slots` is 0, any listed slot has no date (`dated` < `slots`), or `cadence_days` is 0 when the window has two or more slots.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Season calendar as a dated document | available (process) | available (process) |
| Engine event scheduler / season CVar | do not invent | do not invent |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a season calendar or the drop cadence of one named window must emit `CCGS_DESIGNOPS SEASON`. Do NOT use it for: a single live-event GDD (`ue-designops-live-event-gdd`), battle-pass track or economy (`ue-designops-battle-pass`), social or community post dates (`ue-designops-social-calendar`), or a planned-versus-built count (`content-audit`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing calendar or window document, the season or window name, and the written cadence if one already exists.
3. List every slot already named in that window with its date, content type, and owner. Do not add a slot that the document does not name.
4. Compute `cadence_days` from the written rule or, if none is written, from the gaps between dated slots, and count undated slots as `gaps`. Do not invent an engine scheduler.
5. Capture `CCGS_DESIGNOPS SEASON`. FAIL if `slots` is 0, `dated` is less than `slots`, or `cadence_days` is 0 when two or more slots exist.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a season slot, drop date, or engine event scheduler / season CVar.
- NEVER author a battle-pass track, a live-event GDD, or a social-post calendar in this skill.
- NEVER treat `content-audit` counts as a substitute for dates and cadence.

### 4. Definition of Done (evidence required)

- Required evidence: the window name, the slot table (date, type, owner) with repo-relative paths, the written or derived `cadence_days`, the undated-slot count, and a `CCGS_DESIGNOPS SEASON pin=... window=... slots=... dated=... cadence_days=... gaps=...` line.
- FAIL if the line is missing, `slots` is 0, any listed slot is undated, `cadence_days` is 0 when two or more slots exist, or a slot was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Window name comes from the existing document
- [ ] Every listed slot has a date, type and owner already present in the source
- [ ] No slot was added beyond the source
- [ ] cadence_days is written or derived from dated gaps
- [ ] `CCGS_DESIGNOPS SEASON` is present and thresholds hold

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | This is a document and cadence check. No official season scheduler type was required or found as a must-use API. A live calendar run was not executed in this staging pass. |
| 5.8.4 | Same process on 5.8.4. Do not invent a 5.8-only event scheduler. A live calendar run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Do not stall the calendar because a gameplay event actor is missing; date the document first.
- 5.8.4: Same as 5.7.4: a 5.8 plugin is not a season calendar.
- Both pins: A social-post date is not a content-drop date. A battle-pass tier is not a season slot unless the calendar already names it as one.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- Process evidence lives in the indicated calendar or window document in this repository.

<!-- skill-contract:end -->
