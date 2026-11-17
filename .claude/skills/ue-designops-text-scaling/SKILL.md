---
name: ue-designops-text-scaling
description: "MUST use when UI text or Slate application scale must be proven with a CCGS_DESIGNOPS TEXTSCALE line. Do not use ResolutionScale as typography; do not invent a GameUserSettings TextScale property or a SubtitleFontSize CVar."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [accessibility-specialist, ui-programmer, ux-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Player-facing UI text scale via official Slate application scale or widget render scale. Complements `ue-ui-accessibility-hud` (subtitle font height and colour-vision preview), `ue-designops-cvd-mode` (CVD settings), and `ue-umg-commonui` (widget structure).

# UI text and application scale

This skill proves a written minimum text or UI scale on one indicated screen or on the Slate application. It is not a subtitle-font proof (`ue-ui-accessibility-hud`) and it is not a colour-vision mode (`ue-designops-cvd-mode`).

Verified on both 5.7.4 and 5.8.4:

- `FSlateApplication::GetApplicationScale() const` and `FSlateApplication::SetApplicationScale(float InScale)` — `InScale` is the ratio SlateUnit / ScreenPixel
- `UWidget::SetRenderScale(FVector2D Scale)` — per-widget render scale, not a typography CVar

`UGameUserSettings` has `SetResolutionScaleNormalized` and related resolution-scale members; those are 3D resolution, not text. A `TextScale` or `UIScale` field was not found on `UGameUserSettings`. A `SubtitleFontSize` CVar was not found. Do not invent them. Persist a player preference in an existing project setting or save already used by the project; do not invent an engine property name.

A visual check needs a real RHI (`-RenderOffScreen` on 5.7.4, never `-nullrhi`). If the written minimum is a font height, measure the indicated text after scale (do not invent a font-size CVar).

Proof line:

`CCGS_DESIGNOPS TEXTSCALE pin=<5.7.4|5.8.4> method=<application|render|both> scale=<float> min=<float> meets=<0|1>`

FAIL if the line is missing, `meets` is 0, `scale` is 0 when a scale-up was required, `SetResolutionScaleNormalized` was used as typography, or a `TextScale` / `SubtitleFontSize` property was invented.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `GetApplicationScale` / `SetApplicationScale` | available | available |
| `UWidget::SetRenderScale(FVector2D)` | available | available |
| `UGameUserSettings` TextScale / UIScale / `SubtitleFontSize` CVar | absent | absent |
| `SetResolutionScaleNormalized` as typography | not valid | not valid |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UI text or Slate application scale must emit `CCGS_DESIGNOPS TEXTSCALE`. Do NOT use it for: subtitle font proofs (`ue-ui-accessibility-hud`), colour-vision modes (`ue-designops-cvd-mode`), or motor/cognitive checks (`ue-designops-motor-cognitive`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the written minimum scale or height, the indicated screen or widget, and whether application scale, widget render scale, or both are required.
3. Confirm `FSlateApplication::GetApplicationScale` / `SetApplicationScale` and `UWidget::SetRenderScale` on this pin. Treat `UGameUserSettings` TextScale / UIScale and `SubtitleFontSize` as NOT SOURCEABLE. Do not use `SetResolutionScaleNormalized` as typography.
4. Apply or read the official scale method. Record `scale` versus `min`. A visual check uses a real RHI (5.7.4 `-RenderOffScreen`, never `-nullrhi`). Do not invent a persistence field on GameUserSettings.
5. Capture `CCGS_DESIGNOPS TEXTSCALE`. FAIL if `meets` is 0 or a forbidden typography API was used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a `TextScale`, `UIScale`, or `SubtitleFontSize` CVar or `UGameUserSettings` field (they were not found).
- NEVER use `SetResolutionScaleNormalized` or other resolution-scale APIs as typography.
- NEVER treat this skill as a subtitle-font or colour-vision proof.

### 4. Definition of Done (evidence required)

- Required evidence: the method used, GetApplicationScale and/or SetRenderScale values, the written minimum, a visual capture if required (with RHI flags), and a `CCGS_DESIGNOPS TEXTSCALE pin=... method=... scale=... min=... meets=...` line.
- FAIL if the line is missing, `meets` is 0, a required scale-up was not applied, resolution scale was used as typography, or a TextScale / SubtitleFontSize property was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Scale used GetApplicationScale/SetApplicationScale and/or SetRenderScale only
- [ ] Written minimum is met (`meets=1`)
- [ ] ResolutionScale was not used as typography
- [ ] No invented TextScale / SubtitleFontSize property
- [ ] 5.7.4 visual proof used -RenderOffScreen (no -nullrhi)
- [ ] `CCGS_DESIGNOPS TEXTSCALE` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `GetApplicationScale` / `SetApplicationScale` and `SetRenderScale(FVector2D)` were found. No GameUserSettings TextScale field and no SubtitleFontSize CVar were found. A live scale session was not executed in this staging pass. |
| 5.8.4 | The same application-scale and render-scale APIs are present, and the same absences hold. A live scale session was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A `-nullrhi` host will not show the scaled UI. Use `-RenderOffScreen`.
- 5.8.4: Same RHI rule: never `-nullrhi` for a visual typography proof.
- Both pins: Subtitle height stays in `ue-ui-accessibility-hud`. Do not persist scale under an invented GameUserSettings name.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- `Engine/Source/Runtime/Slate/Public/Framework/Application/SlateApplication.h`
- `Engine/Source/Runtime/UMG/Public/Components/Widget.h` (`SetRenderScale`)
- `Engine/Source/Runtime/Engine/Classes/GameFramework/GameUserSettings.h` (no TextScale field)

<!-- skill-contract:end -->
