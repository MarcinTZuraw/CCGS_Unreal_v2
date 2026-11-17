---
name: ue-ui-accessibility-screen-reader
description: "MUST use when Slate/UMG screen-reader or text-to-speech support must be wired and proven with a CCGS_UI A11Y_SR line. Complements ux-review and disc-game-ui-ux design minimums; do not use for Enhanced Input or ECN notifications."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [accessibility-specialist, ui-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UMG, Slate, SlateCore, CommonUI, ModelViewViewModel, localization commandlets, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Accessibility (official SlateScreenReader and TextToSpeech plugins, plus UMG accessible text). Complements `ux-review` / `disc-game-ui-ux` (design minimums) and leaves colour-vision, subtitle font and remapping-UI proofs to `ue-ui-accessibility-hud`.

# Slate screen reader and text-to-speech for UMG

Design checklists in `ux-review` and `disc-game-ui-ux` are not a runtime proof. This skill wires official accessibility data on widgets and, when the project has signed off on experimental plugins, the Slate screen reader and text-to-speech subsystems.

Widget data (both pins, UMG module; no extra plugin):

- Properties: `bOverrideAccessibleDefaults`, `bCanChildrenBeAccessible`, `AccessibleBehavior`, `AccessibleSummaryBehavior`, `AccessibleText`, `AccessibleSummaryText` (`UWidget` / `USlateAccessibleWidgetData`)
- Behaviours (`ESlateAccessibleBehavior`): `NotAccessible`, `Auto`, `Summary`, `Custom`, `ToolTip`
- Read-back: `UWidget::GetAccessibleText()` and `GetAccessibleSummaryText()` (Blueprint-callable). There is no `UWidget::SetAccessibleText` in either tree; set the properties and let `SynchronizeAccessibleData()` push them to Slate (`SWidget::SetAccessibleBehavior`).
- Slate handlers: `FSlateAccessibleMessageHandler`, `FGenericAccessibleMessageHandler`, `IAccessibleWidget`

Experimental plugins, both pins, `EnabledByDefault` false (the descriptor uses `IsExperimental` true):

- `SlateScreenReader` — `USlateScreenReaderEngineSubsystem`: `ActivateScreenReader()`, `DeactivateScreenReader()`, `IsScreenReaderActive()`, `IsUserRegistered()`, `IsSpeaking()`. Official header workflow: activate the subsystem, register a user, then request speech via `FScreenReaderAnnouncement`.
- `TextToSpeech` — `UTextToSpeechEngineSubsystem`: add a channel with `AddDefaultChannel()` (or `AddCustomChannel()`), `ActivateChannel()`, then `SpeakOnChannel(FName, const FString&)`. Also: `StopSpeakingOnChannel`, `IsSpeakingOnChannel`, `SetVolumeOnChannel` / `GetVolumeOnChannel`, `SetRateOnChannel` / `GetRateOnChannel`, `MuteChannel` / `UnmuteChannel`. Channels start deactivated.

Enable either plugin only after sign-off, a lock, and "May I write this to [path]?". Record the experimental risk in the verdict. Do not invent `UScreenReader` or `FSlateScreenReaderSubsystem` (those names were not found).

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`. A screen-reader proof still needs a real Slate tree.

Proof line:

`CCGS_UI A11Y_SR pin=<5.7.4|5.8.4> sr=<0|1> tts=<0|1> labeled=<int> unlabeled=<int>`

FAIL if the line is missing, if `unlabeled` is greater than the written maximum (default 0 for focusable widgets), if `sr` is 0 when the screen-reader plugin was required, or if `tts` is 0 when a TTS channel was required but `IsChannelActive` / `IsScreenReaderActive` is false.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `UWidget` accessible properties / `GetAccessibleText` | available | available |
| Plugins `SlateScreenReader`, `TextToSpeech` (experimental, off by default) | available | available |
| `UWidget::SetAccessibleText`, `UScreenReader`, `FSlateScreenReaderSubsystem` | absent | absent |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Slate/UMG screen-reader or text-to-speech support must emit `CCGS_UI A11Y_SR`. Do NOT use it for: colour-vision, subtitle font or remapping-UI proofs (`ue-ui-accessibility-hud`), Enhanced Input / GAS input, or ECN / gameplay-message notifications.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the widget tree, the written maximum for unlabeled focusable widgets, and whether `SlateScreenReader` and/or `TextToSpeech` are in scope.
3. Confirm UMG accessible properties and, if in scope, the official experimental plugins on this pin. Enable a plugin only after sign-off and a lock. Do not invent `UWidget::SetAccessibleText` or `UScreenReader`.
4. Set `AccessibleBehavior` / `AccessibleText` (or `Custom` text) on every focusable widget, then read them back with `GetAccessibleText()`. If the screen reader is in scope: `USlateScreenReaderEngineSubsystem::ActivateScreenReader()`. If TTS is in scope: `AddDefaultChannel`, `ActivateChannel`, then `SpeakOnChannel`. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.
5. Capture `CCGS_UI A11Y_SR`. FAIL if `unlabeled` is above the written maximum, or if a required subsystem is not active.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_UI` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UWidget::SetAccessibleText`, `UScreenReader`, or `FSlateScreenReaderSubsystem`.
- NEVER enable `SlateScreenReader` or `TextToSpeech` without sign-off; both are experimental and off by default.
- NEVER treat a design-doc accessibility checklist as a substitute for this proof line.

### 4. Definition of Done (evidence required)

- Required evidence: the widget list with `GetAccessibleText()` results, plugin enable state (experimental risk recorded), subsystem active flags, and a `CCGS_UI A11Y_SR pin=... sr=... tts=... labeled=... unlabeled=...` line.
- FAIL if the line is missing, `unlabeled` is above the written maximum, a required screen-reader or TTS subsystem is not active, or an unsourced setter/class was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every in-scope focusable widget has accessible text (`unlabeled` at or under the cap)
- [ ] Text was read back with `GetAccessibleText()` / `GetAccessibleSummaryText()`
- [ ] `SetAccessibleText` was not invented
- [ ] Experimental plugins, if used, were enabled only after sign-off
- [ ] 5.7.4 host used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_UI A11Y_SR` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | UMG accessible properties and the experimental `SlateScreenReader` / `TextToSpeech` plugins are present and off by default. `UWidget::SetAccessibleText` is absent. A live screen-reader run was not executed in this staging pass. |
| 5.8.4 | The same UMG properties and the same experimental plugins are present. A live screen-reader run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` yields an empty Slate accessibility tree, which looks like a labelling bug.
- 5.8.4: do not pull 5.8-only inspector toolsets into this proof.
- Both pins: leaving `AccessibleBehavior` at `NotAccessible` on a focusable control silently drops the widget from the screen reader.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/UMG/Public/Components/Widget.h`, `SlateWrapperTypes.h`, `Engine/Plugins/Experimental/SlateScreenReader/`, `Engine/Plugins/Experimental/TextToSpeech/Source/TextToSpeech/Public/TextToSpeechEngineSubsystem.h`.

<!-- skill-contract:end -->
