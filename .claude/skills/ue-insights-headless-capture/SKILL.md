---
name: ue-insights-headless-capture
description: "MUST use when an Unreal Insights .utrace is captured from a command line (headless or -game) with -trace= and -tracefile=. Complements ue-insights-profile, which analyses a trace but does not define this capture command or the 5.7.4 RHI rule."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, engine-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 engine trees. No text was copied from unlicensed skill collections. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Complements:** `ue-insights-profile` (analysis of a supplied or already captured trace, stat triage, budget discussion). This skill is only the capture.

# Headless Unreal Insights capture

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

`FTraceAuxiliary` on both pins parses these command-line arguments (see `Engine/Source/Runtime/Core/Private/ProfilingDebugging/TraceAuxiliary.cpp`):

- `-trace=<channels>` (required for a named channel set)
- `-tracefile=<path>` or the switch `-tracefile` with a default filename
- `-tracefiletrunc`
- `-tracehost=` / `-tracehost`
- `-traceautostart=`
- `-tracesessionguid=`
- `-tracetailmb=`
- `-tracethreadsleeptime=`

Channel names must be confirmed on the installed binary (for example by inspecting `-trace=help` style output or the documented channel list for that pin). A channel that cannot be confirmed is `NOT SOURCEABLE` and must not be added from memory. `TRACE_CPUPROFILER_EVENT_SCOPE` is present on both pins for in-code scopes; adding it is a code change and needs a lock plus review.

Preferred capture is a Development or Test packaged / `-game` process. An editor capture is allowed only when the user asked for editor-time cost, and must still produce a non-empty `.utrace`. PIE numbers are not budget evidence (`ue-insights-profile`, `ue-frame-budget-gates`).

## Identifiers checked in the installed trees (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 | Location |
|---|---|---|---|
| `FTraceAuxiliary`, `-trace=`, `-tracefile=` | available | available | `TraceAuxiliary.cpp` |
| `TRACE_CPUPROFILER_EVENT_SCOPE` | available | available | among others `Engine/Source/Editor/UnrealEd/Private/Cooker/CookProfiling.h` |
| Insights modules / `TraceInsights` | available | available | `Engine/Source/Developer/TraceInsights` |

## Capture command

Resolve the engine root with `python tools/ue_engine_path.py`. For an editor-hosted `-game` capture:

`<engine_root>/Engine/Binaries/Win64/UnrealEditor-Cmd.exe` `"<uproject>"` `<map>` `-game -unattended -nosplash -stdout -UTF8Output -RenderOffScreen -trace=cpu,gpu,frame,log,bookmark -tracefile="<project>/Saved/Profiling/AgentTraces/<name>.utrace"`

Only include a channel from the example list if it was confirmed on this pin. On 5.7.4 NEVER pass `-nullrhi` (the editor can abort with `Null assigned to TNotNull`). Use `-RenderOffScreen` on both pins for windowless runs.

A packaged `<Game>.exe` uses the same `-trace=` / `-tracefile=` pair, resolved against that binary's engine, not a guessed editor path.

The process log or Insights auxiliary log must show that tracing started. After exit, the `.utrace` file must exist and have a size greater than zero. A missing or zero-byte file is FAIL.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence. Anything not run is `NOT ASSESSED`, never PASS. Hand the file to `ue-insights-profile` or `ue-perf-regression-compare`; this skill does not itself score budgets.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an Unreal Insights `.utrace` is captured from a command line, including headless or `-game` runs that pass `-trace=` or `-tracefile=`. Do NOT use it for: analysing a trace already on disk (`ue-insights-profile`); CSV Profiler captures (`ue-csv-profiler`); writing the budget verdict (`ue-frame-budget-gates`); comparing two captures (`ue-perf-regression-compare`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the binary (editor `-game` or packaged exe), the map or scenario, the output `.utrace` path under `Saved/Profiling/`, and the channel list.
3. Confirm every channel on the installed binary for this pin. Drop or mark `NOT SOURCEABLE` any channel that cannot be confirmed. Do not copy a 5.9 channel list. 5.9 features are not available on the pinned engines.
4. Build the command with `-trace=` and `-tracefile=`. Add `-RenderOffScreen` for windowless editor/game runs. NEVER add `-nullrhi` on 5.7.4.
5. Run one scenario per file. After the process exits, check that the `.utrace` exists and its size is greater than zero.
6. Record the exact command, exit code, file path, file size and pin. If a crash occurred, verdict is FAIL (or CRASH if that word is used in the report) and the file is still kept if it exists.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent Insights channel names; unconfirmed channels are `NOT SOURCEABLE`.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `.utrace` is missing or has size zero.
- NEVER treat a PIE session as a budget-grade capture.
- NEVER commit `.utrace` files to git (`Saved/` stays ignored).

### 4. Definition of Done (evidence required)

- Required evidence: the exact capture command, exit code, pin, the `.utrace` path, and its size in bytes (must be greater than zero).
- FAIL if the file is missing, if its size is zero, if an unconfirmed channel was used, if `-nullrhi` was passed on 5.7.4, or if the process crashed before a file was written.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Engine root came from `python tools/ue_engine_path.py`, not a hardcoded path
- [ ] Every `-trace=` channel was confirmed on this pin
- [ ] `-tracefile=` points at `Saved/Profiling/` (or the packaged-game equivalent) and is not in source control
- [ ] 5.7.4 runs used `-RenderOffScreen` and not `-nullrhi`
- [ ] The `.utrace` exists and is larger than zero bytes
- [ ] One scenario was reproduced per file

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `-trace=`, `-tracefile=`, `-tracefiletrunc`, `-tracehost`, `-traceautostart=`, `-tracesessionguid=`, `-tracetailmb=`, `-tracethreadsleeptime=` parsed in `TraceAuxiliary.cpp`. `TRACE_CPUPROFILER_EVENT_SCOPE` present. Windowless editor runs must use `-RenderOffScreen`, not `-nullrhi`. A live capture was not run. |
| 5.8.4 | The same `FTraceAuxiliary` switches are present (plus TLS/secure path arguments not used by this skill). A live capture was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort the editor with `Null assigned to TNotNull`, which produces no usable trace. Empty `-tracefile=` logs a warning and falls back to a default filename; always pass an explicit path.
- 5.8.4: do not take new 5.9 Insights options from later documentation. Confirm channels on this binary. The same empty `-tracefile=` warning applies. 5.9 features are not available on the pinned engines.
- Both pins: `-tracefile` without `=` is a different switch (default filename) than `-tracefile=`. Use the explicit form. `-tracehost` sends to a server instead of a file; do not mix that into a file-capture command by accident.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the installed 5.7.4 and 5.8.4 trees on 2026-11-17.
- `Engine/Source/Runtime/Core/Private/ProfilingDebugging/TraceAuxiliary.cpp` on both pins
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-command-line-arguments-reference?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-command-line-arguments-reference?application_version=5.8
<!-- skill-contract:end -->
