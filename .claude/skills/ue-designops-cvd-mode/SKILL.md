---
name: ue-designops-cvd-mode
description: "MUST use when a player-facing colour-vision-deficiency mode must be persisted and applied with a CCGS_DESIGNOPS CVDMODE line. Do not invent r.ColorVisionDeficiency CVars; do not redo the HUD preview proof in ue-ui-accessibility-hud."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [accessibility-specialist, ui-programmer, ux-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Persisted player CVD mode applied through the official colour-vision API. Complements `ue-ui-accessibility-hud` (one-shot HUD preview and subtitle font), `ue-designops-text-scaling` (typography scale), and `ux-design` (settings flow).

# Player colour-vision-deficiency mode

This skill implements or checks a player setting that stores an `EColorVisionDeficiency` value and a severity, applies it at start and on change, and can be read back. It is not the HUD preview pass in `ue-ui-accessibility-hud`.

Verified on both 5.7.4 and 5.8.4:

- `UWidgetBlueprintLibrary::SetColorVisionDeficiencyType(EColorVisionDeficiency Type, float Severity, bool CorrectDeficiency, bool ShowCorrectionWithDeficiency)`
- Enum `EColorVisionDeficiency` in `SlateCore` `RenderingCommon.h`: `NormalVision`, `Deuteranope`, `Protanope`, `Tritanope`
- Severity is clamped in the renderer path; a required deficiency must not be stored or applied as `NormalVision` with severity 0

The console-variable pattern `r.ColorVisionDeficiency*` was not found in either official tree — do not invent it. `UGameUserSettings` has no colour-vision property — do not invent one. Persist the enum and severity in an existing project setting or save already used by the project, then apply the official library call after load and when the player changes the setting.

A visual apply needs a real RHI (`-RenderOffScreen` on 5.7.4, never `-nullrhi`).

Proof line:

`CCGS_DESIGNOPS CVDMODE pin=<5.7.4|5.8.4> stored=<NormalVision|Deuteranope|Protanope|Tritanope> applied=<same-enum> severity=<int> persisted=<0|1>`

FAIL if the line is missing, a required stored or applied value is `NormalVision`, `severity` is 0 when a deficiency is required, `persisted` is 0, or `r.ColorVisionDeficiency*` was treated as a CVar.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `SetColorVisionDeficiencyType`, `EColorVisionDeficiency` | available | available |
| `r.ColorVisionDeficiency*` as a CVar | absent | absent |
| Built-in `UGameUserSettings` CVD field | absent — do not invent | absent — do not invent |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a player-facing colour-vision-deficiency mode must be stored, applied and emit `CCGS_DESIGNOPS CVDMODE`. Do NOT use it for: the one-shot HUD preview and subtitle-font proof (`ue-ui-accessibility-hud`), typography scale (`ue-designops-text-scaling`), or screen-reader wiring (`ue-ui-accessibility-screen-reader`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the required `EColorVisionDeficiency` value, the severity (1..10 when a deficiency is required), and the existing project setting or save used to persist it.
3. Confirm `UWidgetBlueprintLibrary::SetColorVisionDeficiencyType` and `EColorVisionDeficiency` on this pin. Treat `r.ColorVisionDeficiency*` and any GameUserSettings CVD field as NOT SOURCEABLE.
4. Read the stored value, apply the official library call (real RHI; 5.7.4 `-RenderOffScreen`, never `-nullrhi`), and confirm the applied enum matches the stored one. Do not invent a persistence property name.
5. Capture `CCGS_DESIGNOPS CVDMODE`. FAIL if a required mode is `NormalVision`, `severity` is 0, or `persisted` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a `r.ColorVisionDeficiency*` console variable; it was not found in either official tree.
- NEVER invent a `UGameUserSettings` colour-vision property.
- NEVER use this skill as a substitute for `ue-ui-accessibility-hud` subtitle or remapping-screen proofs.

### 4. Definition of Done (evidence required)

- Required evidence: the storage path, stored and applied enum values, severity, RHI flags for a visual apply, and a `CCGS_DESIGNOPS CVDMODE pin=... stored=... applied=... severity=... persisted=...` line.
- FAIL if the line is missing, a required stored or applied value is `NormalVision`, `severity` is 0 when a deficiency is required, `persisted` is 0, or a forbidden CVar / GameUserSettings field was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Apply used SetColorVisionDeficiencyType only
- [ ] Stored and applied enums match, and a required mode is not NormalVision
- [ ] severity is in 1..10 when a deficiency is required
- [ ] persisted=1 using an existing project setting or save
- [ ] No r.ColorVisionDeficiency CVar was invented
- [ ] 5.7.4 visual apply used -RenderOffScreen (no -nullrhi)
- [ ] `CCGS_DESIGNOPS CVDMODE` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `SetColorVisionDeficiencyType` and `EColorVisionDeficiency` were found. `r.ColorVisionDeficiency*` as a CVar was not. No GameUserSettings CVD field was found. A live settings apply was not executed in this staging pass. |
| 5.8.4 | The same official apply API is present, and the same absences hold. A live settings apply was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A HUD preview done under `-nullrhi` is not a mode apply. Use `-RenderOffScreen`.
- 5.8.4: Same RHI rule for a visual apply.
- Both pins: Applying NormalVision with severity 0 is not a deficiency mode. Persistence must already exist in the project; do not invent a GUS field.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- `Engine/Source/Runtime/UMG/Public/Blueprint/WidgetBlueprintLibrary.h`
- `Engine/Source/Runtime/SlateCore/Public/Rendering/RenderingCommon.h`
- `Engine/Source/Runtime/Engine/Classes/GameFramework/GameUserSettings.h` (no CVD field)

<!-- skill-contract:end -->
