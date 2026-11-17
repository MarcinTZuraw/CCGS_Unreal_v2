---
name: ue-world-perf-budgets
description: "MUST use when a written World Partition or world-rendering frame budget must be proven with a CCGS_WORLD PERF line. Complements ue-world-hlod and world-optimization; do not invent unsourced stat commands."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, world-builder, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (written world time and loaded-cell gates). Complements `ue-world-hlod` (builder proof), `ue-world-wp-streaming` (cell counts), `world-optimization`, and `ue-insights-profile`.

# World performance budgets

HLOD builds stay in `ue-world-hlod`. Cell presence stays in `ue-world-wp-streaming`. This skill is the written budget: a host with a real RHI records `time_ms` and loaded cells against caps that existed before the run.

Sourced hooks on both pins include `wp.Runtime.HLOD` and the other `wp.Runtime.*` CVars listed in `ue-world-wp-streaming`. Do not invent `wp.Runtime.EnableStreaming` or unsourced `stat` commands. If a `stat` command is used, it must be sourced from the installed engine on this pin or the result is NOT SOURCEABLE.

5.8-only `DynamicLoadingRange` must not be required on 5.7.4. (CCGS check 2026-11-17: in 5.8.4 the feature appears as `FDynamicLoadingRangeScales` / `GetDynamicLoadingRangeScales()` in `WorldPartitionRuntimeHashSet.cpp`; no identifier containing `DynamicLoadingRange` exists in 5.7.4.) This skill is not a substitute for `ue-frame-budget-gates` or `world-optimization`.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`. Write `budget_ms` and the loaded-cell cap before the run.

Proof line:

`CCGS_WORLD PERF pin=<5.7.4|5.8.4> time_ms=<float> cells=<int> budget_ms=<float>`

FAIL if the line is missing, if `time_ms` is greater than `budget_ms`, if `cells` is above the written cap, or if `-nullrhi` was used.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On partitioned map <MAP>, pin <5.7.4|5.8.4>, write budget_ms=<N> and a loaded-cell cap first. Launch with -RenderOffScreen (never -nullrhi). Emit CCGS_WORLD PERF time_ms=<float> cells=<int> budget_ms=<float> and FAIL if time_ms exceeds budget_ms or cells exceed the cap.`
2. `Do not invent wp.Runtime.EnableStreaming. Do not treat an HLOD builder log as this frame-time gate.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a written World Partition or world-rendering frame budget must emit `CCGS_WORLD PERF`. Do NOT use it for: HLOD builder execution (`ue-world-hlod`), streaming-source proofs alone (`ue-world-wp-streaming`), or generic Insights (`ue-insights-profile` / `world-optimization`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the map, the written `budget_ms`, and the written loaded-cell cap. Stop with NOT ASSESSED if either cap is missing.
3. Confirm sourced `wp.Runtime.*` names on this pin. Do not invent `wp.Runtime.EnableStreaming`. Do not require `DynamicLoadingRange` on 5.7.4. Do not treat unsourced `stat` commands as evidence.
4. Run the host with a real RHI. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`. Record `time_ms` and `cells` against the pre-written caps.
5. Capture `CCGS_WORLD PERF`. FAIL if `time_ms` is greater than `budget_ms`, if `cells` is above the cap, or if `-nullrhi` was used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `wp.Runtime.EnableStreaming` or unsourced `stat` commands.
- NEVER pass `-nullrhi` on either pin; a world budget needs a real RHI, and 5.7.4 must use `-RenderOffScreen`.
- NEVER require 5.8-only `DynamicLoadingRange` on 5.7.4.
- NEVER treat this gate as a substitute for `ue-world-hlod` or `ue-frame-budget-gates`.

### 4. Definition of Done (evidence required)

- Required evidence: the pre-written `budget_ms` and loaded-cell cap, the host command (RHI flags visible), the measured `time_ms` and `cells`, and a `CCGS_WORLD PERF pin=... time_ms=... cells=... budget_ms=...` line.
- FAIL if the line is missing, `budget_ms` or the cell cap was not written first, `time_ms` is greater than `budget_ms`, `cells` is above the cap, `-nullrhi` was used, or an unsourced `stat` command was treated as evidence.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Written `budget_ms` and loaded-cell cap existed before the run
- [ ] Host used a real RHI (no `-nullrhi`); 5.7.4 used `-RenderOffScreen`
- [ ] No unsourced `stat` command or invented `wp.Runtime.EnableStreaming` CVar
- [ ] `time_ms` is at or under `budget_ms`
- [ ] `cells` is at or under the written cap
- [ ] `CCGS_WORLD PERF` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Sourced `wp.Runtime.*` CVars and World Partition runtime types were found. A live budgeted world run was not executed in this staging pass. |
| 5.8.4 | The same sourced CVars are present. `DynamicLoadingRange` exists on 5.8.4 only and must not be required on 5.7.4. A live budgeted world run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` yields no honest `time_ms`. Do not require `DynamicLoadingRange`.
- 5.8.4: if loading-range scaling is used, write the 5.8-only identifier and keep a 5.7 path without it.
- Both pins: this is not a substitute for `ue-world-hlod` (builder) or for `world-optimization`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Private/WorldPartition/WorldPartition.cpp` (`wp.Runtime.*`), `WorldPartitionRuntimeHash.cpp` (5.8 `DynamicLoadingRange`).

<!-- skill-contract:end -->
