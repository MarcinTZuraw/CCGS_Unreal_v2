---
name: ue-pie-python
description: "Driving Play In Editor from editor Python on 5.7.4/5.8.4: LevelEditorSubsystem begin/end play, UnrealEditorSubsystem game world, slate tick callbacks, -run=pythonscript. MUST use when a script starts, waits on or inspects PIE."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, qa-tester, unreal-specialist, devops-engineer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Play In Editor from editor Python

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Epic is explicit that Python runs only in the editor: it is not available in Play In Editor gameplay code, Standalone or cooked builds, so it can never be gameplay logic. What editor Python can do is drive the editor around a PIE session. `ULevelEditorSubsystem` (module LevelEditor) exposes `EditorRequestBeginPlay`, `EditorRequestEndPlay`, `EditorPlaySimulate` and `IsInPlayInEditor`; `UUnrealEditorSubsystem` exposes `GetEditorWorld` and `GetGameWorld`. In Python these appear in snake_case on the subsystem objects returned by `unreal.get_editor_subsystem(...)`. The Python plugin registers `unreal.register_slate_post_tick_callback`, `register_slate_pre_tick_callback` and `unregister_slate_post_tick_callback` (PySlate.cpp) for code that must wait across editor ticks.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Python Editor Script Plugin (`Plugins/Experimental/PythonScriptPlugin`, beta flag in the .uplugin; Epic page marks Python experimental). `ULevelEditorSubsystem` PIE functions and `UUnrealEditorSubsystem::GetGameWorld` present in the 5.7.4 headers. |
| UE 5.8.4 | Same plugin path and flags; the same PIE functions and tick-callback names present in 5.8.4. The agent-facing Python execution contract of 5.9 is NOT available on either pin. |

## When to use

- An automation script must start PIE, wait for it, inspect actors in the game world and stop it.
- A QA smoke check runs headless through `UnrealEditor-Cmd -run=pythonscript`.
- A tools programmer adds a startup script or `init_unreal.py`.

## When not to use

Gameplay logic (Blueprint or C++); automation tests that should be C++ or Functional Tests (`regression-suite`); remote editor control servers (`ue-unreal-mcp`).

## Workflow

1. Confirm the Python Editor Script Plugin is enabled in the `.uproject` (Epic: it must be enabled per project) and, for `-ExecutePythonScript`, also Editor Scripting Utilities.
2. Get subsystems through `unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)` and `unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)`; check the name exists with `dir()` on the active pin before use.
3. Request play with `editor_request_begin_play()`; it is a request, so never read the game world in the same call stack.
4. Register a slate post-tick callback that polls `is_in_play_in_editor()` and `get_game_world()`; do the checks inside the callback and unregister it when done.
5. Inspect only through reflected API on the game world (actors, properties); log results with `unreal.log` so they land in `Saved/Logs`.
6. Stop with `editor_request_end_play()` and wait for `is_in_play_in_editor()` to become false before touching editor assets again.
7. For CI use `UnrealEditor-Cmd.exe <project> -run=pythonscript -script=<file>`; Epic warns not to run scripts through `ExecCmd` because the editor may not be ready.
8. Wrap editor asset changes in `unreal.ScopedEditorTransaction` so they can be undone.

## Verify

- Log excerpt shows begin-play requested, PIE detected, the inspected values and end-play, in order, with the pin.
- The script exits with code 0 under `-run=pythonscript` on the active pin.

## Gotchas

- A `while` loop waiting for PIE inside one Python call blocks the editor tick, so PIE never starts: use tick callbacks.
- Objects from the PIE world are destroyed at end-play: do not keep references across sessions.
- Python 3.11.8 is embedded; a different Python needs `UE_PYTHON_DIR` and an engine rebuild, which is out of scope on launcher builds.
- `init_unreal.py` runs at editor start in every configured Python path: keep it small and side-effect free.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Scripting the Unreal Editor Using Python (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python?application_version=5.8)
- [Scripting the Unreal Editor Using Python (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python?application_version=5.7)
- [Playing and Simulating (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/playing-and-simulating-in-unreal-engine?application_version=5.8)
- [Playing and Simulating (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/playing-and-simulating-in-unreal-engine?application_version=5.7)
- Engine source (both pins): `Engine/Source/Editor/LevelEditor/Public/LevelEditorSubsystem.h`, `Engine/Source/Editor/UnrealEd/Public/Subsystems/UnrealEditorSubsystem.h`, `Engine/Plugins/Experimental/PythonScriptPlugin/Source/PythonScriptPlugin/Private/PySlate.cpp`.

## Related skills

- `ue-subsystems`
- `ue-debugging-techniques`
- `smoke-check`
- `regression-suite`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an editor Python script starts, waits for, inspects or stops a Play In Editor session. Do NOT use it for: Gameplay logic (Blueprint or C++); automation tests that should be C++ or Functional Tests (`regression-suite`); remote editor control servers ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Confirm the Python Editor Script Plugin is enabled in the `.uproject` (Epic: it must be enabled per project) and, for `-ExecutePythonScript`, also ...
3. Get subsystems through `unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)` and `unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)`; ...
4. Request play with `editor_request_begin_play()`; it is a request, so never read the game world in the same call stack.
5. Register a slate post-tick callback that polls `is_in_play_in_editor()` and `get_game_world()`; do the checks inside the callback and unregister it ...
6. Inspect only through reflected API on the game world (actors, properties); log results with `unreal.log` so they land in `Saved/Logs`.
7. Stop with `editor_request_end_play()` and wait for `is_in_play_in_editor()` to become false before touching editor assets again.
8. For CI use `UnrealEditor-Cmd.exe <project> -run=pythonscript -script=<file>`; Epic warns not to run scripts through `ExecCmd` because the editor may ...
9. Wrap editor asset changes in `unreal.ScopedEditorTransaction` so they can be undone.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use Python as gameplay code; NEVER block the editor tick in a loop waiting for PIE.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the ordered log lines (begin requested, PIE detected, values, end) and the -run=pythonscript exit code on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Waiting uses slate tick callbacks, not loops
- [ ] PIE world references are dropped at end-play
- [ ] Editor changes are wrapped in ScopedEditorTransaction
- [ ] Log excerpt shows begin-play requested, PIE detected, the inspected values and end-play, in order, with the pin.
- [ ] The script exits with code 0 under `-run=pythonscript` on the active pin.
- [ ] A `while` loop waiting for PIE inside one Python call blocks the editor tick, so PIE never starts: use tick callbacks.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Python Editor Script Plugin (`Plugins/Experimental/PythonScriptPlugin`, beta flag in the .uplugin; Epic page marks Python experimental). `ULevelEditorSubsystem` PIE functions and `UUnrealEditorSubsystem::GetGameWorld` present in the 5.7.4 headers. |
| 5.8.4 | Same plugin path and flags; the same PIE functions and tick-callback names present in 5.8.4. The agent-facing Python execution contract of 5.9 is NOT available on either pin. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/playing-and-simulating-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/playing-and-simulating-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->
