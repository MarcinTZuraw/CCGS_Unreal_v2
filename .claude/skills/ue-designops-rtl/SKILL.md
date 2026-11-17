---
name: ue-designops-rtl
description: "MUST use when right-to-left culture, widget flow or text shaping must be proven with a CCGS_DESIGNOPS RTL line. Prefer SetCurrentLanguage/SetCurrentLocale over SetCurrentCulture; require FullShaping for complex RTL scripts."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [localization-lead, ui-programmer, writer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Right-to-left culture, widget flow direction and text shaping. Complements `localize` (studio string freeze and extract), `ue-ui-string-tables` (FText / UStringTable authoring), and `ue-ui-localization-gather` (GatherText).

# Right-to-left workflow

This skill proves that a named RTL culture and one indicated UI or text block use official flow and shaping APIs. It does not invent translations and it does not run GatherText.

Verified on both 5.7.4 and 5.8.4:

- `FCulture::IsRightToLeft() const`
- `FInternationalization::SetCurrentLanguage`, `SetCurrentLocale`, `GetCurrentCulture` — `SetCurrentCulture` exists but the header warns it is a sledgehammer that also clears asset-group cultures and can stomp Editor/Game user-settings; do not use it as the only culture change
- `EFlowDirectionPreference` on `UWidget` (`FlowDirection.h`): `Inherit`, `Culture`, `LeftToRight`, `RightToLeft`
- `ETextFlowDirection` (`TextLayout.h`): `Auto`, `LeftToRight`, `RightToLeft`, `Culture`
- `ETextShapingMethod` (`FontCache.h`): `Auto`, `KerningOnly`, `FullShaping` — `KerningOnly` is documented as incorrect for complex RTL (for example Arabic); require `FullShaping` or `Auto` (which selects `FullShaping` for RTL) when the indicated text is a complex RTL script
- UMG `FShapedTextOptions` (`TextWidgetTypes.h`) can override shaping and flow on text widgets

Do not invent `FSlateApplication::SetFlowDirection` — that method was not found. A visual RTL check needs a real RHI (`-RenderOffScreen` on 5.7.4, never `-nullrhi`).

Proof line:

`CCGS_DESIGNOPS RTL pin=<5.7.4|5.8.4> culture=<name> rtl=<0|1> flow=<Inherit|Culture|LeftToRight|RightToLeft|na> shaping=<Auto|KerningOnly|FullShaping|na>`

FAIL if the line is missing, `FCulture::IsRightToLeft` is true but widget flow is forced `LeftToRight`, `KerningOnly` is used for a required complex RTL script, `SetCurrentCulture` was the only culture change, or a flow method was invented.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `FCulture::IsRightToLeft`, `SetCurrentLanguage` / `SetCurrentLocale` | available | available |
| `EFlowDirectionPreference`, `ETextFlowDirection`, `ETextShapingMethod`, `FShapedTextOptions` | available | available |
| `FSlateApplication::SetFlowDirection` | absent — do not invent | absent — do not invent |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when right-to-left culture, widget flow or text shaping must emit `CCGS_DESIGNOPS RTL`. Do NOT use it for: string extraction (`localize`, `ue-ui-localization-gather`), string-table authoring (`ue-ui-string-tables`), or VO localization (`ue-designops-vo-loc`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the culture name, the indicated widget or text block, and whether the text is a complex RTL script.
3. Confirm `FCulture::IsRightToLeft`, `SetCurrentLanguage` / `SetCurrentLocale`, `EFlowDirectionPreference`, `ETextFlowDirection` and `ETextShapingMethod` on this pin. Treat `FSlateApplication::SetFlowDirection` as NOT SOURCEABLE. Prefer language/locale setters over `SetCurrentCulture`.
4. Read `IsRightToLeft` for the named culture. Record widget `FlowDirectionPreference` and any `FShapedTextOptions` override. Require `FullShaping` or `Auto` for a complex RTL script. A visual check uses a real RHI (5.7.4 `-RenderOffScreen`, never `-nullrhi`).
5. Capture `CCGS_DESIGNOPS RTL`. FAIL if flow is forced LTR while the culture is RTL, or if `KerningOnly` is used for a required complex RTL script.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `FSlateApplication::SetFlowDirection`; it was not found.
- NEVER use `SetCurrentCulture` as the only culture change (the header warns it clears asset-group cultures and can stomp user-settings).
- NEVER use `ETextShapingMethod::KerningOnly` for a required complex RTL script.
- NEVER invent translations in this skill.

### 4. Definition of Done (evidence required)

- Required evidence: the culture name, `IsRightToLeft` result, widget flow preference, shaping method, RHI flags if a visual check ran, and a `CCGS_DESIGNOPS RTL pin=... culture=... rtl=... flow=... shaping=...` line.
- FAIL if the line is missing, an RTL culture is forced to `LeftToRight` flow, `KerningOnly` is used for a required complex RTL script, `SetCurrentCulture` was the only culture change, or a flow API was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Culture used SetCurrentLanguage/SetCurrentLocale (not SetCurrentCulture alone)
- [ ] IsRightToLeft was read for the named culture
- [ ] Widget flow is not forced LTR when the culture is RTL
- [ ] Complex RTL text uses FullShaping or Auto, not KerningOnly
- [ ] SetFlowDirection was not invented
- [ ] 5.7.4 visual check used -RenderOffScreen (no -nullrhi)
- [ ] `CCGS_DESIGNOPS RTL` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `IsRightToLeft`, language/locale setters, `EFlowDirectionPreference`, `ETextFlowDirection`, `ETextShapingMethod` and `FShapedTextOptions` were found. `FSlateApplication::SetFlowDirection` was not. A live RTL UI session was not executed in this staging pass. |
| 5.8.4 | The same types and the same absence of `SetFlowDirection` were found. A live RTL UI session was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A `-nullrhi` host will not show mirrored layout. Use `-RenderOffScreen`.
- 5.8.4: Same RHI rule for a visual RTL check.
- Both pins: `ETextFlowDirection::Auto` reads the text; `Culture` reads the set culture. Do not assume they are the same. `SetCurrentCulture` is not the default setter.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- `Engine/Source/Runtime/Core/Public/Internationalization/Culture.h`
- `Engine/Source/Runtime/Core/Public/Internationalization/Internationalization.h`
- `Engine/Source/Runtime/SlateCore/Public/Layout/FlowDirection.h`
- `Engine/Source/Runtime/SlateCore/Public/Fonts/FontCache.h`
- `Engine/Source/Runtime/Slate/Public/Framework/Text/TextLayout.h`
- `Engine/Source/Runtime/UMG/Public/Components/TextWidgetTypes.h`

<!-- skill-contract:end -->
