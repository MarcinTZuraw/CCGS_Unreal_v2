---
name: ue-subsystems
description: "Unreal programming subsystems: Engine, Editor, GameInstance and LocalPlayer subsystem lifetimes, access from C++, Blueprint and Python. Use when adding a manager, service or plugin entry point that should live with one of those owners."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, engine-programmer, tools-programmer, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Programming subsystems

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Subsystems are automatically instanced classes with managed lifetimes. Epic lists four lifetimes: Engine (`UEngineSubsystem`), Editor (`UEditorSubsystem`), GameInstance (`UGameInstanceSubsystem`) and LocalPlayer (`ULocalPlayerSubsystem`). The engine creates the subsystem with its owner, calls `Initialize()` when the owner initializes and `Deinitialize()` when it shuts down; after that the reference is dropped and the subsystem is garbage-collected if nothing else references it.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (same page text as 5.8). `UEngineSubsystem`, `UEditorSubsystem`, `UGameInstanceSubsystem`, `ULocalPlayerSubsystem`, `FSubsystemCollectionBase` present in the installed 5.7.4 tree. |
| UE 5.8.4 | Documented. The same identifiers are present in the installed 5.8.4 tree. |

`UWorldSubsystem` and `UTickableWorldSubsystem` exist in both installed trees (identifier check, 2026-11-16) but are not described on the Epic page above; read their headers under the active engine's `Engine/Source/Runtime/Engine` before use and cite the path.

## When to use

- A game-wide service (stats, save orchestration, matchmaking glue) that should live as long as the GameInstance.
- Per-player state for split screen (LocalPlayer).
- Editor tooling that should start with the editor module (Editor), or engine-wide services in a plugin (Engine).

## When not to use

Per-actor behaviour: use components (`ue5-cpp-programmer`). Data that designers edit: data assets (`ue-cpp-data-assets-tables`).

## Workflow

1. Pick the lifetime from the four Epic lists; write the choice and reason in the task card or ADR.
2. Derive from the matching base class and override `Initialize(FSubsystemCollectionBase& Collection)` and `Deinitialize()` (Epic example signature).
3. Expose only the API Blueprint needs with `UFUNCTION()`; Epic exposes subsystems to Blueprint through context-aware nodes without casting.
4. Access from C++ through the owner: `GEngine->GetEngineSubsystem<T>()`, `GEditor->GetEditorSubsystem<T>()`, `GameInstance->GetSubsystem<T>()`, `LocalPlayer->GetSubsystem<T>()`.
5. Editor Python: `unreal.get_engine_subsystem(...)` and `unreal.get_editor_subsystem(...)` (Epic marks Python as experimental on this page).
6. Engine and Editor subsystems initialize after their module's `Startup()` returns and deinitialize after `Shutdown()` returns: do not depend on them inside module startup code.

## Verify

- Build with UBT on the active pin; log a line from `Initialize()` and `Deinitialize()` and confirm both appear in `Saved/Logs` for one PIE start/stop (`ue-logging-and-assertions`).

## Gotchas

- After `Deinitialize()` the owner drops its reference and the subsystem is garbage-collected unless something else still references it: do not keep strong references to it elsewhere.
- Epic marks the Python access as experimental on this page; editor scripts that depend on it need a fallback.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Programming Subsystems (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine?application_version=5.8)
- [Programming Subsystems (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine?application_version=5.7)

## Related skills

- `ue5-cpp-programmer`
- `ue-plugin-dev`
- `ue-logging-and-assertions`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a manager, service or plugin entry point must live with the Engine, Editor, GameInstance or LocalPlayer lifetime. Do NOT use it for: Per-actor behaviour: use components (`ue5-cpp-programmer`). Data that designers edit: data assets (`ue-cpp-data-assets-tables`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Pick the lifetime from the four Epic lists; write the choice and reason in the task card or ADR.
3. Derive from the matching base class and override `Initialize(FSubsystemCollectionBase& Collection)` and `Deinitialize()` (Epic example signature).
4. Expose only the API Blueprint needs with `UFUNCTION()`; Epic exposes subsystems to Blueprint through context-aware nodes without casting.
5. Access from C++ through the owner: `GEngine->GetEngineSubsystem<T>()`, `GEditor->GetEditorSubsystem<T>()`, `GameInstance->GetSubsystem<T>()`, ...
6. Editor Python: `unreal.get_engine_subsystem(...)` and `unreal.get_editor_subsystem(...)` (Epic marks Python as experimental on this page).
7. Engine and Editor subsystems initialize after their module's `Startup()` returns and deinitialize after `Shutdown()` returns: do not depend on them ...
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER keep a pointer to a GameInstance or LocalPlayer subsystem past its owner's lifetime.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT log of `Build.bat <Target> Win64 Development -Project=<Project>.uproject` ending with exit code 0 and the Saved/Logs lines from Initialize() and Deinitialize() for one PIE start/stop.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] The lifetime choice is written down with its reason
- [ ] Blueprint sees only the UFUNCTION API it needs
- [ ] Engine and Editor subsystems are not used inside module Startup() code
- [ ] Build with UBT on the active pin; log a line from `Initialize()` and `Deinitialize()` and confirm both appear in `Saved/Logs` for one PIE start/stop ...
- [ ] After `Deinitialize()` the owner drops its reference and the subsystem is garbage-collected unless something else still references it: do not keep ...
- [ ] Epic marks the Python access as experimental on this page; editor scripts that depend on it need a fallback.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (same page text as 5.8). `UEngineSubsystem`, `UEditorSubsystem`, `UGameInstanceSubsystem`, `ULocalPlayerSubsystem`, `FSubsystemCollectionBase` present in the installed 5.7.4 tree. |
| 5.8.4 | Documented. The same identifiers are present in the installed 5.8.4 tree. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->
