---
name: ue-enhanced-input
description: "Enhanced Input workflow - Input Actions, Mapping Contexts, triggers/modifiers, C++ binding, runtime remapping and UI/CommonUI interplay. MUST use when input is set up with Enhanced Input (actions, mapping contexts, modifiers, triggers)."
owners: [gameplay-programmer, ui-programmer, accessibility-specialist]
argument-hint: "[setup|audit|remap]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit
model: sonnet
---

# ue-enhanced-input

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

> **Knowledge reference (merged 2026-11-16):** the nested CCGS line shipped a non-invocable knowledge skill with this same name. Its full text, including its source and licence header, is kept unchanged in `references/knowledge.md` in this folder. Read it as background; this SKILL.md stays the procedure.

**Responsible agents:** `gameplay-programmer`, `ui-programmer`, `ue-umg-specialist`, `ux-designer`, `accessibility-specialist`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Enhanced Input" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.7)). `EnhancedInput` plugin present, enabled by default. 28 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `UE_USE_LEGACY_INPUT_DEVICE_SCOPE` (example/project names or absent on this pin) - never use them as engine API here. |
| UE 5.8.4 | Epic page "Enhanced Input" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.8)). `EnhancedInput` present, enabled by default; 5.8 changes in ENGINE-COMPATIBILITY.md. 28 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Project wiring.** `EnhancedInput` in `Build.cs`; Project Settings -> Input -> Default Classes are `EnhancedPlayerInput` and `EnhancedInputComponent` (verify in `Config/DefaultInput.ini`; legacy `BindAxis`/`BindAction` on `UInputComponent` is a finding).
2. **Assets.** One `UInputAction` per intent with the right value type (bool/Axis1D/Axis2D/Axis3D); `UInputMappingContext` per mode (gameplay, vehicle, menu); triggers (Pressed, Hold, Tap, Chorded) and modifiers (Negate, Swizzle, DeadZone, Scalar) configured on the mapping, not coded in the handler. Only reference existing assets; list missing ones as gaps via `/gap-fill`.
3. **Binding in C++.** Add the context via `UEnhancedInputLocalPlayerSubsystem::AddMappingContext(Context, Priority)` on the local player (client only, `IsLocalController()`); bind with `UEnhancedInputComponent::BindAction(Action, ETriggerEvent::Triggered|Started|Completed, this, &Class::Handler)`. Remove contexts on unpossess/mode exit. Assets referenced through `TObjectPtr`/soft pointers set in data, never hard-coded paths.
4. **Priorities and consumption.** Higher-priority contexts consume keys: menus above gameplay; document the priority table (context, priority, owner) in the answer.
5. **Remapping.** Use the engine's user-settings path for player-mappable keys (`UEnhancedInputUserSettings`, enabled in Project Settings -> Enhanced Input; confirm availability for the pinned version in the reference, else `NOT SOURCEABLE`). Provide: key-profile save/load, conflict handling, reset to default, and a UI task for `ue-umg-specialist`.
6. **UI interplay.** CommonUI routes menu input through its own input action data tables and `CommonInputSubsystem` (see `/ue-umg-commonui`); do not bind the same keys in a gameplay context while a modal is active.
7. **Accessibility.** Hold-vs-toggle options, remapping for every action, no mandatory rapid repeats; ask `accessibility-specialist` for review through `/peer-review`.
8. **Verify.** `showdebug enhancedinput` in PIE; add an automation or functional test that injects an input action where feasible (`/ue-automation-tests`).

## Activating Gameplay Abilities from Enhanced Input
Checked on both pins (2026-11-17). Keep the input asset work above and choose one activation path; document it in the input table.
- Tag or handle path: the `BindAction` handler calls `UAbilitySystemComponent::TryActivateAbilitiesByTag` (or activates a stored spec handle). Simple, but ability tasks that wait for input get nothing unless input is also forwarded (next item).
- Input ID path: grant with an `InputID` (`K2_GiveAbility` / `FGameplayAbilitySpec`) and forward `Started`/`Completed` to `AbilityLocalInputPressed(InputID)` / `AbilityLocalInputReleased(InputID)`. This is what `UAbilityTask_WaitInputPress` / `WaitInputRelease` listen to (see `ue-gas-ability-tasks`).
- `FGameplayAbilityInputBinds` with `BindAbilityActivationToInputComponent` still exists on both pins, but it binds legacy action names on `UInputComponent`; treat it as legacy, not as Enhanced Input.
- Movement and look stay on Enhanced Input handlers; never map basic movement keys to abilities.

## Output
Input table (action, value type, contexts, triggers, owner) plus findings and verdict.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- `bEnableUserSettings` exists in `EnhancedInputDeveloperSettings` (5.7).

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-umg-commonui`.

## UE 5.7.4 vs 5.8.4 (Epic release notes, identifiers confirmed in the installed trees 2026-11-28)

- 5.7: legacy input mappings warn (`bEnabledLegacyMappingDeprecationWarnings`); `ENHANCED_INPUT_ALLOW_LEGACY_BINDING` in `.Build.cs` keeps legacy key bindings during migration.
- 5.8: Raw Input plugin deprecated in favour of "Game Input for Windows"; fixes behind CVars `EnhancedInput.IgnoreHeldKeysOnFlush` and `EnhancedInput.CorrectTouchBoolActionKeys` (default on); `UE_USE_LEGACY_INPUT_DEVICE_SCOPE` restores `FInputDeviceScope`.
- Details and sources: docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md

## Execution pack: mapping data, Python, engine tests, genres (checked 2026-11-28)

Mapping data (`EnhancedInput/Public/InputMappingContext.h`, same on both pins): `UInputMappingContext::Mappings` is `UE_DEPRECATED(5.7, "Use the DefaultKeyMappings struct instead.")`. The mappings live in `DefaultKeyMappings` (`FInputMappingContextMappingData`, field `Mappings`), with per-profile variants in `MappingProfileOverrides` (`TMap<FString, FInputMappingContextMappingData>`). C++ reads them with `GetMappings()` or `GetMappingsForProfile(ProfileId)`; Blueprint edits them with `MapKey` / `UnmapKey` (BlueprintCallable). `RegistrationTrackingMode` (`EMappingContextRegistrationTrackingMode`, default `Untracked`) controls the warning about contexts still applied at deinitialisation.

C++ and Blueprint split: actions, contexts, triggers and modifiers are data assets edited in the editor; C++ owns `AddMappingContext` / `RemoveMappingContext` on `UEnhancedInputLocalPlayerSubsystem` and the `BindAction` handlers; Blueprint may bind the same actions through Enhanced Input action events in a pawn or controller, but one action is bound in one place only.

Python audit (read-only). This needs `PythonScriptPlugin`, which is on the `engine_plugins` allowlist for both pins (`Q-ARCHITECTURE-002`) but must be enabled in the project `.uproject`; without it the step is "not applicable" and the mapping table is read in the editor. Run through `python tools/ue_run.py python --script <file>`; confirm property names with `dir()` on the pin.

```python
import unreal
pin = unreal.SystemLibrary.get_engine_version()
imc = unreal.load_asset("<mapping context path>")
rows = imc.get_editor_property("default_key_mappings").get_editor_property("mappings")
for m in rows:
    unreal.log("CCGS_INPUT_MAP pin={} context={} action={} key={} triggers={} modifiers={}".format(
        pin, imc.get_name(), m.get_editor_property("action").get_name(), m.get_editor_property("key"),
        len(m.get_editor_property("triggers")), len(m.get_editor_property("modifiers"))))
unreal.log("CCGS_INPUT_MAP pin={} context={} rows={} profiles={}".format(
    pin, imc.get_name(), len(rows), len(imc.get_editor_property("mapping_profile_overrides"))))
```

Engine tests on the pin: `python tools/ue_run.py test --filter Input.` runs the plugin's tests: 33 on 5.7.4 (`Input.Binding`, `Input.Integration`, `Input.Modifiers`, `Input.PlayerMappableKeys`, `Input.System`, `Input.Triggers`) and 60 on 5.8.4 (the same groups with more cases, for example `Input.Integration.Triggers.Pulse` and `Input.Modifiers.DeadZone.Radial`, plus the 5.8-only group `Input.Processing`). The project proof stays the injected-input test in step 8.

Genre profiles (systems in `.claude/docs/genres/genres.json` that list this skill):

| Genre | System | Emphasis for this skill |
|---|---|---|
| `fps` | First-person character and movement | Axis2D move and look; look sensitivity as a modifier, not handler code |
| `strategy` | RTS camera pawn; selection and commands | separate camera and command contexts; chorded keys for groups |
| `racing` | Input: gamepad triggers, wheel | Axis1D throttle and brake from triggers; dead zones as modifiers |
| `platformer` | Input buffering and game feel | buffer windows from triggers and timestamps; no frame-rate dependent polling |
| `fighting` | Input buffer, motion inputs, negative edge | Started and Completed both bound; motion inputs read from a buffer, not chained triggers |
| `sports` | Player control and switching | context swap on player switch; priorities documented |
| `puzzle` | Piece interaction | pointer and gamepad mapped to the same actions |
| `rhythm` | Judgement windows and latency calibration | input timestamps feed the judgement; calibration offset stored in user settings |
| `moba` | Click-to-move and attack-move on a navmesh | modifier keys as chorded actions; menu context above gameplay |

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when input is set up with Enhanced Input (actions, mapping contexts, modifiers, triggers).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Project wiring. `EnhancedInput` in `Build.cs`; Project Settings -> Input -> Default Classes are `EnhancedPlayerInput` and `EnhancedInputComponent` ...
3. Assets. One `UInputAction` per intent with the right value type (bool/Axis1D/Axis2D/Axis3D); `UInputMappingContext` per mode (gameplay, vehicle, ...
4. Binding in C++. Add the context via `UEnhancedInputLocalPlayerSubsystem::AddMappingContext(Context, Priority)` on the local player (client only, ...
5. Priorities and consumption. Higher-priority contexts consume keys: menus above gameplay; document the priority table (context, priority, owner) in ...
6. Remapping. Use the engine's user-settings path for player-mappable keys (`UEnhancedInputUserSettings`, enabled in Project Settings -> Enhanced Input; ...
7. UI interplay. CommonUI routes menu input through its own input action data tables and `CommonInputSubsystem` (see `/ue-umg-commonui`); do not bind ...
8. Accessibility. Hold-vs-toggle options, remapping for every action, no mandatory rapid repeats; ask `accessibility-specialist` for review through ...
9. Verify. `showdebug enhancedinput` in PIE; add an automation or functional test that injects an input action where feasible (`/ue-automation-tests`).
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER bind input with legacy axis/action mappings in new code.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets for the Input Actions and Mapping Contexts and a PIE log line from the bound action (via `UE_LOG`).
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Contexts have priorities
- [ ] Actions are rebindable through user settings
- [ ] Triggers and modifiers are tested per device
- [ ] Code and scripts read `DefaultKeyMappings` (and `MappingProfileOverrides`), never the deprecated `Mappings` field
- [ ] Engine tests `Input.` were run on the active pin and the count matches the pin (33 on 5.7.4, 60 on 5.8.4)

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Enhanced Input" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.7)). `EnhancedInput` plugin present, enabled by default. 28 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `UE_USE_LEGACY_INPUT_DEVICE_SCOPE` (example/project names or absent on this pin) - never use them as engine API here. |
| 5.8.4 | Epic page "Enhanced Input" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.8)). `EnhancedInput` present, enabled by default; 5.8 changes in ENGINE-COMPATIBILITY.md. 28 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: NEVER call `UE_USE_LEGACY_INPUT_DEVICE_SCOPE` as engine API on this pin (not in the 5.7.4 tree; example or project names, or missing).
- Both pins: reading or writing `UInputMappingContext::Mappings`; it is deprecated since 5.7, use `DefaultKeyMappings.Mappings` or `GetMappings()`.
- 5.7.4: the `Input.Processing` test group does not exist; a filter that expects it reports zero tests, not a pass.
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-enhanced-input` before relying on them.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.8
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `tools/team.py`
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/EnhancedInput/Source/EnhancedInput/Public/InputMappingContext.h`, `EnhancedActionKeyMapping.h`, plugin test sources; repository `.claude/docs/genres/genres.json`.
<!-- skill-contract:end -->
