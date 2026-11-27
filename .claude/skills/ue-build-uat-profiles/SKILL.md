---
name: ue-build-uat-profiles
description: "MUST use when an official UAT BuildCookRun flag profile must be chosen or proven with a CCGS_BUILD UATPROFILES line. Complements ue-build-package; do not redo Live Coding or the generic compile step."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [release-manager, devops-engineer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Release / build (official RunUAT BuildCookRun flags as registered in ProjectParams.cs and Program.cs). Complements `ue-build-package` (one default Win64 package command, Live Coding, UBT compile) and `ue-platform-targets` (platform SDKs / AutoSDK).

# UAT BuildCookRun official flag profiles

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

`ue-build-package` already gives one default `RunUAT.bat BuildCookRun` line. This skill selects and proves an official flag profile (Development vs Shipping, cook/stage/pak/IoStore combinations) using the spellings registered in UAT source.

Global flags (exact case, both pins, `Program.cs` / `Automation.cs`): `-UTF8Output`, `-NoP4`, and BuildCookRun `-unattended`. Do not invent a lowercase `-utf8output` or `-noP4` as a different flag. `-NoP4` is the registered global switch (`AutomationToolCommandLine.IsSetGlobal("-NoP4")`).

BuildCookRun flags registered on both pins (`ProjectParams.cs`): `-project`, `-platform`, `-clientconfig`, `-serverconfig`, `-build`, `-cook`, `-stage`, `-pak`, `-iostore`, `-archive`, `-archivedirectory`, `-skipcook`, `-skippak`, `-skipiostore`, `-skipstage`, `-skippackage`, `-compressed`, `-ForceUncompressed`, `-distribution`, `-nodebuginfo`, `-crashreporter`, `-ubtargs`, `-map`, `-ddc`.

A live BuildCookRun was not executed in this staging pass; confirm the flags against the installed UAT `-help` / source on the active pin before requiring them. On 5.7.4, if an editor or cooker host is launched from this workflow, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_BUILD UATPROFILES pin=<5.7.4|5.8.4> platform=<name> clientconfig=<Development|Shipping|Test|DebugGame|Debug> pak=<0|1> iostore=<0|1> cook=<0|1>`

FAIL if the line is missing, if a required flag in the profile was omitted, or if a flag was invented or misspelt relative to the registration above.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, compose a BuildCookRun profile for project <UPROJECT> platform <PLATFORM> clientconfig <Development|Shipping> with -cook -stage -pak -iostore -archive -UTF8Output -unattended. Use -NoP4 when Perforce must stay off. Launch any editor/cooker host on 5.7.4 with -RenderOffScreen (never -nullrhi). Emit CCGS_BUILD UATPROFILES and FAIL if a required flag is missing or misspelt.`
2. `Leave UBT compile and Live Coding to ue-build-package. Leave BuildGraph -Script to ue-build-buildgraph.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an official UAT BuildCookRun flag profile must be chosen or proven with `CCGS_BUILD UATPROFILES`. Do NOT use it for: the generic compile / Live Coding / single default package command (`ue-build-package`), platform SDK install (`ue-platform-targets`), or BuildGraph scripts (`ue-build-buildgraph`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the active pin, the `.uproject` path, the platform, the intended `-clientconfig`, and whether cook/stage/pak/IoStore/archive are required.
3. Confirm those identifiers on this pin in `ProjectParams.cs` / `Program.cs`. Quote `-UTF8Output` and `-NoP4` with that exact case. Do not invent `-noP4` as a separate flag.
4. After a lock and "May I write this to [paths]?", run or record the BuildCookRun profile only on approved paths. On 5.7.4 pass `-RenderOffScreen` to an editor/cooker host and never `-nullrhi`.
5. Capture `CCGS_BUILD UATPROFILES`. FAIL if a required profile flag was omitted or invented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `-utf8output` or `-noP4` as distinct flags; the registered global names are `-UTF8Output` and `-NoP4`.
- NEVER treat this skill as a replacement for `ue-build-package` compile or Live Coding steps.
- NEVER put secrets, signing keys or credential paths in example command lines.

### 4. Definition of Done (evidence required)

- Required evidence: the exact BuildCookRun command (flags as registered), UAT exit code or log path, and a `CCGS_BUILD UATPROFILES pin=... platform=... clientconfig=... pak=<0|1> iostore=<0|1> cook=<0|1>` line.
- FAIL if the line is missing, a required profile flag was omitted, or a flag was invented or misspelt.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Flags match the registered spellings (`-UTF8Output`, `-NoP4`, `-iostore`, `-clientconfig`)
- [ ] `ue-build-package` compile / Live Coding was not re-specified as this skill's job
- [ ] No secrets or key files appear in examples
- [ ] On 5.7.4 an editor/cooker host used `-RenderOffScreen`, never `-nullrhi`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `BuildCookRun` and the flags named above are present. A live BuildCookRun was not executed in this staging pass. |
| 5.8.4 | The same core flags are present. Do not require 5.8-only UAT flags from other skills (`-RunChunkAssigner`, `-ZenHost`, `-ZenPort`, `-OplogId`) here. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: quote global flags as `-UTF8Output` and `-NoP4` (exact case from `IsSetGlobal`).
- Do not copy a lowercase typo from an older package command as if it were a second official name.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Programs/AutomationTool/AutomationUtils/ProjectParams.cs`
- `Engine/Source/Programs/AutomationTool/Program.cs` (`-UTF8Output`)
- `Engine/Source/Programs/AutomationTool/AutomationUtils/Automation.cs` (`-NoP4`)
- `Engine/Build/BatchFiles/RunUAT.bat`
<!-- skill-contract:end -->
