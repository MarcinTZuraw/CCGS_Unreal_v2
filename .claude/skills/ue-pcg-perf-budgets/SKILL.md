---
name: ue-pcg-perf-budgets
description: "MUST use when PCG generation time, instance caps, or per-node FCallTime / FExtraCapture budgets are set or checked (PrepareData, Execution, Total, Wall; GPUTime on 5.8.4 only). Complements ue-frame-budget-gates."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, engine-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the official PCG plugin trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections or third-party PCG plugins. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance (PCG generation budgets). Complements `ue-frame-budget-gates` and `ue-insights-headless-capture`; those skills do not define PCG instance or `FCallTime` budgets.

# PCG performance budgets

Budgets for this skill are written numbers: a maximum instance count and a maximum generation time (`time_ms`). Optionally, per-node times from official profiling structs may be used when they can be read on the active pin.

`PCGUtils::FCallTime` (in `Utils/PCGExtraCapture.h`, editor/`PCG_PROFILING_ENABLED` path) has on both pins: `PrepareDataTime`, `ExecutionTime`, `PostExecuteTime`, `PrepareDataWallTime()`, `ExecutionWallTime()`, `TotalTime()`, `TotalWallTime()`, plus frame counters and `OutputDataMemorySize`. On 5.8.4 only, `FCallTime` also has `TOptional<double> GPUTime` and optional CPU/GPU output memory sizes. Do not read `GPUTime` on 5.7.4.

If `FExtraCapture` / `FCallTime` cannot be queried from the headless script on this pin, use a wall-clock around the generate call and still log `CCGS_PCG_GEN`. Say which clock was used. Do not invent a CSV profiler switch or a PCG commandlet to fill the gap.

Run the generate through `ue-pcg-python-headless` (or the World Partition builder when the graph is partitioned). FAIL if instances exceed the cap or if `time_ms` (or a named `FCallTime` field that was budgeted) exceeds its threshold.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `PCGUtils::FCallTime` with `PrepareDataTime`, `ExecutionTime`, `TotalTime()`, `TotalWallTime()` | available (`PCGExtraCapture.h`) | available |
| `FCallTime::GPUTime`, `OutputCPUMemorySize`, `OutputGPUMemorySize` | not available | available (`TOptional` fields) |
| `PCGUtils::FExtraCapture` | available | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PCG instance caps, generation-time budgets, or per-node `FCallTime` / `FExtraCapture` numbers are defined or checked. Do NOT use it for: engine-wide frame or Insights capture (`ue-frame-budget-gates`, `ue-insights-headless-capture`, `ue-csv-profiler`); writing the headless command (`ue-pcg-python-headless`); choosing ISM vs FastGeo (`ue-pcg-mesh-instancing`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the graph/component, the instance cap, the `time_ms` budget, and any optional per-node `FCallTime` field budgets (`PrepareDataTime`, `ExecutionTime`, `TotalWallTime`, and on 5.8.4 only `GPUTime`).
3. Write those budgets down before any generate. Name the clock: wall-clock around generate, or official `FCallTime` fields that exist on this pin.
4. Confirm `GPUTime` only if the pin is 5.8.4. On 5.7.4 a GPU-time budget is NOT SOURCEABLE; drop it or FAIL the plan, do not substitute a guessed counter.
5. Run `ue-pcg-python-headless` (or the partitioned builder when that skill applies). Capture `CCGS_PCG_GEN` and, when available, the `FCallTime` fields that were budgeted.
6. Compare every captured number to its pre-written budget. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER read or require `FCallTime::GPUTime` on 5.7.4.
- NEVER invent a PCG profiler commandlet, `-csvexit`, or an unsourced Insights provider to stand in for these budgets.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when instances or budgeted times exceed their thresholds, or when the log line is missing.

### 4. Definition of Done (evidence required)

- Required evidence: the pre-written instance cap and time budgets, the generate command and exit code 0, the `CCGS_PCG_GEN` line, and any `FCallTime` fields that were part of the budget (with the pin they came from).
- FAIL if instances exceed the cap, if any budgeted time exceeds its threshold, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Instance cap and time budgets were written before the generate
- [ ] The clock used (wall-clock vs `FCallTime`) is named
- [ ] `GPUTime` was not required on 5.7.4
- [ ] The generate ran through the shared headless or builder proof
- [ ] Every budgeted field was compared, not just glanced at
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `FCallTime` / `FExtraCapture` present with Prepare/Execution/Total/Wall helpers. `GPUTime` is not on this struct. Live generate-and-budget run was not executed in this staging pass. |
| 5.8.4 | Same `FCallTime` fields plus `GPUTime` and optional CPU/GPU output memory sizes. Live generate-and-budget run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: copying a 5.8 budget sheet that includes `GPUTime` will not parse. `-nullrhi` can make the wall-clock look like an instant failure rather than a generate cost. `PCG_PROFILING_ENABLED` / editor-only capture may be absent in some targets; fall back to wall-clock and say so.
- 5.8.4: `GPUTime` is `TOptional<double>`; a missing optional is not a zero. Do not compare CPU `ExecutionTime` with GPU time as if they were the same clock.
- Both pins: `TotalTime()` is Prepare+Execution work time; `TotalWallTime()` is a different span. Mixing them across runs invalidates the budget.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 PCG trees on 2026-11-17.
- `Engine/Plugins/PCG/Source/PCG/Public/Utils/PCGExtraCapture.h`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8
<!-- skill-contract:end -->
