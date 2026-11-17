---
name: ue-metahuman-perf-budgets
description: "MUST use when official MetaHuman performance budgets are written or proven (character count, UMetaHumanComponentBase LOD thresholds, groom/LOD presence, named wall-clock or a confirmed pin stat). Emits CCGS_MH."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, engine-programmer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official MetaHuman, RigLogic, LiveLinkFaceImporter and installed Marketplace MetaHuman plugin trees of the 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Licence note:** MetaHuman content (characters, DNA, performances, bundled grooms and similar assets) is under Epic's MetaHuman licence and is limited to Unreal Engine use. This skill's text is `wlasny_PP` and does not restate the licence wording. Confirm the current terms on the official MetaHuman page before shipping. Do not treat third-party Marketplace extras as official Epic plugins. Asset provenance tag for MetaHuman content: `producent_1_1` when unchanged, `pochodny_od_producenta` when edited or exported; MetaHuman content is never tagged `wlasny_PP` (only this skill text is).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance Analyst (MetaHuman character count and frame time). Complements other `ue-metahuman-*` skills that emit `CCGS_MH`.

# MetaHuman performance budgets

Write the budget before the run: minimum and maximum `count`, and a maximum `time_ms`. `count` is the official domain count written in the plan (spawned `UMetaHumanComponentBase` actors, assembled characters, or LOD levels present — name the domain). Do not invent `GetMetaHumanCount`.

Time must come from a named wall-clock around a written window, or from a stat group confirmed on this pin. Do not invent a `STATGROUP_MetaHuman` name; if no official MetaHuman stat group is confirmed in this pin's headers, use the named wall-clock and say so.

Runtime cost knobs confirmed on both pins include `UMetaHumanComponentBase` properties such as `NeckCorrectivesLODThreshold` and `NeckProcControlRigLODThreshold`. A value of -1 disables LODing for that feature and must be written down if used. Groom and baked LOD presence is proven with `ue-metahuman-character-lods`. Crowd entity budgets on 5.8.4 belong to `ue-metahuman-crowds` and `ue-mass-perf-budgets`; do not duplicate them here. On 5.7.4 `MetaHumanCrowd` is absent.

The log line format is:

`CCGS_MH pin=<5.7.4|5.8.4> count=<int> time_ms=<float>`

FAIL when `count` is below the minimum or above the maximum, when `time_ms` is above the cap, or when the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UMetaHumanComponentBase` LOD thresholds (`NeckCorrectivesLODThreshold`, `NeckProcControlRigLODThreshold`) | available | available |
| Invented `STATGROUP_MetaHuman` / `GetMetaHumanCount` | not found as a required name — confirm or use a wall-clock | same |
| Plugin `MetaHumanCrowd` (pointer only) | not available | Experimental, default off — `ue-metahuman-crowds` |

## Proof

Run the written scene headless, emit one `CCGS_MH` line, and compare `count` and `time_ms` to the pre-written budget. FAIL on a missing line or a missed bound. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official MetaHuman character-count or frame-time budgets are written, measured, or gated. Do NOT use it for: authoring LODs (`ue-metahuman-character-lods`); Creator editing (`ue-metahuman-creator`); 5.8 crowd entity budgets (`ue-metahuman-crowds`); inventing a MetaHuman stat group.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the scene, the domain for `count`, the min/max `count` budget, the `time_ms` cap, and the official time source (confirmed stat or named wall-clock).
3. Confirm LOD threshold properties and the count source on this pin. Do not require `MetaHumanCrowd` on 5.7.4. Do not invent `STATGROUP_MetaHuman`.
4. Run the headless host (5.7.4: `-RenderOffScreen`, never `-nullrhi`) and capture a `CCGS_MH` line with `pin`, `count`, and `time_ms`.
5. Compare the line to the written budget. Record any LOD threshold or quality settings that were changed.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent `GetMetaHumanCount` or `STATGROUP_MetaHuman`.
- NEVER require `MetaHumanCrowd` on 5.7.4 or duplicate `ue-metahuman-crowds` here.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_MH` line is missing or when `count` / `time_ms` miss the written budget.

### 4. Definition of Done (evidence required)

- Required evidence: the written min/max `count` and `time_ms` cap, the official count and time source, and a `CCGS_MH pin=... count=... time_ms=...` line compared to those bounds.
- FAIL if the line is missing, if `count` is outside min/max, or if `time_ms` exceeds the cap.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Budget was written before the run
- [ ] `count` named its official domain
- [ ] Time came from a confirmed stat or a named wall-clock
- [ ] LOD thresholds used official `UMetaHumanComponentBase` properties when in scope
- [ ] Crowds were delegated to `ue-metahuman-crowds` on 5.8.4
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official SDK LOD thresholds and character/component types are present. `MetaHumanCrowd` is absent. A live budgeted MetaHuman run was not executed in this staging pass. |
| 5.8.4 | The same official types. Crowd budgets stay in `ue-metahuman-crowds`. A live budgeted run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort before the first posed frame, so `time_ms` is missing and looks like a budget failure. That is a host failure.
- 5.8.4: mixing Crowd instanced-skinned counts into a hero `count` field without naming the domain invalidates the budget.
- Both pins: `NeckCorrectivesLODThreshold = -1` keeps correctives on at every LOD and is not a default budget. Wall-clock scope must name which characters were on screen.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MetaHumanSDK / MetaHumanCharacter trees on 2026-11-17.
- `MetaHumanComponentBase.h` LOD threshold properties
<!-- skill-contract:end -->
