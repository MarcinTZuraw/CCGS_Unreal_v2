---
name: ue-csv-profiler
description: "MUST use when a session is recorded with the engine CSV Profiler (console command CsvProfile, -csvCaptureFrames, -csvGpuStats, -ExitAfterCsvProfiling). Complements ue-insights-profile, which does not document these engine switches."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, performance-analyst, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 engine trees. No text was copied from unlicensed skill collections. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Complements:** `ue-insights-profile` (optional supplied CSV via `tools/perf_csv_check.py`, not this profiler); `ue-insights-headless-capture` (`.utrace`); `ue-frame-budget-gates` (budget verdict on measured rows).

# Engine CSV Profiler

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

`FCsvProfiler` lives in `Engine/Source/Runtime/Core/Private/ProfilingDebugging/CsvProfiler.cpp` on both pins. The console command registered there is `CsvProfile` (not a different spelling). Its argument handler accepts:

- `START` — `BeginCapture(-1, ...)`
- `STOP` — `EndCapture()`
- `STARTFILE=<filename>` — sets the output file name
- `EXITONCOMPLETION` — sets `GCsvExitOnCompletion`
- `FRAMES=<n>` — `BeginCapture(n, ...)`
- `REPEAT=<n>` — sets `GCsvRepeatCount`

Command-line switches parsed in the same file on both pins include: `-csvCaptureFrames=<n>`, `-csvGpuStats`, `-csvCategories=`, `-csvMetadata=`, `-csvStatCounts`, `-csvCompression=`, `-csvStartOnEvent=`, `-csvStopOnEvent=`, `-csvCaptureOnEventFrameCount=`, `-csvRepeat=`, `-csvExecCmds=`, `-csvEventExecCmds=`, and `-ExitAfterCsvProfiling` (also the cvar path `CsvProfiler.ExitAfterCsvProfiling`). Successful captures log `Capture started. CSV ID: %s` and `Capture Ended. Writing CSV to file : %s`.

The exact tokens `-csvexit` and `-csvProfiling` were not found in the 5.7.4 or 5.8.4 `CsvProfiler` sources searched on 2026-11-17. NEVER use those spellings. Use `CsvProfile EXITONCOMPLETION` and/or `-ExitAfterCsvProfiling`, and `-csvCaptureFrames=` or `CsvProfile FRAMES=`, instead.

## Identifiers checked in the installed trees (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 | Location |
|---|---|---|---|
| `FCsvProfiler`, `CSV_CUSTOM_STAT` | available | available | `CsvProfiler.cpp` / `CsvProfiler.h` |
| Console command `CsvProfile` | available | available | `FAutoConsoleCommand` in `CsvProfiler.cpp` |
| `-csvCaptureFrames=`, `-csvGpuStats`, `-ExitAfterCsvProfiling` | available | available | same |
| `-csvexit`, `-csvProfiling` | not found | not found | not present in the searched sources |
| `csvGpuStats` token | available | available | `FParse::Param(..., TEXT("csvGpuStats"))` |

## Capture command

Resolve the engine root with `python tools/ue_engine_path.py`. Example packaged or `-game` capture that records a fixed frame count and then exits:

`<engine_root>/Engine/Binaries/Win64/UnrealEditor-Cmd.exe` `"<uproject>"` `<map>` `-game -unattended -nosplash -stdout -UTF8Output -RenderOffScreen -csvCaptureFrames=300 -csvGpuStats -ExitAfterCsvProfiling`

Or, via exec: `-ExecCmds="CsvProfile STARTFILE=Saved/Profiling/AgentCsv/capture.csv; CsvProfile FRAMES=300; CsvProfile EXITONCOMPLETION"`. Prefer the command-line frame count when the process must exit on its own.

On 5.7.4 NEVER pass `-nullrhi`. After exit, find the file named in `Capture Ended. Writing CSV to file :`. A missing file, or a file with no frame rows, is FAIL.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence. Anything not run is `NOT ASSESSED`, never PASS. Budget comparison is `ue-frame-budget-gates`.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a session is recorded with the engine CSV Profiler: console command `CsvProfile`, or the command-line switches `-csvCaptureFrames`, `-csvGpuStats` or `-ExitAfterCsvProfiling`. Do NOT use it for: Unreal Insights `.utrace` (`ue-insights-headless-capture`); the `tools/perf_csv_check.py` path in `ue-insights-profile`; scoring budgets (`ue-frame-budget-gates`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the binary, the map or scenario, the frame count, whether GPU stats are required, and the intended output directory.
3. Build a command using only switches found in `CsvProfiler.cpp` on this pin. Use `CsvProfile START` / `STOP` / `FRAMES=` / `STARTFILE=` / `EXITONCOMPLETION` and/or `-csvCaptureFrames=`, `-csvGpuStats`, `-ExitAfterCsvProfiling`.
4. NEVER add `-csvexit` or `-csvProfiling`; those spellings were not found on either pin. NEVER add `-nullrhi` on 5.7.4.
5. Run the command. In `Saved/Logs` find `Capture started. CSV ID:` and `Capture Ended. Writing CSV to file :`. Copy the written path and confirm the file exists and contains frame rows.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use the spellings `-csvexit` or `-csvProfiling`; they were not found in the 5.7.4 or 5.8.4 sources searched for this skill.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the log lacks `Capture Ended. Writing CSV to file :` or the named file is missing or has no frame rows.
- NEVER treat this output as a budget verdict; hand measurements to `ue-frame-budget-gates`.

### 4. Definition of Done (evidence required)

- Required evidence: the exact command, exit code, pin, the log lines `Capture started. CSV ID:` and `Capture Ended. Writing CSV to file :`, and the CSV path with a non-zero frame-row count.
- FAIL if either log line is missing, if the file is missing, if it has no frame rows, if a forbidden spelling was used, or if the process crashed before the file was written.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] The console command used was `CsvProfile` with `START`, `STOP`, `FRAMES=`, `STARTFILE=` or `EXITONCOMPLETION`
- [ ] Command-line capture used `-csvCaptureFrames=` and, when a self-exit was required, `-ExitAfterCsvProfiling`
- [ ] `-csvGpuStats` was added only when GPU columns were requested
- [ ] Forbidden spellings `-csvexit` and `-csvProfiling` were not used
- [ ] 5.7.4 runs used `-RenderOffScreen` and not `-nullrhi`
- [ ] The written CSV exists and has frame rows, as named in the log

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `CsvProfile` command and the switches listed above are present in `CsvProfiler.cpp`. `-csvexit` and `-csvProfiling` were not found. A live capture was not run. |
| 5.8.4 | The same command and switches are present. The 5.8 file also mentions `-ReplicationCSVCaptureFrames` in a help string; that switch is not part of this skill unless separately confirmed. A live capture was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort the editor, which yields no CSV. `STARTFILE=` only sets the filename; it does not start a capture by itself (`FRAMES=` or `START` is still required).
- 5.8.4: same `STARTFILE=` pitfall. Do not take later-documentation spellings such as `-csvexit` from memory; this tree uses `-ExitAfterCsvProfiling`.
- Both pins: `CsvProfile` argument comparison is against `TEXT("START")` / `TEXT("STOP")` (uppercase in source). Prefer those tokens. `-csvCaptureFrames=` begins a capture of N frames; combining it with a manual `STOP` is unnecessary if N is known.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the installed 5.7.4 and 5.8.4 trees on 2026-11-17.
- `Engine/Source/Runtime/Core/Private/ProfilingDebugging/CsvProfiler.cpp` on both pins
- `Engine/Source/Runtime/Core/Public/ProfilingDebugging/CsvProfiler.h` on both pins
<!-- skill-contract:end -->
