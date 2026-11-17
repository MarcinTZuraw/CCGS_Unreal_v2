---
name: ue-build-uba
description: "MUST use when UnrealBuildAccelerator must be enabled or proven with a CCGS_BUILD UBA line (-UBA / -NoUBA, bAllowUBAExecutor). Horde server and classic UGS are not in these official launcher trees."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [devops-engineer, engine-programmer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** DevOps / compile (official UBT UnrealBuildAccelerator switches). Complements `ue-cpp-module-build-system` (Build.cs / Target.cs) and `ue-build-buildgraph` (farm graphs). VS Code compile tasks stay in work-branch `vsc-ue-project-files`.

# UnrealBuildAccelerator (UBA)

UnrealBuildAccelerator source and `Engine/Binaries/Win64/UnrealBuildAccelerator` are present in both official trees.

UBT (`BuildConfiguration.cs`, both pins, exact `CommandLine` attributes):

- `-UBA` sets `bAllowUBAExecutor` to true
- `-NoUBA` sets `bAllowUBAExecutor` to false
- The owning property is `BuildConfiguration.bAllowUBAExecutor` (default true)

`bAllowUBALocalExecutor` is **present and obsolete** (5.7: "Replace with bAllowUBAExecutor"; 5.8: "Deprecated in UE5.8"). Do not describe it as absent; do not use it as the current property name.

5.8-only in these trees (do not require on 5.7.4): `Engine/Source/Programs/UnrealBuildAccelerator/Ninja`, `DetoursStatic`, and `Engine/Programs/UbaVisualizer`.

Horde: official launcher trees contain only `.tps` stubs under `Engine/Source/Programs/Horde` plus `EpicGames.Horde` client types and BuildGraph `-HordeExport`. They do **not** contain a Horde server or dashboard implementation. Do not invent Horde CI cluster setup.

Unreal Game Sync: these trees have `Engine/Programs/SlateUGS/SlateUGS.uproject` (no accompanying source here) and `EpicGames.Horde/Ugs/UgsMessages.cs`. The classic UGS desktop client is not in these official launcher trees — do not invent it, and do not describe those stubs as a full UGS product skill.

On 5.7.4, if an editor host is launched, use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_BUILD UBA pin=<5.7.4|5.8.4> uba=<0|1> allow_executor=<0|1>`

FAIL if the line is missing, if `bAllowUBALocalExecutor` was used as the current name, if a Horde server or classic UGS client was required, or if 5.8-only UBA Ninja/Visualizer was required on 5.7.4.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, compile <TARGET> with official UBA switches -UBA or -NoUBA and record BuildConfiguration.bAllowUBAExecutor. Do not use obsolete bAllowUBALocalExecutor as the current name. Do not invent a Horde server or classic UGS client. Emit CCGS_BUILD UBA and FAIL if a missing product was required.`
2. `Leave BuildGraph -Script to ue-build-buildgraph. Leave VS Code task generation to vsc-ue-project-files.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UnrealBuildAccelerator must be enabled or proven with `CCGS_BUILD UBA`. Do NOT use it for: inventing a Horde server, inventing classic Unreal Game Sync, or VS Code task wiring (`vsc-ue-project-files`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether UBA must be on or off, the UBT command line, and whether any 5.8-only visualizer/Ninja pieces were requested.
3. Confirm `-UBA` / `-NoUBA` and `BuildConfiguration.bAllowUBAExecutor` on this pin. Treat `bAllowUBALocalExecutor` as obsolete, not absent. Do not require 5.8-only Ninja/UbaVisualizer on 5.7.4. Do not invent Horde server or classic UGS.
4. After a lock and "May I write this to [paths]?", apply only approved UBT flags. On 5.7.4 pass `-RenderOffScreen` to an editor host and never `-nullrhi`.
5. Capture `CCGS_BUILD UBA`. FAIL if an obsolete property was used as current, or a missing server product was required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER use `bAllowUBALocalExecutor` as the current property name; it is obsolete in favour of `bAllowUBAExecutor`.
- NEVER invent a Horde server or dashboard from `.tps` stubs or `-HordeExport`.
- NEVER invent a classic Unreal Game Sync client; it is not in these official launcher trees.
- NEVER require 5.8-only UBA Ninja or UbaVisualizer on 5.7.4.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT command (`-UBA` or `-NoUBA`), the `bAllowUBAExecutor` value, and a `CCGS_BUILD UBA pin=... uba=<0|1> allow_executor=<0|1>` line.
- FAIL if the line is missing, `bAllowUBALocalExecutor` was used as the current name, a Horde server or classic UGS client was required, or 5.8-only UBA pieces were required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `-UBA` / `-NoUBA` quoted as registered
- [ ] Owning property is `bAllowUBAExecutor`
- [ ] Obsolete `bAllowUBALocalExecutor` was not called absent and was not used as current
- [ ] Horde server and classic UGS were not invented

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `-UBA`, `-NoUBA` and `bAllowUBAExecutor` are present. UBA Ninja and UbaVisualizer are not a 5.7 requirement. Horde server and classic UGS client are not in this launcher tree. |
| 5.8.4 | The same UBT switches are present. Ninja / UbaVisualizer / DetoursStatic exist here and must not be required on 5.7.4. Horde server and classic UGS remain absent from this launcher tree. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the identifiers named in this skill are present on both pins unless a bullet below marks one pin only.

- Obsolete is not absent: keep `bAllowUBALocalExecutor` labelled deprecated.
- `-HordeExport` on BuildGraph does not ship a Horde server in these trees.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Programs/UnrealBuildTool/Configuration/BuildConfiguration.cs`
- `Engine/Source/Programs/UnrealBuildAccelerator`
- `Engine/Binaries/Win64/UnrealBuildAccelerator`
<!-- skill-contract:end -->
