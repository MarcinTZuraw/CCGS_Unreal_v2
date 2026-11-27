---
name: ue-build-perf
description: "MUST use when cook or compile duration must be measured against a budget and proven with a CCGS_BUILD PERF line (build_s, cook_s, budget_s). Complements runtime perf skills; do not invent stat Lumen/Nanite or UAT timing CVars."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, devops-engineer, release-manager]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance / build (wall-clock UBT and UAT cook budgets). Complements `ue-build-ci-headless` (the job being timed) and official UAT `Scripts/BenchmarkBuild` sources. Runtime GPU budgets stay in skills such as `ue-render-perf`.

# Build and cook performance budgets

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

This budget is wall-clock time for compile and cook/stage, not frame time.

Record, on the active pin:

- `build_s`: UBT or BuildCookRun `-build` duration in seconds (from the UAT/UBT log timestamps or an external timer around the sourced command)
- `cook_s`: cook/stage duration in seconds
- `budget_s`: the agreed budget for the phase being gated
- `overrun`: 1 if the measured phase exceeds `budget_s`

Official UAT already contains a `Scripts/BenchmarkBuild` suite (`BenchmarkBuild.Automation.cs`, `BenchmarkCookTask.cs`, and related tasks, including the source typo filename `BernchmarkEditorPIETask.cs`). If a benchmark command is used, confirm its command name and flags in that folder on the pin; do not invent a `stat Build` or `stat Cook` command, and do not invent `BenchmarkBuild` flags.

Do not use runtime proof tokens (`CCGS_RENDER PERF`, `stat gpu`, invented `stat Lumen` / `stat Nanite`) as a substitute. Do not invent cook-timing CVars.

On 5.7.4, if an editor/cooker host is launched, use `-RenderOffScreen`, never `-nullrhi` (null RHI would also invalidate any accidental runtime timing).

Proof line:

`CCGS_BUILD PERF pin=<5.7.4|5.8.4> build_s=<float> cook_s=<float> budget_s=<float> overrun=<0|1>`

FAIL if the line is missing, if `budget_s` is missing when a budget was required, if `overrun` is 0 when the measured phase exceeded the budget, or if an invented `stat` command was used.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, time a sourced UBT build and/or BuildCookRun cook of <UPROJECT> against budget_s=<SECONDS>. Record build_s and cook_s from logs or a timer around the official command. Set overrun=1 if the gated phase exceeds the budget. Do not invent stat Build. Emit CCGS_BUILD PERF and FAIL if overrun is wrong.`
2. `Leave runtime GPU budgets to ue-render-perf. Leave the unattended CI command shape to ue-build-ci-headless.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when cook or compile duration must be measured against a budget and emit `CCGS_BUILD PERF`. Do NOT use it for: runtime GPU/frame budgets (`ue-render-perf` and similar), or inventing `stat Build` / `stat Cook`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: which phase is gated (build, cook, or both), the numeric `budget_s`, and the log or timer source.
3. Confirm any BenchmarkBuild command against `Engine/Source/Programs/AutomationTool/Scripts/BenchmarkBuild` on this pin, or time a sourced UBT/UAT command. Do not invent `stat` commands.
4. After a lock and "May I write this to [paths]?", run the timed job only on approved paths. On 5.7.4 pass `-RenderOffScreen` to an editor/cooker host and never `-nullrhi`.
5. Capture `CCGS_BUILD PERF`. FAIL if `overrun` is 0 when the budget was exceeded, or if timing was taken from an invented stat command.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `stat Build`, `stat Cook`, `stat Lumen` or `stat Nanite` as official timing commands.
- NEVER report `overrun=0` when the measured phase exceeded `budget_s`.
- NEVER use a runtime GPU proof line as a substitute for this cook/compile budget.

### 4. Definition of Done (evidence required)

- Required evidence: the timed official command, log or timer excerpts for `build_s` / `cook_s`, the agreed `budget_s`, and a `CCGS_BUILD PERF pin=... build_s=<float> cook_s=<float> budget_s=<float> overrun=<0|1>` line.
- FAIL if the line is missing, `budget_s` is missing when a budget was required, `overrun` is 0 when the budget was exceeded, or an invented `stat` command was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Durations come from a sourced UBT/UAT log or a timer around that command
- [ ] `overrun` matches the budget comparison
- [ ] No invented `stat Build` / `stat Cook`
- [ ] Runtime GPU skills were not used as a substitute

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | UBT/UAT logs and `Scripts/BenchmarkBuild` sources are present. A live timed cook was not executed in this staging pass. |
| 5.8.4 | The same timing sources are present. Confirm any BenchmarkBuild flag on this pin before requiring it. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the identifiers named in this skill are present on both pins unless a bullet below marks one pin only.

- The BenchmarkBuild folder contains a typo filename (`BernchmarkEditorPIETask.cs`); do not invent a corrected official type name from that typo.
- This proof is seconds of cook/compile, not milliseconds of GPU.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Programs/AutomationTool/Scripts/BenchmarkBuild`
- `Engine/Source/Programs/AutomationTool/Scripts/BuildCookRun.Automation.cs`
- `Engine/Build/BatchFiles/Build.bat`
<!-- skill-contract:end -->
