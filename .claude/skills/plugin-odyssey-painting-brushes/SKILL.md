---
name: plugin-odyssey-painting-brushes
description: "Use when artists paint textures or concept art inside Unreal with Odyssey: raster/vector layer stacks, brush assets (UOdysseyBrush, brush shape/colour proxies), stylus input, palettes, and exporting results as textures."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [art-director, technical-artist, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin Odyssey (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [Odyssey]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [art, tools]
  content_kinds: [texture, blueprint]
  engine_574: "plugin installed (4.6.57); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (5.0.58); workflow NOT ASSESSED until run"
  trigger_keywords: ["Odyssey", "painting in Unreal", "brush", "layer stack", "stylus", "texture painting"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `Odyssey`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Odyssey: painting textures in the editor with brushes, layers and stylus input

Odyssey adds a painting application to the editor. It saves round trips to external tools, but brushes are Blueprint assets and paintings are project assets, so they need naming, licence tags and export rules.

## What the plugin contains (read-only analysis)

- `UOdysseyBrush`, `OdysseyBrushAssetBase` (stroke data: `GetCanvasWidth`, `GetCurrentStrokePointIndex`, `GetDeltaPosition`), brush proxies (`OdysseyBrushShape::GenerateCirclePoints`, `OdysseyBrushColor` CMYK/HSL helpers, `OdysseyBrushTransform`).
- Layer stacks (`UOdysseyLayerStack`, `UOdysseyAnimationLayerImageRaster::SetIsAlphaLocked`, vector layers `SetIsWireframe`), `UOdysseyLayerStackFunctionLibrary` (`SortLayers`, `FilterTopmostLayers`), palettes.
- Almost all modules are Editor type (Win64, Mac); runtime modules are `OdysseyCore`, `OdysseyAnimation`, `OdysseyLayerStack`, `OdysseyPalette`, `OdysseyRendering`, and the Epos sequence/track modules. Depends on Paper2D, StylusInput, MovieRenderPipeline, SequencerScripting, ControlRig and more.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Odyssey (Praxinos) 4.6.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Odyssey (Praxinos) 5.0.58 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Odysseyf3773c20b462V3/`. Header comparison with 5.7 (2026-11-17): the 5.8 copy drops the public `OdysseyPainterEditorRasterDrawingTool.h` header; everything else matches by name. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Concept, texture or 2D art is painted inside the editor.

## When not to use

2D animation (`plugin-odyssey-2d-animation-flipbooks`), storyboards (`plugin-odyssey-storyboard-animatics`).

## Workflow

1. Agree canvas size, colour model and bit depth per asset type before painting.
2. Keep custom brushes in one folder with their own licence tag.
3. Paint in layer stacks; export to a texture asset for use, keeping the source painting.
4. Name and tag exported textures like any other texture (compression, sRGB, LOD group).
5. Check pressure with the stylus actually used.

## Verify

- Export list with texture settings and source links.

## Gotchas found in the plugin

- Large canvases in high bit depth use a lot of editor memory.
- Imported brushes may carry third-party licences.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2/` (read-only; never copied into the project)

## Related skills

- `plugin-odyssey-2d-animation-flipbooks`
- `ue-asset-pipeline`
- `asset-audit`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Odyssey paints textures. Do NOT use it for: 2D animation (`plugin-odyssey-2d-animation-flipbooks`), storyboards (`plugin-odyssey-storyboard-animatics`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Agree canvas size, colour model and bit depth per asset type before painting.
3. Keep custom brushes in one folder with their own licence tag.
4. Paint in layer stacks.
5. Name and tag exported textures like any other texture (compression, sRGB, LOD group).
6. Check pressure with the stylus actually used.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Odyssey (Praxinos) is installed for both pins (4.6.57 on 5.7.4, 5.0.58 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship a painting source asset when only the texture is needed.
- NEVER use brushes of unknown origin in P.P. content.
- NEVER skip texture settings on export.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: export list on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Canvas spec
- [ ] Brush folder
- [ ] Export kept separate
- [ ] Texture settings
- [ ] Stylus check

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Odyssey (Praxinos) 4.6.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Odysseyb3bb18e4ae3fV2/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Odyssey (Praxinos) 5.0.58 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Odysseyf3773c20b462V3/`. Header comparison with 5.7 (2026-11-17): the 5.8 copy drops the public `OdysseyPainterEditorRasterDrawingTool.h` header; everything else matches by name. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Odyssey 4.6.57.
- 5.8.4: Odyssey 5.0.58; raster drawing tool header no longer public.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) Odyssey tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
