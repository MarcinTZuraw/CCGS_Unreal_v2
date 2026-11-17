---
name: ue-designops-battle-pass
description: "MUST use when a battle-pass track (tiers, duration, XP) and its premium/free economy must be proven with a CCGS_DESIGNOPS BATTLEPASS line. Do not invent a season calendar or a one-off event GDD."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [live-ops-designer, economy-designer, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Battle-pass track structure and the economy of that pass. Complements `ue-designops-season-cadence` (the window the pass sits in), `ue-designops-live-event-gdd` (one-off events), `ue-designops-currency` (currencies the pass spends), and `ue-designops-loot-datatables` (item rows).

# Battle-pass track and pass economy

This skill checks one existing battle pass: the free and premium tracks, tier count, duration, XP or progress rule, and the currencies or items already named as entry or premium cost. It merges track design and pass economy so the two are not described in conflicting documents.

Tiers and duration must already be written. If progress uses a curve, it must be an existing `UCurveTable` row evaluated with `FCurveTableRowHandle::Eval(float XValue, const FString& ContextString)` (both pins; `ECurveTableMode` is `Empty`, `SimpleCurves` or `RichCurves`). Do not call `FindSimpleCurve` on a table whose mode is `RichCurves`. If progress is only a written formula, cite the formula and mark the curve as not applicable.

Premium currency, entry cost, and catch-up rules stay inside this pass. Broader soft/hard currency policy stays in `ue-designops-currency`. Source and sink rates for the whole game stay in `ue-designops-source-sink`. Reward item rows stay in `ue-designops-loot-datatables`.

Proof line:

`CCGS_DESIGNOPS BATTLEPASS pin=<5.7.4|5.8.4> pass=<name> tiers=<int> duration_days=<int> tracks=<free|premium|both> xp_source=<curve|formula|missing>`

FAIL if the line is missing, `tiers` is 0, `duration_days` is 0, `tracks` is not one of the allowed values, or `xp_source` is `missing`.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Battle-pass document (tiers, tracks, duration) | available (process) | available (process) |
| `FCurveTableRowHandle::Eval`, `UCurveTable::FindCurve`, `ECurveTableMode` | available | available |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a battle-pass track and that pass's economy must emit `CCGS_DESIGNOPS BATTLEPASS`. Do NOT use it for: season drop calendars (`ue-designops-season-cadence`), one-off event GDDs (`ue-designops-live-event-gdd`), global currency policy (`ue-designops-currency`), or authoring new loot rows (`ue-designops-loot-datatables`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing pass document, the pass name, and any existing XP `UCurveTable` or written formula.
3. Record tier count, duration, free and/or premium tracks, entry or premium cost already named, and the XP or progress source. Do not add tiers.
4. If a curve is cited, confirm `UCurveTable` / `FCurveTableRowHandle::Eval` on this pin and note `ECurveTableMode`. Do not use `FindSimpleCurve` when the mode is `RichCurves`. If only a formula exists, mark `xp_source=formula`.
5. Capture `CCGS_DESIGNOPS BATTLEPASS`. FAIL if `tiers` or `duration_days` is 0, or `xp_source` is `missing`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent tiers, a premium track, or an XP curve that the pass document does not already name.
- NEVER call `FindSimpleCurve` on a `UCurveTable` whose `ECurveTableMode` is `RichCurves`.
- NEVER rewrite the season calendar or a one-off event GDD here.

### 4. Definition of Done (evidence required)

- Required evidence: the pass name, tier count, duration, track set, entry/premium cost citations, XP source (curve path plus mode, or formula path), and a `CCGS_DESIGNOPS BATTLEPASS pin=... pass=... tiers=... duration_days=... tracks=... xp_source=...` line.
- FAIL if the line is missing, `tiers` is 0, `duration_days` is 0, `xp_source` is `missing`, a track was invented, or `FindSimpleCurve` was used on a rich-curve table.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Tier count and duration come from the existing pass document
- [ ] Free and premium tracks are only those already named
- [ ] XP source is a cited curve (with mode) or a cited formula
- [ ] FindSimpleCurve was not used on RichCurves
- [ ] `CCGS_DESIGNOPS BATTLEPASS` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UCurveTable`, `FindCurve`, `FCurveTableRowHandle::Eval` and `ECurveTableMode` (`Empty`, `SimpleCurves`, `RichCurves`) were found in `CurveTable.h`. A live pass was not executed in this staging pass. |
| 5.8.4 | The same `UCurveTable` / `FCurveTableRowHandle::Eval` API is present. A live pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A written XP table in a spreadsheet is not an Eval proof until it is an existing `UCurveTable` or is honestly marked `formula`.
- 5.8.4: Same as 5.7.4.
- Both pins: Do not treat a season calendar slot as a pass track. Do not retune global sinks here.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- `Engine/Source/Runtime/Engine/Classes/Engine/CurveTable.h` (`UCurveTable::FindCurve`, `FCurveTableRowHandle::Eval`, `ECurveTableMode`).

<!-- skill-contract:end -->
