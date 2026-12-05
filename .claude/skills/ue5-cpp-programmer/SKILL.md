---
name: ue5-cpp-programmer
description: "Repeatable Unreal C++ procedure (UE5_CPP_PROGRAMMER) plus C++ technique: UCLASS/UPROPERTY, Gameplay Framework, GC-safe pointers, Build.cs, builds, automation tests. Use when writing, reviewing or compiling UE C++. Replaces ue-cpp-gameplay."
license: MIT
compatibility: Claude Code project skill. Scripts need Python 3.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/ue5-cpp-programmer/scripts/pin.py)
  - Bash(python3 .claude/skills/ue5-cpp-programmer/scripts/pin.py *)
  - Bash(python tools/team.py *)
  - Bash(python3 tools/team.py *)
  - Bash(python tools/locks.py *)
  - Bash(python3 tools/locks.py *)
metadata:
  package: UE5_CPP_PROGRAMMER
owners: [lead-programmer, gameplay-programmer, engine-programmer, unreal-specialist]
aliases: [ue-cpp-gameplay]
source: CCGS_Unreal_v2
---

# UE5_CPP_PROGRAMMER

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Procedure package. It loads when working in C++. It is not a new mechanic and it does not change the engine pin.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Programming with C++" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.7)). Toolchain VS 2022 v17.14+ (MSVC 14.44). 27 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` (example/project names or absent on this pin) - never use them as engine API here. |
| UE 5.8.4 | Epic page "Programming with C++" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.8)). Toolchain per 5.8 release notes: VS 2026 / MSVC 14.50 recommended, minimum MSVC 14.38. 27 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); not found there: `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` (example/project names or absent on this pin) - never use them as engine API here. |

## Procedure

1. Run `scripts/pin.py`. The approved pins are Unreal Engine 5.7.4 and Unreal Engine 5.8.4, and `project.yaml` picks one line ("5.7" or "5.8"). Any other result: stop. UE 5.7.4 and `EngineVersion` 5.7.0 in the UnrealClaude plugin are open gaps, not the pin.
2. Read `PROJECT_TRUTH.md` and run `python tools/team.py truth check`. A mismatched hash means the file is not the approved state.
3. Read the document that already describes this behavior. A missing description is a gap (`python tools/team.py gap add` or `gap propose`), not a new class.
4. Lock the file before editing: `python tools/locks.py acquire`.
5. Do not edit `design/narrative/`. That write is a refusal. The gap goes to `narrative-director`. Details: [references/boundary.md](references/boundary.md), only when the write would touch a document or the plot.
6. Take naming and module conventions from the existing skills `ue-cpp-conventions` and [references/cpp-gameplay-guide.md](references/cpp-gameplay-guide.md). Do not invent a type that is not in the source.
7. A compile through UnrealClaude waits for the user's consent. Auto-approve stays off.
8. Show the diff and wait for consent before you write `Source/` or `src/`.

## What this package does not do

It does not create game files, meshes, animations, or a pin. It does not close a gap without `--source`.

## Merged knowledge (2026-11-16)

`ue-cpp-gameplay` is merged into this package and remains an alias of `ue5-cpp-programmer` (catalog `aliases`). For UE C++ technique (UCLASS/UPROPERTY reflection, Gameplay Framework, GC-safe pointers, Build.cs, command-line builds, Live Coding, C++ automation tests) read [references/cpp-gameplay-guide.md](references/cpp-gameplay-guide.md) and [references/components-and-gc.md](references/components-and-gc.md) (adapted from awesome-gamedev-agent-skills `unreal-cpp-gameplay`, Apache-2.0; notice in the file header and `docs/third-party-licenses/`). The procedure above still runs first.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UE C++ gameplay code (reflection, framework classes, GC-safe pointers, Build.cs) is written.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Run `scripts/pin.py`. The approved pins are Unreal Engine 5.7.4 and Unreal Engine 5.8.4, and `project.yaml` picks one line ("5.7" or "5.8"). ...
3. Read `PROJECT_TRUTH.md` and run `python tools/team.py truth check`. A mismatched hash means the file is not the approved state.
4. Read the document that already describes this behavior. A missing description is a gap (`python tools/team.py gap add` or `gap propose`), not a new class.
5. Lock the file before editing: `python tools/locks.py acquire`.
6. Do not edit `design/narrative/`. That write is a refusal. The gap goes to `narrative-director`. Details: ...
7. Take naming and module conventions from the existing skills `ue-cpp-conventions` and [references/cpp-gameplay-guide.md](references/cpp-gameplay-guide.md). Do not ...
8. A compile through UnrealClaude waits for the user's consent. Auto-approve stays off.
9. Show the diff and wait for consent before you write `Source/` or `src/`.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER hold raw UObject pointers without UPROPERTY or TObjectPtr.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT log of `Build.bat <Target> Win64 Development -Project=<Project>.uproject` ending with exit code 0 and `UnrealEditor-Cmd <Project>.uproject -ExecCmds="Automation RunTests <Project>;Quit" -unattended -ReportExportPath=<dir>` with the report showing those tests passed for the changed gameplay code.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Framework classes are used for their role (GameMode, PlayerController, Pawn)
- [ ] GC safety is respected
- [ ] Build.cs dependencies are minimal

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Programming with C++" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.7)). Toolchain VS 2022 v17.14+ (MSVC 14.44). 27 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` (example/project names or absent on this pin) - never use them as engine API here. |
| 5.8.4 | Epic page "Programming with C++" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.8)). Toolchain per 5.8 release notes: VS 2026 / MSVC 14.50 recommended, minimum MSVC 14.38. 27 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); not found there: `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` (example/project names or absent on this pin) - never use them as engine API here. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: NEVER call `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` as engine API on this pin (not in the 5.7.4 tree; example or project names, or missing).
- 5.8.4: NEVER call `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` as engine API on this pin (not in the 5.8.4 tree; example or project names, or missing).

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.8
<!-- skill-contract:end -->
