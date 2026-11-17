---
name: plugin-flexible-recoil-patterns
description: "Author weapon recoil with FlexibleRecoilSystem: FRecoilSettings rows (RPM, fire mode, strength ranges, crouch scale, interp, reset), FPatternData points, EUW_RecoilSystem_Editor tab, UDT_Manager row edits. Use when recoil patterns are designed."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, game-designer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin FlexibleRecoilSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [FlexibleRecoilSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [gameplay-programmer, designer]
  content_kinds: [cpp, blueprint, config, texture]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["recoil pattern", "FRecoilSettings", "FPatternData", "RecoilSettings_DT", "EUW_RecoilSystem_Editor", "spray pattern"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `FlexibleRecoilSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/FlexibleRecoilSystem`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# FlexibleRecoilSystem: weapon recoil patterns and settings in DataTables with its editor tab

FlexibleRecoilSystem keeps per-weapon recoil in two DataTables (settings and drawn patterns) and opens an Editor Utility Widget for drawing patterns. The runtime logic is in Blueprints (`BP_RecoilSystem_Manager`, `BP_RecoilSystem_Worker`) and was not read here, so this skill covers the data model and authoring workflow; runtime behaviour must be measured.

## What the plugin contains (read-only analysis)

- `Public/RecoilSettings.h`: `FRecoilSettings : FTableRowBase` grouping `WeaponSettings` (`Firerate_RPM`, `Firemode` uint8, `bPatternAmmoCount`, `AmmoCount`), `Strength` (min/max vertical and horizontal), `Scale` (`Recoil_Scale`, `Recoil_ScaleCrouch`), `Animation` (`bEnableRecoilPattern`, `RecoilPattern_Name` FString, `Recoil_Speed`, interp type/blend exp/steps, reset enable/delay/speed/interp). All defaults are 0.
- `Public/PatternData.h`: `FPatternData : FTableRowBase` with `Brush_Pos`, `Normalized_Pos`, `Recoil_Pos` (`TArray<FVector2D>`).
- `Public/DT_Manager.h` (`UDT_Manager`): `AddRowToDataTable_PatternData`, `AddRowToDataTable_RecoilSettings`, `RemoveRowFromDataTable` - in-memory `UDataTable::AddRow/RemoveRow`, no save, no dirty flag.
- `Source/FRS_Editor/Private/FRS_Editor.cpp`: toolbar command loads `/FlexibleRecoilSystem/Blueprints/EUW_RecoilSystem_Editor` and calls `UEditorUtilitySubsystem::SpawnAndRegisterTab`.
- Content: `RecoilSettings_DT`, `RecoilPattern_DT`, enums `E_WeaponFireMode`, `E_RecoilState` (Blueprint), widgets `W_PatternTab`, `W_RecoilSettings`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `FlexibleRecoilSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Editor module FRS_Editor depends on Blutility (Editor Utility Widgets). |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A weapon needs a learnable spray pattern or tuned recoil.
- Recoil data is reviewed or migrated into project tables.

## When not to use

Camera shake and animation-only kick (`ue-cpp-animation-system`), weapon damage tables (`ue-cpp-data-assets-tables`).

## Workflow

1. Copy the two plugin DataTables into the project content (never edit the plugin copies) and point the manager at the copies.
2. Write one settings row per weapon: RPM, fire mode, strength min/max, crouch scale, and reset values; leave nothing at the 0 default by accident.
3. Draw the pattern in the editor tab and save the pattern table explicitly; rows added through `UDT_Manager` exist only in memory until the asset is saved.
4. Match `RecoilPattern_Name` (FString) to the pattern row name exactly; a typo silently gives no pattern.
5. Measure runtime behaviour: fire a full magazine at a wall in PIE and capture the hit points; compare with the drawn pattern.
6. Keep fire mode values aligned with `E_WeaponFireMode` (the C++ field is a raw uint8).

## Verify

- Settings table export (CSV/JSON) shows no zero RPM or strength rows.
- Spray capture of a full magazine matches the drawn pattern within the agreed tolerance.

## Gotchas found in the plugin

- `UDT_Manager` edits are lost on editor restart unless the table is saved.
- Pattern links by FString name, not by row handle.
- Runtime logic is Blueprint-only; not reviewed here.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Data Driven Gameplay Elements (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.7)
- [Data Driven Gameplay Elements (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/FlexibleRecoilSystem/` (read-only; never copied into the project)

## Related skills

- `ue-cpp-data-assets-tables`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when weapon recoil settings or spray patterns are authored with FlexibleRecoilSystem. Do NOT use it for: Camera shake and animation-only kick (`ue-cpp-animation-system`), weapon damage tables (`ue-cpp-data-assets-tables`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Copy both DataTables into project content.
3. Fill one settings row per weapon with no accidental zeros.
4. Draw and explicitly save patterns; match pattern names.
5. Measure a full-magazine spray in PIE against the drawn pattern.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER edit the plugin's own DataTables; use project copies.
- NEVER call the `UDT_Manager` functions at runtime in a shipping build expecting persistence.
- NEVER ship this `licencja_nieznana` plugin in a product build without clearance.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the exported settings table, the saved pattern table, and the spray capture compared with the drawn pattern.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Project copies of both tables
- [ ] No accidental zero values
- [ ] Pattern names match
- [ ] Spray capture matches pattern

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `FlexibleRecoilSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Editor module FRS_Editor depends on Blutility (Editor Utility Widgets). |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the editor tab path is hard-coded; moving `EUW_RecoilSystem_Editor` breaks the toolbar button.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) FlexibleRecoilSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Data Driven Gameplay Elements (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.7)
- [Data Driven Gameplay Elements (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
