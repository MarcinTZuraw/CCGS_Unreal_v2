---
name: ue-frame-budget-gates
description: "MUST use when frame time, memory or draw-call budgets are judged pass or fail against measured data (CSV Profiler rows, Insights exports, logged stat unit/memory). Complements perf-profile and ue-insights-profile, which give no measured verdict."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, qa-lead, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 engine trees. No text was copied from unlicensed skill collections. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Complements:** `perf-profile` (report format and `performance.enforce`); `ue-insights-profile` (trace analysis); `ue-csv-profiler` and `ue-insights-headless-capture` (how to obtain the data this skill judges).

# Frame, memory and draw-call budget gates

Budgets come from `project.yaml` keys already named by `perf-profile` / `ue-insights-profile`: `target_framerate`, `frame_budget_ms`, `memory_ceiling_mb`, `draw_call_limit`. If a required key is missing, that metric is `NOT ASSESSED - no budget`; do not invent a number. `performance.enforce` (`warn` / `block` / `off`) says whether a violation blocks, not whether it is measured.

Measurements must come from a real capture or log produced on the active pin:

- Engine CSV Profiler output from `ue-csv-profiler` (the file named by `Capture Ended. Writing CSV to file :`)
- An Insights export the user or a prior capture actually produced (`ue-insights-headless-capture` / `ue-insights-profile`)
- Logged `stat unit`, `stat memory` / `stat llm`, or `stat scenerendering` output captured from the same run

`FStatUnitData` and `StatUnit` identifiers are present on both pins (`EditorViewportClient.h`). `stat llm` was previously noted in `ue-insights-profile` for 5.7.4. Column names in a CSV must be taken from the file header, not guessed. Thread-only columns (Game or GPU) are not the whole-frame budget unless the budget text says they are.

PIE is not budget evidence. Warmup frames must be excluded if the capture notes a warmup count; if the warmup is unknown, report that and do not pretend the first frames are steady state.

PASS requires every metric that has both a budget and a measurement to be inside budget. One metric over budget is FAIL when `performance.enforce` is `warn` or `block` (the enforce value then says whether the fail blocks a gate). When `performance.enforce` is `off`, still report the numbers and say that violations are informational, but do not call the result PASS if a budget was exceeded; call it CONCERNS and list the overages.

## Identifiers and inputs checked (2026-11-17)

| Item | 5.7.4 | 5.8.4 |
|---|---|---|
| `FStatUnitData`, `StatUnit` | available | available |
| `FCsvProfiler` output as measurement source | available (see `ue-csv-profiler`) | available |
| Insights file as measurement source | available (see `ue-insights-headless-capture`) | available |
| Live `stat` commands in a running session | not run | not run |

## Measurement command (when a fresh capture is needed)

Use `ue-csv-profiler` or `ue-insights-headless-capture` rather than inventing a third capture path. If only a `stat unit` log is requested, run the same windowless `-game` command with `-ExecCmds` that the project already uses for automation, then `-RenderOffScreen` (NEVER `-nullrhi` on 5.7.4), and keep the log excerpt. Do not type fictional millisecond values into the report.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin, each budget, each measured value, the source file, and `performance.enforce`. Anything not measured is `NOT ASSESSED`, never PASS.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when frame time, memory or draw-call budgets are judged pass or fail against measured data. Do NOT use it for: taking the Insights or CSV capture itself (`ue-insights-headless-capture`, `ue-csv-profiler`); writing the wider optimization report (`perf-profile`); comparing two captures for regression (`ue-perf-regression-compare`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the capture or log file, the `project.yaml` budget keys, and the resolved `performance.enforce` value (`warn`, `block` or `off`; any other value is surfaced and then treated as `warn`).
3. For each of frame time, memory and draw calls, record BUDGET FOUND or BUDGET ABSENT, and MEASUREMENT FOUND or MEASUREMENT ABSENT. Absent budget or measurement makes that metric NOT ASSESSED, never a silent pass.
4. Read values only from the file or log. Map columns from the actual header. Exclude documented warmup frames. Do not use PIE figures.
5. Compare each paired budget and measurement. Over budget is FAIL when enforce is `warn` or `block`, and CONCERNS when enforce is `off`. All paired metrics inside budget, with at least one pair present, is PASS.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent a budget or a measured number.
- NEVER treat a missing measurement as "inside budget".
- NEVER use PIE as budget evidence.
- NEVER pass `-nullrhi` on 5.7.4 if this skill has to request a fresh log; use `-RenderOffScreen`.
- NEVER call the result PASS when any paired metric is over budget.

### 4. Definition of Done (evidence required)

- Required evidence: the pin, `performance.enforce`, a table of budget key, budget value, measured value, source file and line or column, and the verdict. The source file path must exist.
- FAIL if any paired metric is over budget and enforce is not `off`; also FAIL if numbers were typed without a source file.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every budget key is listed as found or absent
- [ ] Every measurement cites a real file, column or log line
- [ ] Warmup handling is stated
- [ ] Game-thread or GPU-thread only values were not silently used as the full frame budget
- [ ] PIE was not used
- [ ] The verdict matches the over-budget rule for the resolved `performance.enforce`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `FStatUnitData` / `StatUnit` present. CSV and Insights captures are available as inputs via the complementary skills. A live `stat unit` session was not run. Public 5.7 docs do not certify installed 5.7.4 timing. |
| 5.8.4 | The same identifiers are present. A live `stat unit` session was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: do not reuse a 5.8-only CSV column if it is not in the 5.7.4 file header. If a fresh windowless log is needed, `-nullrhi` can abort the editor.
- 5.8.4: same header-driven column rule; do not assume 5.7 column names survived unchanged without opening the file.
- Both pins: `performance.enforce=off` does not turn an over-budget run into PASS. Thread-local stats are not automatically the frame budget.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the installed 5.7.4 and 5.8.4 trees on 2026-11-17.
- `project.yaml` budget keys as already named by `perf-profile` and `ue-insights-profile`
- `Engine/Source/Editor/UnrealEd/Public/EditorViewportClient.h` (`FStatUnitData`, `StatUnit`)
- Complementary skills `ue-csv-profiler` and `ue-insights-headless-capture`
<!-- skill-contract:end -->
