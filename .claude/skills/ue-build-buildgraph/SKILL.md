---
name: ue-build-buildgraph
description: "MUST use when an official UAT BuildGraph script must be listed, exported or run with a CCGS_BUILD BUILDGRAPH line (-Script is required). Complements ue-build-uat-profiles; do not invent a Horde server."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [devops-engineer, release-manager, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** DevOps / build (AutomationTool BuildGraph command and ParamHelp flags). Complements `ue-build-uat-profiles` (BuildCookRun profiles) and `ue-build-ci-headless` (CI unattended packaging).

# Official UAT BuildGraph scripts

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

BuildGraph lives in official UAT (`Engine/Source/Programs/AutomationTool/BuildGraph`, plus `EpicGames.BuildGraph`). Invoke it as `RunUAT.bat BuildGraph`. The script path is required: `-Script=<FileName>` (`ParamHelp`, `Required = true`) on both pins.

Official flags on both pins (exact `ParamHelp` names): `-Target=<Name>`, `-Set:<Property>=<Value>` (append; flag is `-Set:`), `-ListOnly`, `-ShowDiagnostics`, `-ShowDeps`, `-Resume`, `-CleanNode=<Name>[+<Name>...]`, `-Preprocess=<FileName>`, `-Export=<FileName>`, `-HordeExport=<FileName>`, `-SingleNode=<Name>`, `-SharedStorageDir=<DirName>`, `-WriteToSharedStorage`, `-Schema` / `-Schema=<FileName>`, `-ImportSchema=<FileName>`, `-PublicTasksOnly`, `-Trigger=<Name>`, `-SkipTrigger=`, `-SkipTriggers`, `-TokenSignature=<Name>`, `-SkipTargetsWithoutTokens`, `-Branch=<Value>`.

`-Clean` is **present and marked Deprecated** on both pins (`Deprecated = true`). Do not describe it as absent; prefer `-CleanNode=` for new scripts and treat `-Clean` as deprecated if it appears.

`-IgnoreOptionalNodeFailures` is registered on 5.8.4 only. Do not require it on 5.7.4.

`-HordeExport` writes a JSON graph for Horde. That flag does not mean a Horde server or dashboard is in the official launcher trees (those trees ship only `.tps` stubs under `Engine/Source/Programs/Horde` plus the `EpicGames.Horde` client types). Do not invent a Horde server install.

`Engine/Build/Graph` and `InstalledEngineBuild.xml` are not present in these official launcher trees. Do not require those files; a project can still supply its own script to `-Script=`. `-Schema` can emit the valid-document schema including known tasks.

On 5.7.4, if an editor host is launched, use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_BUILD BUILDGRAPH pin=<5.7.4|5.8.4> script=<path> listonly=<0|1> target=<name|-> export=<0|1>`

FAIL if the line is missing, if `-Script` was omitted, if `-IgnoreOptionalNodeFailures` was required on 5.7.4, if `-Clean` was described as absent, or if a Horde server was invented.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run RunUAT BuildGraph -Script=<GRAPH_XML> with -ListOnly first, then -Target=<NODE> if the graph is accepted. Do not use deprecated -Clean; use -CleanNode if a clean is required. Do not invent a Horde server from -HordeExport. Emit CCGS_BUILD BUILDGRAPH and FAIL if -Script is missing.`
2. `Leave BuildCookRun profiles to ue-build-uat-profiles. Leave UBA executor switches to ue-build-uba.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an official UAT BuildGraph script must be listed, exported or run with `CCGS_BUILD BUILDGRAPH`. Do NOT use it for: BuildCookRun profiles (`ue-build-uat-profiles`), inventing a Horde server from `-HordeExport`, or Unreal Game Sync (the classic UGS client is not in these official launcher trees).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `-Script` path, optional `-Target` / `-ListOnly` / `-Export` / `-HordeExport`, and whether a clean of specific nodes is required.
3. Confirm those ParamHelp names on this pin. `-Script` is required. `-Clean` is deprecated, not absent. Do not require `-IgnoreOptionalNodeFailures` on 5.7.4. Do not invent a Horde server.
4. After a lock and "May I write this to [paths]?", run BuildGraph only on approved script and output paths. On 5.7.4 pass `-RenderOffScreen` to an editor host and never `-nullrhi`.
5. Capture `CCGS_BUILD BUILDGRAPH`. FAIL if `-Script` is missing or a pin-only / invented server requirement was applied.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER omit `-Script`; it is required on both pins.
- NEVER describe `-Clean` as absent; it is present and Deprecated.
- NEVER invent a Horde server or dashboard install from the presence of `-HordeExport` or `.tps` stubs.
- NEVER require `-IgnoreOptionalNodeFailures` on 5.7.4 (5.8-only).

### 4. Definition of Done (evidence required)

- Required evidence: the BuildGraph command (`-Script` and other flags as registered), list/export output or log path, and a `CCGS_BUILD BUILDGRAPH pin=... script=... listonly=<0|1> target=... export=<0|1>` line.
- FAIL if the line is missing, `-Script` was omitted, `-Clean` was called absent, `-IgnoreOptionalNodeFailures` was required on 5.7.4, or a Horde server was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `-Script` was supplied
- [ ] `-Clean` was treated as deprecated, not absent
- [ ] 5.8-only `-IgnoreOptionalNodeFailures` was not required on 5.7.4
- [ ] No Horde server or classic UGS client was invented

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | BuildGraph command and the flags listed above (except `-IgnoreOptionalNodeFailures`) are present. `Engine/Build/Graph` and `InstalledEngineBuild.xml` are not in this launcher tree. A live graph run was not executed in this staging pass. |
| 5.8.4 | The same command is present, plus `-IgnoreOptionalNodeFailures` (do not require it on 5.7.4). Horde server/dashboard source is still not in this launcher tree. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the identifiers named in this skill are present on both pins unless a bullet below marks one pin only.

- Both pins: `-Clean` is Deprecated=true; use `-CleanNode=` rather than calling `-Clean` missing.
- `-HordeExport` is a JSON export only. Official launcher trees do not include a Horde server.
- Do not require `InstalledEngineBuild.xml` from `Engine/Build/Graph` (that folder is not in these trees).

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Programs/AutomationTool/BuildGraph/BuildGraph.cs` (`ParamHelp`)
- `Engine/Source/Programs/Shared/EpicGames.BuildGraph`
- `Engine/Source/Programs/Horde` (`.tps` stubs only in these trees)
<!-- skill-contract:end -->
