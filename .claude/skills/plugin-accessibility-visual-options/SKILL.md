---
name: plugin-accessibility-visual-options
description: "Plan visual accessibility options with AccessibilityToolkit content: LUT presets (DT_ColourGrading), colour-blind enum, PP_VisualImpairment visibility mode, SDF crosshair, camera settings; engine SetColorVisionDeficiencyType. Use for visual options."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [accessibility-specialist, technical-artist, ux-designer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin AccessibilityToolkit (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [AccessibilityToolkit]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [accessibility, technical-artist, ux-designer]
  content_kinds: [blueprint, material, texture, datatable, widget]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["colour blind", "colour grading LUT", "crosshair", "high visibility mode", "camera settings", "accessibility"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `AccessibilityToolkit`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/AccessibilityToolkit`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# AccessibilityToolkit (visual): colour-vision modes, LUT presets, high-visibility mode, crosshair and camera options

The visual part of the toolkit is a set of Blueprint function libraries, structs and example widgets around one post-process actor: colour-grading LUTs selected from a DataTable, a colour-blind mode enum for developers, a high-visibility mode that recolours chosen meshes, a configurable SDF crosshair and camera options (FOV, shake, head-bob style settings). The engine already provides the core colour-vision simulation and correction, so the toolkit is best used as a menu and data pattern. The plugin is Blueprint content plus an empty C++ module (only `FAccessibilityToolkitModule`); this analysis is based on asset names, folders and sizes - Blueprint graphs (binary `.uasset`) and the bundled vendor PDF were not opened or copied.

## What the plugin contains (read-only analysis)

- `Content/ToolKit/Visual/`: `BP_PostProcessing` (largest asset, the central post-process actor), `BPFL_PostProccessor` (misspelt), `ColourGradingLUT/DT_ColourGrading` + `F_ColourGrading` with ten LUT textures (`lut_Default`, `lut_BlackAndWhite`, `lut_Sephia`, `lut_HarshLight`, `lut_ReducedColours`, `lut_Toon`, ...).
- `Visual/ColourBlindFilters(ForDevs)/E_ColorBlindMode`; `Visual/VisibilityMode/PP_VisualImpairment` with `CustomColours` (`E_CustomColours`, `F_CustomColoursStruct`, `BPFL_CustomColours`) and example widgets for visibility level and toggle.
- `Visual/Crosshair/`: `WBP_Crosshair`, `BPFL_Crosshair`, `F_CrosshairSettings`, `DataTable/DT_Crosshairs` + `F_Crosshairs`, SDF material `M_CrosshairSDF` / `M_CrosshairSDF_Inst` with `TX_Crosshair_DefaultSDF`.
- `Visual/CameraSettings/`: `BPML_CameraSettings`, `F_CameraSettings`, example `BP_CameraSettings`, `WBP_Example_CameraSettings`; global settings struct `Toolkit_Setup/Misc/F_AllToolkitSettingsStruct`, `BPFL_Toolkit_AllSettings`, `Toolkit_GameInstanceParent`.
- Engine (verified in both 5.7.4 and 5.8.4 headers): `UWidgetBlueprintLibrary::SetColorVisionDeficiencyType(Type, Severity, CorrectDeficiency, ShowCorrectionWithDeficiency)` in `Runtime/UMG/Public/Blueprint/WidgetBlueprintLibrary.h`. Licence doubt: the example map ships Epic mannequin assets (`Manny_*`, `Quinn_*`, `SKM_`, `ABP_`) and OpenDyslexic fonts; mannequins fall under Epic's content terms and OpenDyslexic under the SIL Open Font License - neither is covered by the plugin's own (unknown) licence. Use own or separately licensed assets in P.P.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `AccessibilityToolkit` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64 only. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A settings menu needs colour-vision, high-contrast, crosshair or camera-comfort options.
- An accessibility review asks which visual options exist and how they are tested.

## When not to use

Captions, subtitles and audio mixing (`plugin-accessibility-audio-captions`), aim assist and input timing (`plugin-accessibility-input-assists`).

## Workflow

1. List the options against a recognised checklist (colour-blind modes, high-contrast/visibility mode, crosshair size/colour/shape, FOV, camera shake and motion reduction) and mark each as engine, toolkit pattern or own work.
2. Colour vision: use the engine `SetColorVisionDeficiencyType` with Correct = true for player-facing correction; keep the toolkit enum for developer simulation only (the folder is marked "ForDevs").
3. LUT presets: store presets as DataTable rows (name, LUT texture, intensity) like `DT_ColourGrading`, and apply through one post-process volume or actor; never bake a filter into gameplay materials.
4. High-visibility mode: tag gameplay-critical actors (enemies, pickups, hazards) and recolour them with a post-process or overlay material; keep the colour choices player-selectable.
5. Crosshair: drive an SDF crosshair material from a settings struct (size, thickness, colour, outline, opacity) saved per profile.
6. Save all options in one settings object (the toolkit pattern uses a game-instance parent and an all-settings struct) and apply on load.
7. Capture the same scene under each option and review it with the accessibility specialist.

## Verify

- Screenshot set: same scene under each colour-vision mode (simulated and corrected), each LUT, visibility mode on/off, three crosshair presets.
- Settings persist across restart (saved file inspected).

## Gotchas found in the plugin

- The colour-blind folder is labelled for developers: simulation is not correction.
- LUTs reduce contrast in some presets (sepia, dim green) and can hurt readability.
- A post-process high-visibility mode also recolours UI captured in the scene if materials are not separated.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Data Driven Gameplay Elements (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.7)
- [Data Driven Gameplay Elements (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/AccessibilityToolkit/` (read-only; never copied into the project)

## Related skills

- `plugin-accessibility-audio-captions`
- `plugin-accessibility-input-assists`
- `plugin-easyultrawide-camera-fov`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when visual accessibility options (colour vision, LUT presets, visibility mode, crosshair, camera comfort) are planned or built with AccessibilityToolkit content. Do NOT use it for: Captions, subtitles and audio mixing (`plugin-accessibility-audio-captions`), aim assist and input timing (`plugin-accessibility-input-assists`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Map each visual option to engine, toolkit pattern or own work.
3. Use engine colour-vision correction for players and the toolkit enum only for developer simulation.
4. Store LUT presets and crosshair settings in data, applied through one post-process path.
5. Implement a tag-based high-visibility mode with player-chosen colours.
6. Persist all options in one settings object and capture every option in a screenshot set.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER present simulated colour-blind filters as a player accessibility option.
- NEVER ship mannequin or OpenDyslexic assets from this plugin without checking their own licences.
- NEVER hard-code option values in widgets; keep them in data or the settings object.
- NEVER ship a product build with this `licencja_nieznana` plugin; rebuild the pattern as own content.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the option map, the screenshot set per option, the settings file before/after restart, and the accessibility review note.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Options mapped to a checklist
- [ ] Engine correction used for players
- [ ] Presets in data
- [ ] High-visibility colours selectable
- [ ] Screenshot set reviewed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `AccessibilityToolkit` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64 only. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the content was authored for 5.5; open every Blueprint once on 5.7.4 and fix compile warnings before trusting it.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) AccessibilityToolkit tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Data Driven Gameplay Elements (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.7)
- [Data Driven Gameplay Elements (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
