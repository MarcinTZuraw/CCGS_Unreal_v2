---
name: ue-designops-motor-cognitive
description: "MUST use when motor or cognitive accessibility of one screen (focus, labels, navigation, confirmations) must be proven with a CCGS_DESIGNOPS MOTORCOG line. Do not invent SetAccessibleText or SetMinimumDesiredSize; do not author Enhanced Input."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [accessibility-specialist, ux-designer, ui-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Motor and cognitive accessibility of one existing screen. Complements `ue-enhanced-input` (remap logic), `ux-review` (full UX verdict), `ue-ui-accessibility-screen-reader` (TTS wiring), and `ue-designops-text-scaling` (typography scale).

# Motor and cognitive accessibility of one screen

This skill checks one existing screen for motor and cognitive barriers that official widget and focus APIs can prove. It does not author Enhanced Input mapping contexts and it does not replace `ux-review`.

Verified on both 5.7.4 and 5.8.4:

- `UWidget::GetAccessibleText` plus the `AccessibleText` / accessible-summary properties on `UWidget` — there is no `UWidget::SetAccessibleText` (do not invent it)
- `UWidget::SetIsEnabled`, `SetVisibility`, `ToolTipText`
- `FSlateApplication::SetUserFocus`, `SetAllUserFocus`, `GetNavigationConfig`, `SetNavigationConfig`, `FNavigationConfig`

`UWidget` has no `SetMinimumDesiredSize`; the setter exists only on `UUserWidget` (`Runtime/UMG/Public/Blueprint/UserWidget.h`, both pins) and sets the minimum size of a whole user widget, not of one control. Hit-target size is judged from the widget's existing desired size or padding already in the asset, not from a guessed setter. Remap logic stays in `ue-enhanced-input`. Screen-reader wiring stays in `ue-ui-accessibility-screen-reader`.

Cognitive checks on the same screen, only from what the screen already shows: destructive actions have a written confirmation already in the flow, time limits are written or absent, and labels are readable via existing accessible text or tooltips. Do not invent a 'simple mode' feature.

A focus proof needs a real RHI (`-RenderOffScreen` on 5.7.4, never `-nullrhi`).

Proof line:

`CCGS_DESIGNOPS MOTORCOG pin=<5.7.4|5.8.4> screen=<name> controls=<int> labelled=<int> focusable=<int> confirm=<0|1|na>`

FAIL if the line is missing, `controls` is 0, `labelled` is less than `controls`, `focusable` is 0 on a gamepad-required screen, `SetAccessibleText` or a `UWidget::SetMinimumDesiredSize` call was invented, or Enhanced Input assets were authored here.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `GetAccessibleText`, `AccessibleText`, `ToolTipText`, `SetIsEnabled` | available | available |
| `SetUserFocus`, `SetAllUserFocus`, `FNavigationConfig` | available | available |
| `UWidget::SetAccessibleText`, `UWidget::SetMinimumDesiredSize` | absent | absent |
| `UUserWidget::SetMinimumDesiredSize` | present | present |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when motor or cognitive accessibility of one screen must emit `CCGS_DESIGNOPS MOTORCOG`. Do NOT use it for: Enhanced Input remapping (`ue-enhanced-input`), screen-reader / TTS wiring (`ue-ui-accessibility-screen-reader`), typography scale (`ue-designops-text-scaling`), a full UX verdict (`ux-review`), or CVD mode (`ue-designops-cvd-mode`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing screen or widget, whether gamepad focus is required, and any written confirmation or time-limit rule.
3. Confirm `GetAccessibleText`, focus APIs (`SetUserFocus` / `SetAllUserFocus`) and `FNavigationConfig` on this pin. Treat `UWidget::SetAccessibleText` and `UWidget::SetMinimumDesiredSize` as NOT SOURCEABLE (only `UUserWidget::SetMinimumDesiredSize` exists).
4. For each interactive control, record existing accessible text or tooltip, focusability, and desired size already in the asset. Record confirmation for destructive actions as written, or `na` if no destructive action exists. Do not author mapping contexts. Use a real RHI for a focus proof (5.7.4 `-RenderOffScreen`, never `-nullrhi`).
5. Capture `CCGS_DESIGNOPS MOTORCOG`. FAIL if a control is unlabelled, required focus is missing, or a forbidden setter was invented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UWidget::SetAccessibleText` or `UWidget::SetMinimumDesiredSize`; neither exists on `UWidget` (only `UUserWidget::SetMinimumDesiredSize` exists).
- NEVER author Enhanced Input mapping contexts or GAS binds in this skill.
- NEVER invent a 'simple mode' or a new confirmation flow that the screen does not already have; record the gap instead.

### 4. Definition of Done (evidence required)

- Required evidence: the screen path, the control table (label or tooltip, focus, existing desired size), confirmation state, RHI flags if focus was shown, and a `CCGS_DESIGNOPS MOTORCOG pin=... screen=... controls=... labelled=... focusable=... confirm=...` line.
- FAIL if the line is missing, `controls` is 0, a control is unlabelled, required gamepad focus is missing, `SetAccessibleText` or a `UWidget::SetMinimumDesiredSize` call was invented, or Enhanced Input assets were authored.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every interactive control has existing accessible text or a tooltip
- [ ] Required gamepad focus is present (focusable matches the requirement)
- [ ] Destructive actions have a written confirmation, or confirm=na
- [ ] UWidget SetAccessibleText / SetMinimumDesiredSize were not invented
- [ ] No Enhanced Input assets were authored
- [ ] 5.7.4 focus proof used -RenderOffScreen (no -nullrhi)
- [ ] `CCGS_DESIGNOPS MOTORCOG` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `GetAccessibleText`, `SetUserFocus`, `SetAllUserFocus` and `FNavigationConfig` were found. `UWidget::SetAccessibleText` and `UWidget::SetMinimumDesiredSize` were not (`UUserWidget::SetMinimumDesiredSize` exists). A live focus session was not executed in this staging pass. |
| 5.8.4 | The same widget and focus APIs, and the same absences, were found. A live focus session was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A `-nullrhi` host will not prove focus. Use `-RenderOffScreen`.
- 5.8.4: Same RHI rule for a focus proof.
- Both pins: Do not call a missing SetAccessibleText. Hit-target complaints are recorded from existing desired size, not from an invented setter.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- `Engine/Source/Runtime/UMG/Public/Components/Widget.h`
- `Engine/Source/Runtime/Slate/Public/Framework/Application/SlateApplication.h`

<!-- skill-contract:end -->
