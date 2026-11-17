---
name: ue-perf-regression-compare
description: "MUST use when two performance captures (engine CSV Profiler files or Insights exports) are compared for regression on the same pin and scenario. Complements ue-csv-profiler, ue-insights-headless-capture and ue-frame-budget-gates."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-lead, performance-analyst, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 engine trees. No text was copied from unlicensed skill collections. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Complements:** `ue-csv-profiler` and `ue-insights-headless-capture` (how each file was produced); `ue-frame-budget-gates` (absolute budget on one run); `ue-insights-profile` (single-trace analysis).

# Performance regression between two captures

A regression check needs two existing captures, the same engine pin, and the same scenario (map, quality, build type, resolution if known). Compare CSV to CSV, or an Insights export to an Insights export of the same kind. Do not cross-compare a CSV column with an Insights timer unless a written, reviewed mapping already exists; without that mapping the pair is `NOT ASSESSED`.

Read column or timer names from the files. Compute, at minimum, mean and a high percentile (p95 or p99 if the row count supports it) for frame time, and the same aggregates for memory and draw calls when those columns exist in both files. The allowed delta must be written down before the comparison (absolute milliseconds or percent, and which aggregate). If no delta was agreed, do not invent one; report the measured deltas and verdict `NOT ASSESSED - no regression threshold`.

FAIL when an agreed threshold exists and a compared aggregate exceeds it in the worse direction (higher frame time, higher memory, higher draw calls). A missing file, a pin mismatch, a scenario mismatch, or incompatible schemas is `NOT ASSESSED` or FAIL only when the user required a comparison that cannot be performed and treated absence as a broken check; default is `NOT ASSESSED` naming the gap, never PASS.

This skill does not launch a capture. If a capture is missing, send the work to `ue-csv-profiler` or `ue-insights-headless-capture`.

## Inputs and pin notes (2026-11-17)

| Item | 5.7.4 | 5.8.4 |
|---|---|---|
| CSV files produced by `FCsvProfiler` | available as input | available as input |
| `.utrace` / Insights exports | available as input | available as input |
| Automatic schema mapping between CSV and Insights | not available (not sourceable) | not available (not sourceable) |
| Live comparison run | not run | not run |

Column names can differ between pins; always open both headers.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with both file paths, the pin, the scenario, the agreed threshold, and the measured deltas. Anything not compared is `NOT ASSESSED`, never PASS.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when two performance captures are compared for regression (two CSV Profiler files, or two Insights exports) on a stated pin and scenario. Do NOT use it for: taking a first capture (`ue-csv-profiler`, `ue-insights-headless-capture`); judging one run against `project.yaml` budgets (`ue-frame-budget-gates`); writing the broader optimization report (`perf-profile`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the baseline file, the candidate file, the scenario label, the pin each file was captured on, and the agreed regression threshold (metric, aggregate, delta).
3. Confirm both files exist and are non-empty, were captured on the same pin, and describe the same scenario. A pin or scenario mismatch is NOT ASSESSED (name the mismatch), not a computed PASS.
4. Confirm both files are the same kind (two CSVs, or two Insights exports of the same shape). A cross-format compare without a reviewed mapping is NOT ASSESSED.
5. Read headers and compute the agreed aggregates only for columns present in both files. Do not invent a threshold; if none was agreed, report deltas and NOT ASSESSED - no regression threshold.
6. Apply the threshold. A worse-direction breach is FAIL. Otherwise, if every agreed metric was compared, PASS. List metrics that could not be compared as NOT ASSESSED beside the overall verdict.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent a regression threshold or a missing column.
- NEVER compare a 5.7.4 capture to a 5.8.4 capture and call it a same-pin regression.
- NEVER cross-compare CSV and Insights without a reviewed mapping.
- NEVER report PASS when a file is missing or a threshold was breached.
- NEVER pass `-nullrhi` on 5.7.4 if this skill has to request a replacement capture; use `-RenderOffScreen` and hand the run to the capture skill.

### 4. Definition of Done (evidence required)

- Required evidence: both file paths, pin and scenario for each, the agreed threshold, a table of metric, baseline aggregate, candidate aggregate, delta, and pass/fail/not assessed per metric, plus the overall verdict.
- FAIL if an agreed threshold is breached in the worse direction, or if numbers are reported without the source files.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Baseline and candidate files both exist and are the same kind
- [ ] Both captures are on the same pin and the same named scenario
- [ ] Headers were read from the files; no guessed column names
- [ ] The threshold was written down before the deltas were judged, or the verdict is NOT ASSESSED - no regression threshold
- [ ] Metrics missing from one file are listed as NOT ASSESSED, not as zero
- [ ] A threshold breach is FAIL, not "slightly worse but pass"

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Accepts CSV Profiler files and Insights exports produced on 5.7.4. Schema is taken from the file, not assumed from 5.8. A live comparison was not run. |
| 5.8.4 | Accepts CSV Profiler files and Insights exports produced on 5.8.4. Do not assume 5.7 column names. A live comparison was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a candidate captured after an engine or plugin change still has to be 5.7.4 to count as same-pin. Replacement captures must not use `-nullrhi`.
- 5.8.4: 5.8-only Insights or CSV fields cannot be required of a 5.7 baseline. Do not mix pins in one table.
- Both pins: mean without a high percentile can hide hitches. If the row count is too small for p99, say so and use a stated alternative, or mark that aggregate NOT ASSESSED.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the installed 5.7.4 and 5.8.4 trees on 2026-11-17.
- Complementary skills `ue-csv-profiler`, `ue-insights-headless-capture`, `ue-frame-budget-gates`
- `Engine/Source/Runtime/Core/Private/ProfilingDebugging/CsvProfiler.cpp` (capture file identity)
- `Engine/Source/Runtime/Core/Private/ProfilingDebugging/TraceAuxiliary.cpp` (trace file identity)
<!-- skill-contract:end -->
