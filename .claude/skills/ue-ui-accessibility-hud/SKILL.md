---
name: ue-ui-accessibility-hud
description: "MUST use when colour-vision deficiency preview, subtitle font size or remapping-screen accessibility must be proven with a CCGS_UI A11Y_HUD line. No invented r.ColorVisionDeficiency CVars; not for Enhanced Input or subtitles."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [accessibility-specialist, ui-programmer, ux-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UMG, Slate, SlateCore, CommonUI, ModelViewViewModel, localization commandlets, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Accessibility (vision simulation, subtitle font, remapping UI a11y). Complements `ue-ui-accessibility-screen-reader` (labels/TTS), `ue-audio-subtitles` (caption plugin timing), and `ue-enhanced-input` (the remap logic itself).

# Colour-vision, subtitle font, and remapping-screen accessibility

This is the visual and HUD accessibility pass. It does not author Enhanced Input mapping contexts and it does not replace `ue-audio-subtitles`.

Colour vision (both pins). The console-variable pattern `r.ColorVisionDeficiency*` was not found in either official tree — do not invent it. Apply a deficiency preview through:

- `UWidgetBlueprintLibrary::SetColorVisionDeficiencyType(EColorVisionDeficiency Type, float Severity, bool CorrectDeficiency, bool ShowCorrectionWithDeficiency)`
- `FSlateRenderer::SetColorVisionDeficiencyType` (RHI implementation clamps severity to 0..10)
- Enum `EColorVisionDeficiency` in `SlateCore` `RenderingCommon.h`: `NormalVision`, `Deuteranope`, `Protanope`, `Tritanope`

Editor-only style settings (`ColorVisionDeficiencyPreviewType`, `ColorVisionDeficiencySeverity`) exist for the editor; a game proof uses the UMG library / renderer call and a real RHI (`-RenderOffScreen` on 5.7.4, never `-nullrhi`).

Subtitle font and enable flag (engine, both pins) — size is not a `SubtitleFontSize` CVar (that token was not found):

- `UEngine::bSubtitlesEnabled`, `bSubtitlesForcedOff`
- `UEngine::GetSubtitleFont()` used by `FSubtitleManager` (`DisplaySubtitles`, `TrimRegionToSafeZone`, `SplitLinesToSafeZone`). A null font already logs that subtitles will not render.
- Prove a configured `UFont` with a measured `GetMaxCharHeight()` that meets the written minimum.

The Subtitles and Closed Captions plugin is optional here and pin-specific: on 5.7.4 it lives under `Engine/Plugins/Experimental/SubtitlesAndClosedCaptions/` (experimental); on 5.8.4 it moved to `Engine/Plugins/SubtitlesAndClosedCaptions/` (Beta) and lists 5.8-only `ViewportWidgetOverlay` as a dependency. Do not require `ViewportWidgetOverlay` on 5.7.4. Timing and SoundBase hooks stay in `ue-audio-subtitles`.

Remapping UI (accessibility of the screen, not the input system): the remapping menu, if present, is a `UCommonActivatableWidget` with accessible text, a non-null `GetDesiredFocusTarget()`, and readable `UCommonActionWidget` / `UCommonBoundActionBar` labels. Keybind data and mapping contexts stay in `ue-enhanced-input`.

Proof line:

`CCGS_UI A11Y_HUD pin=<5.7.4|5.8.4> cvd=<NormalVision|Deuteranope|Protanope|Tritanope> severity=<int> subtitle_font=<0|1> subtitle_enabled=<0|1>`

FAIL if the line is missing, if a required deficiency preview is still `NormalVision` or `severity` is 0, if `subtitle_font` is 0 while subtitles are enabled, or if `r.ColorVisionDeficiency*` was treated as a CVar.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `SetColorVisionDeficiencyType`, `EColorVisionDeficiency` | available | available |
| `r.ColorVisionDeficiency*` as a CVar | absent | absent |
| `GetSubtitleFont`, `bSubtitlesEnabled` | available | available |
| Subtitles and Closed Captions plugin | Experimental path | Beta path; depends on 5.8-only `ViewportWidgetOverlay` |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when colour-vision deficiency preview, subtitle font sizing, or the accessibility of a remapping screen must emit `CCGS_UI A11Y_HUD`. Do NOT use it for: screen-reader / TTS wiring (`ue-ui-accessibility-screen-reader`), caption plugin timing (`ue-audio-subtitles`), or Enhanced Input / GAS remap logic (`ue-enhanced-input`, `ue-gas-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the required `EColorVisionDeficiency` value and severity (1..10), the written minimum subtitle font height, and the remapping widget if one exists.
3. Confirm `UWidgetBlueprintLibrary::SetColorVisionDeficiencyType` and `UEngine::GetSubtitleFont` on this pin. Treat `r.ColorVisionDeficiency*` as NOT SOURCEABLE. Do not require `ViewportWidgetOverlay` on 5.7.4.
4. Apply the deficiency preview through the official library/renderer call (real RHI; 5.7.4 `-RenderOffScreen`, never `-nullrhi`). Confirm `bSubtitlesEnabled` and a non-null subtitle font whose `GetMaxCharHeight()` meets the written minimum. If a remapping screen exists, check accessible text and focus only; do not author mapping contexts.
5. Capture `CCGS_UI A11Y_HUD`. FAIL if a required preview is `NormalVision` or `severity` is 0, or if the subtitle font is missing while subtitles are enabled.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_UI` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a `r.ColorVisionDeficiency*` console variable; it was not found in either official tree.
- NEVER author Enhanced Input mapping contexts or GAS binds in this skill.
- NEVER require 5.8-only `ViewportWidgetOverlay` on 5.7.4, and NEVER redo `ue-audio-subtitles` timing work.
- NEVER invent a `SubtitleFontSize` CVar; measure `GetSubtitleFont()` / `GetMaxCharHeight()`.

### 4. Definition of Done (evidence required)

- Required evidence: the deficiency type and severity actually applied, `bSubtitlesEnabled`, the subtitle font path and `GetMaxCharHeight()` versus the written minimum, remapping-screen a11y notes if any, and a `CCGS_UI A11Y_HUD pin=... cvd=... severity=... subtitle_font=... subtitle_enabled=...` line.
- FAIL if the line is missing, a required preview is `NormalVision` or `severity` is 0, `subtitle_font` is 0 while subtitles are enabled, a `r.ColorVisionDeficiency*` CVar was invented, or Enhanced Input assets were authored here.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Deficiency preview used `SetColorVisionDeficiencyType` (no invented CVar)
- [ ] Required `cvd` is not `NormalVision` and `severity` is in 1..10
- [ ] Subtitle font is non-null when `bSubtitlesEnabled` is true, and height meets the minimum
- [ ] Remapping screen, if present, was checked for labels and focus only
- [ ] 5.7.4 host used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_UI A11Y_HUD` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `SetColorVisionDeficiencyType` and `EColorVisionDeficiency` were found. `r.ColorVisionDeficiency*` as a CVar was not. `GetSubtitleFont` / `bSubtitlesEnabled` are present. The Subtitles and Closed Captions plugin is experimental under the Experimental folder. A live HUD a11y run was not executed in this staging pass. |
| 5.8.4 | The same colour-vision API and engine subtitle font path are present. The Subtitles and Closed Captions plugin is Beta under `Engine/Plugins/SubtitlesAndClosedCaptions/` and lists 5.8-only `ViewportWidgetOverlay`; do not require that overlay on 5.7.4. A live HUD a11y run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a colour-vision proof under `-nullrhi` has no post process to inspect. Do not require `ViewportWidgetOverlay`.
- 5.8.4: enabling the moved captions plugin also pulls `ViewportWidgetOverlay`; keep that off a 5.7.4 project.
- Both pins: typing `r.ColorVisionDeficiencyType` into the console is not a sourced step.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/UMG/Public/Blueprint/WidgetBlueprintLibrary.h`, `Engine/Source/Runtime/SlateCore/Public/Rendering/RenderingCommon.h`, `Engine/Source/Runtime/Engine/Public/SubtitleManager.h`, `Engine/Source/Runtime/SlateRHIRenderer/Private/SlateRHIRenderer.cpp`.

<!-- skill-contract:end -->
