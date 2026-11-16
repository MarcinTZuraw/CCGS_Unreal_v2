---
name: ue-enhanced-input
description: "Enhanced Input workflow - Input Actions, Mapping Contexts, triggers/modifiers, C++ binding, runtime remapping and UI/CommonUI interplay."
owners: [gameplay-programmer, ui-programmer, accessibility-specialist]
argument-hint: "[setup|audit|remap]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit
model: sonnet
---

# ue-enhanced-input

> **Knowledge reference (merged 2026-11-16):** the nested CCGS line shipped a non-invocable knowledge skill with this same name. Its full text, including its source and licence header, is kept unchanged in `references/knowledge.md` in this folder. Read it as background; this SKILL.md stays the procedure.

**Responsible agents:** `gameplay-programmer`, `ui-programmer`, `ue-umg-specialist`, `ux-designer`, `accessibility-specialist`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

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

## Output
Input table (action, value type, contexts, triggers, owner) plus findings and verdict.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- `bEnableUserSettings` exists in `EnhancedInputDeveloperSettings` (5.7).

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-umg-commonui`.

## UE 5.7.4 vs 5.8.4 (from Epic release notes; not verified against a 5.8 install)

- 5.7: legacy input mappings warn (`bEnabledLegacyMappingDeprecationWarnings`); `ENHANCED_INPUT_ALLOW_LEGACY_BINDING` in `.Build.cs` keeps legacy key bindings during migration.
- 5.8: Raw Input plugin deprecated in favour of "Game Input for Windows"; fixes behind CVars `EnhancedInput.IgnoreHeldKeysOnFlush` and `EnhancedInput.CorrectTouchBoolActionKeys` (default on); `UE_USE_LEGACY_INPUT_DEVICE_SCOPE` restores `FInputDeviceScope`.
- Details and sources: docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md
