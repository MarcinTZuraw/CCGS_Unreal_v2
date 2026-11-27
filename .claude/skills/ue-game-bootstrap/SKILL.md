---
name: ue-game-bootstrap
description: "Game project bootstrap with ModularGameplay, GameFeatures, Enhanced Input and CommonUI. Use when starting a playable skeleton (modules, input, HUD stub) on UE 5.7.4/5.8.4."
owners: [gameplay-programmer, ue-umg-specialist, lead-programmer]
argument-hint: "[plan|execute|audit]"
user-invocable: false
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *), Bash(python tools/ue_engine_path.py *), Bash(py tools/ue_engine_path.py *), Bash(python tools/ask.py *), Bash(py tools/ask.py *)
model: sonnet
---

# ue-game-bootstrap

**Responsible agents:** `gameplay-programmer`, `ue-umg-specialist`, `lead-programmer`.
Unreal-only AAA workflow pack. Pins: **5.7.4** and **5.8.4**. Runner: `python tools/ue_run.py` (new, build, python, test, package, launch, shot). Editor bridge: on 5.8.4 the built-in MCP server ([docs/UNREAL-MCP-58.md](../../../docs/UNREAL-MCP-58.md)); on 5.7.4 headless editor Python through `tools/ue_run.py python`; UnrealClaude is optional (auto-approve stays false).

## Availability per engine pin

| Pin | Status |
|---|---|
| 5.7.4 | ModularGameplay, GameFeatures, EnhancedInput, CommonUI present in Epic inventory. |
| 5.8.4 | Same plugin names present. Prefer pin docs with application_version=5.8. |

## Required plugins (allowlist gate)

The allowlist is the `engine_plugins` list for the active pin in `project.yaml` (`ue_5_7_4` / `ue_5_8_4`).

- `ModularGameplay`
- `GameFeatures`
- `EnhancedInput`
- `CommonUI`

If `project.yaml` `engine_plugins` has no list for the active pin, propose this pack's plugins to the owner: `python tools/ask.py ask --section engine_plugins --question "Enable <plugins> for <pin>?" --by <agent> --why "<pack> needs them"`. After the owner approves, write the list to `project.yaml` `engine_plugins` and the `.uproject` `Plugins`, then continue. Until then produce the plan and gaps only; never enable a plugin or invent Content without that approval.

## Deep skills (consult, do not duplicate)

- `ue-enhanced-input`
- `ue-umg-commonui`
- `ue-cpp-game-features`
- `ue-cpp-module-build-system`
- `ue-bp-cpp-boundary`

## Before you start

1. Read `docs/engine-reference/unreal/VERSION.md` and the `engine_plugins` list for the pin in `project.yaml`.
2. `python tools/ue_engine_path.py` → must be CONSISTENT.
3. Lock edit paths: `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
4. Missing design facts → `python tools/ask.py` / `/gap-fill`. Never invent.

## New project in one command (pattern proven on 5.7.4 and 5.8.4)

1. `python tools/ue_run.py new --name <Name> --dir <project folder> --engine 5.7` (or `5.8`) writes `<Name>.uproject` (EngineAssociation = pin), the game module (`Build.cs`, version-aware `Target.cs`), a C++ `A<Name>ScoreActor`, the automation test `<Name>.Score.AddTo`, `Config/DefaultEngine.ini` / `DefaultGame.ini` pointing at `/Game/Maps/L_Start`, and `Scripts/ccgs_make_start_level.py`.
2. `python tools/ue_run.py build --uproject <project folder>/<Name>.uproject` (editor target; the pin comes from the `.uproject` EngineAssociation).
3. `python tools/ue_run.py python --uproject <...>.uproject --script Scripts/ccgs_make_start_level.py`: the script creates the Blueprint `/Game/Blueprints/BP_<Name>ScoreActor` from the C++ class (BlueprintFactory, compile, save), then `/Game/Maps/L_Start` with floor, PlayerStart, light and one BP instance, saves it and writes `Saved/CCGS/start_level_result.json`. A `LogPython: Error` line is FAIL.
4. `python tools/ue_run.py test --uproject <...>.uproject --filter <Name>.` then `package --out <archive>` and `launch --archive <archive>` (`ue-build-package`).

Only after these pass, extend the skeleton with the plugin steps below.

## Steps

1. Confirm active pin and that this pack's plugins are either in `engine_plugins` or explicitly NOT ASSESSED for enablement.
2. Module layout: game module + optional GameFeature plugins; `Build.cs` deps for EnhancedInput and CommonUI only when allowlisted.
3. Input stub: one gameplay `UInputMappingContext` plan via `/ue-enhanced-input` (no invented action assets — list gaps).
4. UI stub: CommonUI root / HUD host plan via `/ue-umg-commonui` (no invented WBP names from uninstalled catalogues).
5. GameFeatures: document which features are offline-by-default; do not enable GAS here (see `ue-gameplay-core` + PROJECT_TRUTH).
6. Verify plan against `.uproject` / Target.cs naming; stop at draft until user approves file writes.

## Output

Bootstrap checklist (modules, plugins, input contexts, UI host) + verdict PASS/FAIL/NOT ASSESSED.

## Next step

Hand the verdict to the reviewer in `hierarchy.json`. For packaging claims use `/ue-build-package`.

## AAA quality gate (Unreal-only)

- Pins: Unreal Engine **5.7.4** and **5.8.4** only (`project.yaml` `engine.version`).
- No multi-engine fallbacks. Owners and reviewers come from `production/team/hierarchy.json`.
- UnrealClaude script auto-approve stays **false**; editor actions require consent.
- Evidence required for done: files, logs, or `python tools/step.py ok` proof.
- Performance: respect budgets in `docs/standards/performance-budgets.md` when claiming PASS.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when starting a playable game skeleton with ModularGameplay, GameFeatures, Enhanced Input, or CommonUI on the pins.

### 2. Mandatory steps (in order)

1. Resolve the pin with `python tools/ue_engine_path.py`; stop unless CONSISTENT. For a new project use `python tools/ue_run.py new` and its build/python/test/package/launch chain first.
2. Confirm ModularGameplay, GameFeatures, EnhancedInput, CommonUI against the pin's `engine_plugins` list before enabling.
3. Plan module layout and input mapping assets; do not invent HUD art.
4. Execute bootstrap steps from the Steps section; leave GAS disabled while PROJECT_TRUTH says so.
5. Produce pin check, plugin status, and skeleton checklist evidence.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER enable GameplayAbilities while PROJECT_TRUTH keeps GAS off.
- NEVER invent HUD textures or menu screens.
- NEVER skip EngineAssociation consistency.

### 4. Definition of Done (evidence required)

- Required evidence: pin CONSISTENT output, allowlist rows for the four plugins, and module/input checklist with PASS/FAIL.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Pin consistent
- [ ] Four bootstrap plugins allowlisted
- [ ] No GAS enablement
- [ ] Input mapping planned

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | ModularGameplay/GameFeatures/EnhancedInput/CommonUI present in inventory. |
| 5.8.4 | Same plugin names; prefer 5.8 docs when citing APIs. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: enabling CommonUI without input routing plan.
- 5.8.4: mixing 5.8-only GameFeature APIs into a 5.7 verdict.

### 8. Sources

- CCGS-authored skill (this repository)
- `project.yaml` (`engine_plugins`)
- `tools/ue_run.py`
- `docs/engine-reference/unreal/VERSION.md`
- `tools/ue_engine_path.py`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/?application_version=5.8
<!-- skill-contract:end -->

