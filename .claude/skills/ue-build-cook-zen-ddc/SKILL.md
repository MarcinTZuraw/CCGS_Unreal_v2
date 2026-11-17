---
name: ue-build-cook-zen-ddc
description: "MUST use when iterative/incremental cook, Zen store or DDC graph must be proven with a CCGS_BUILD COOKZENDDC line (-iterate / -cookincremental / -zenstore / -ddc, Zen.AutoLaunch ini). Complements ue-build-package."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [devops-engineer, release-manager, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** DevOps / build (official cook iteration flags, Zen store, DDC graph). Complements `ue-build-package` (mentions incremental cook with Zen at a high level) and `ue-build-uat-profiles`.

# Iterative cook, Zen store and DDC

`ue-build-package` mentions incremental cook with Zen. This skill proves the official iteration, Zen and DDC switches with owning names and pin differences.

Cook iteration (exact UAT parse names in `ProjectParams.cs`):

- Both pins accept `-iterate` and `-cookincremental`. `-iterativecooking` is also parsed on both pins (it is not absent on 5.8.4).
- 5.7.4: `-iterativecooking` or `-iterate` sets the `IterativeCooking` property; `-cookincremental` (or a `-snapshot`) sets the separate `IncrementalCook` property.
- 5.8.4: those three flag names all set `IncrementalCook` (the separate `IterativeCooking` property was folded in). Do not require the 5.7 `IterativeCooking` property name on 5.8.4, and do not describe `-iterativecooking` as absent on 5.8.4.
- `-IterateSharedCookedBuild` / `-iteratesharedcookedbuild` is present on both pins for a shared cooked build.

Zen store (both pins):

- UAT flag `-zenstore` saves cooked output to the Zen storage server.
- `-NoZenAutoLaunch` is registered both as a switch and as `-NoZenAutoLaunch=<host>` (a bare switch is filled with `127.0.0.1` and passed through as a cooker option). The engine also accepts `FParse::Param(..., TEXT("NoZenAutoLaunch"))` and `FParse::Value(..., TEXT("-NoZenAutoLaunch="), Host)` in `ZenServerInterface.cpp`.
- `Zen.AutoLaunch` is an **ini section**, not a CVar. Keys read from that section include `ExtraArgs`, `DesiredPort`, `Plugins`, `ShowConsole`, `LimitProcessLifetime`, `InstallMode`, and on 5.7.4 only `AllowRemoteNetworkService` (no longer read by `ZenServerInterface.cpp` on 5.8.4). Do not quote `Zen.AutoLaunch` as a console variable. The public header is `Engine/Source/Developer/Zen/Public/Experimental/ZenServerInterface.h` (Experimental path).
- 5.8-only UAT values such as `-ZenHost`, `-ZenPort`, `-OplogId` must not be required on 5.7.4.

DDC: UAT `-ddc` sets `DDCGraph` (`ParseParamValue(..., "ddc")`) on both pins. Do not invent a `r.DDC` enable CVar here unless it is sourced on the pin.

On 5.7.4 use `-RenderOffScreen` for an editor/cooker host, never `-nullrhi`.

Proof line:

`CCGS_BUILD COOKZENDDC pin=<5.7.4|5.8.4> iterate=<0|1> cookincremental=<0|1> zenstore=<0|1> ddc=<graph|->`

FAIL if the line is missing, if `-iterativecooking` was called absent on 5.8.4, if `Zen.AutoLaunch` was quoted as a CVar, or if 5.8-only Zen host flags were required on 5.7.4.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable official iterative or incremental cook for <UPROJECT> using -iterate and/or -cookincremental as valid on this pin, plus -zenstore if Zen store is required. Quote Zen.AutoLaunch as an ini section, not a CVar. Launch any editor/cooker host on 5.7.4 with -RenderOffScreen. Emit CCGS_BUILD COOKZENDDC and FAIL if a pin-only flag is required on the wrong pin.`
2. `Leave IoStore container and chunk IDs to ue-build-iostore-chunks. Leave the default package command to ue-build-package.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when iterative/incremental cook, Zen store or the UAT DDC graph must be proven with `CCGS_BUILD COOKZENDDC`. Do NOT use it for: the default package command (`ue-build-package`), IoStore/chunk layout (`ue-build-iostore-chunks`), or inventing `Zen.AutoLaunch` as a CVar.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether iteration or incremental cook is required, whether `-zenstore` must be on, any `-NoZenAutoLaunch` host, and the optional `-ddc` graph name.
3. Confirm those flags and the `Zen.AutoLaunch` ini section on this pin. Treat `-iterativecooking` as still parsed on 5.8.4; do not require the 5.7 `IterativeCooking` property on 5.8.4. Do not require `-ZenHost` / `-ZenPort` / `-OplogId` on 5.7.4.
4. After a lock and "May I write this to [paths]?", apply only approved ini/command changes. On 5.7.4 pass `-RenderOffScreen` to an editor/cooker host and never `-nullrhi`.
5. Capture `CCGS_BUILD COOKZENDDC`. FAIL if `Zen.AutoLaunch` was treated as a CVar or a pin-only flag was required on the wrong pin.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER quote `Zen.AutoLaunch` as a CVar; it is an ini section.
- NEVER describe `-iterativecooking` as absent on 5.8.4; it is still parsed into `IncrementalCook`.
- NEVER require 5.8-only `-ZenHost`, `-ZenPort` or `-OplogId` on 5.7.4.

### 4. Definition of Done (evidence required)

- Required evidence: the cook command and/or `Zen.AutoLaunch` ini keys used, the `-ddc` graph if any, and a `CCGS_BUILD COOKZENDDC pin=... iterate=<0|1> cookincremental=<0|1> zenstore=<0|1> ddc=...` line.
- FAIL if the line is missing, `-iterativecooking` was called absent on 5.8.4, `Zen.AutoLaunch` was quoted as a CVar, or a 5.8-only Zen flag was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Iteration flags use the pin's owning property (`IterativeCooking` vs `IncrementalCook`)
- [ ] `Zen.AutoLaunch` was treated as an ini section
- [ ] `-NoZenAutoLaunch` spelling matches source (switch or `=<host>`)
- [ ] 5.8-only Zen host flags were not required on 5.7.4

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `-iterate` / `-iterativecooking` set `IterativeCooking`; `-cookincremental` sets `IncrementalCook`. `-zenstore`, `-NoZenAutoLaunch`, `-ddc` and the `Zen.AutoLaunch` ini section are present. |
| 5.8.4 | `-iterativecooking`, `-iterate` and `-cookincremental` all set `IncrementalCook`. Additional UAT values such as `-ZenHost` / `-ZenPort` / `-OplogId` exist and must not be required on 5.7.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the identifiers named in this skill are present on both pins unless a bullet below marks one pin only.

- Do not invent `r.Lumen`-style CVar names for Zen; quote UAT flags and the `Zen.AutoLaunch` ini section.
- A bare `-NoZenAutoLaunch` is filled with `127.0.0.1` in UAT and forwarded to the cooker.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Programs/AutomationTool/AutomationUtils/ProjectParams.cs`
- `Engine/Source/Developer/Zen/Private/ZenServerInterface.cpp` (section `Zen.AutoLaunch`)
- `Engine/Source/Developer/Zen/Public/Experimental/ZenServerInterface.h`
<!-- skill-contract:end -->
