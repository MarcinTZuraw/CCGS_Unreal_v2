---
name: ue-ui-commonui-actions
description: "MUST use when a CommonUI activatable widget, stack, or platform-aware CommonUI action binding needs a CCGS_UI COMMONUI proof. Complements ue-umg-commonui; do not use for Enhanced Input mapping contexts, GAS input, or ECN notification widgets."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, ue-umg-specialist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UMG, Slate, SlateCore, CommonUI, ModelViewViewModel, localization commandlets, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** UI programming (CommonUI activation, focus, and Common Input type). Complements `ue-umg-commonui` (overview audit), and hands Enhanced Input / GAS work to `ue-enhanced-input` / `ue-gas-setup`.

# CommonUI activatable widgets and platform-aware actions

Layout and style audits stay in `ue-umg-commonui`. This skill is the proof pass for a live activatable screen: a widget derived from `UCommonActivatableWidget` is pushed onto a `UCommonActivatableWidgetStack` (`UCommonActivatableWidgetContainerBase`), `ActivateWidget()` / `DeactivateWidget()` run, and `GetDesiredFocusTarget()` / `NativeGetDesiredFocusTarget()` return a focusable child while the screen is active.

Platform-aware actions on this pass use CommonUI types, not Enhanced Input authoring:

- `UCommonInputSubsystem::GetCurrentInputType()` / `SetCurrentInputType()` / `PlatformSupportsInputType()` with `ECommonInputType`
- Row struct `FCommonInputActionDataBase` (this is not a `U` class; `UCommonInputActionDataBase` was not found)
- `FBindUIActionArgs` and `RegisterUIActionBinding` (present in `CommonActivatableWidget.cpp` on both pins)
- Display: `UCommonActionWidget`, `UCommonBoundActionBar`
- Optional per-screen config: `GetDesiredInputConfig()` / `bIsBackHandler`

`CommonInput` is a runtime module inside the `CommonUI` plugin, not a separate `.uplugin`. The plugin is off by default on both pins (`EnabledByDefault` false). It is Beta on 5.7.4 and no longer flagged Beta on 5.8.4. Enable it only after sign-off, a lock, and "May I write this to [path]?". The plugin lists `EnhancedInput` as a dependency; that does not authorise this skill to create mapping contexts or `UInputAction` assets.

Absent in both official trees and therefore forbidden: `UPrimaryGameLayout`, `UCommonGameInstance`, `UCommonAnalogCursor`. Those names belong to sample game layers, not the engine plugin.

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi` (a real RHI is required to paint focus and action widgets).

Proof line:

`CCGS_UI COMMONUI pin=<5.7.4|5.8.4> stacked=<int> input=<MouseAndKeyboard|Gamepad|Touch> focused=<0|1>`

FAIL if the line is missing, if `stacked` is 0, if `focused` is 0 while the widget is active, or if `GetDesiredFocusTarget()` is null while active.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `CommonUI` (`EnabledByDefault` false) | available, Beta | available, not Beta |
| `UCommonActivatableWidget`, `UCommonActivatableWidgetStack`, `UCommonInputSubsystem`, `FCommonInputActionDataBase` | available | available |
| `UPrimaryGameLayout`, `UCommonGameInstance`, `UCommonAnalogCursor` | absent | absent |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a CommonUI activatable widget, stack, or platform-aware CommonUI action binding must emit `CCGS_UI COMMONUI`. Do NOT use it for: the UMG/CommonUI overview audit (`ue-umg-commonui`), Enhanced Input mapping contexts or GAS input (`ue-enhanced-input`, `ue-gas-setup`), or gameplay-message / ECN notification widgets.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the activatable widget, the target stack, the Common Input action data table (rows of `FCommonInputActionDataBase`), and the expected `ECommonInputType`.
3. Confirm plugin `CommonUI` on this pin (Beta on 5.7.4, not Beta on 5.8.4, off by default). Enable it only after sign-off and a lock. Do not invent `UPrimaryGameLayout` or a separate `CommonInput.uplugin`.
4. Push a `UCommonActivatableWidget` onto a `UCommonActivatableWidgetStack`, call `ActivateWidget()`, and resolve `GetDesiredFocusTarget()`. Bind UI actions with `FBindUIActionArgs` / `RegisterUIActionBinding` and read `UCommonInputSubsystem::GetCurrentInputType()`. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_UI COMMONUI`. FAIL if `stacked` is 0, if `focused` is 0 while active, or if the focus target is null.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_UI` line is missing or when a written FAIL threshold is crossed.
- NEVER author Enhanced Input mapping contexts, `UInputAction` assets, or GAS input bindings in this skill; hand that work to `ue-enhanced-input` or `ue-gas-setup`.
- NEVER invent `UPrimaryGameLayout`, `UCommonGameInstance`, `UCommonAnalogCursor`, or `UCommonInputActionDataBase` (use the struct `FCommonInputActionDataBase`).
- NEVER treat sample-game CommonGame types as engine types.

### 4. Definition of Done (evidence required)

- Required evidence: the widget and stack paths, the plugin enable state, `GetCurrentInputType()`, the focus target, and a `CCGS_UI COMMONUI pin=... stacked=... input=... focused=...` line.
- FAIL if the line is missing, `stacked` is 0, `focused` is 0 while the widget is active, the focus target is null, or an unsourced CommonGame type was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `CommonUI` is present and enabled only after sign-off
- [ ] Screen derives from `UCommonActivatableWidget` and sits on a `UCommonActivatableWidgetStack`
- [ ] `GetDesiredFocusTarget()` is non-null while active
- [ ] Actions use `FCommonInputActionDataBase` / `RegisterUIActionBinding`, not a new Enhanced Input context
- [ ] 5.7.4 host used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_UI COMMONUI` shows `stacked>=1` and `focused=1`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `CommonUI` is present, Beta, off by default. Activatable, stack, Common Input subsystem and `FCommonInputActionDataBase` were found. `UPrimaryGameLayout` is absent. A live activation was not executed in this staging pass. |
| 5.8.4 | The same types are present. `CommonUI` is no longer flagged Beta. `EngineAssetDefinitions` appears in the 5.8 plugin dependency list (the plugin also exists on 5.7.4; do not treat it as a 5.8-only enable step). A live activation was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the plugin is still Beta; record that risk in the verdict. `-nullrhi` will not paint focus or action widgets honestly.
- 5.8.4: do not require 5.8-only experimental toolsets (`UMGToolSet`, `SlateInspectorToolset`) for this activation proof.
- Both pins: `CommonInput` is a module of `CommonUI`, not its own plugin. A passing layout audit in `ue-umg-commonui` is not a substitute for this proof line.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Runtime/CommonUI/CommonUI.uplugin`, `Source/CommonUI/Public/CommonActivatableWidget.h`, `Widgets/CommonActivatableWidgetContainer.h`, `Source/CommonInput/Public/CommonInputSubsystem.h`.

<!-- skill-contract:end -->
