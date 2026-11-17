---
name: plugin-cesium-overlays-metadata
description: "MUST use when Cesium tilesets get raster overlays (ion, WMS/WMTS/TMS, URL template, Bing, Google, GeoJSON, polygon), are clipped with cartographic polygons or tile excluders, or when feature metadata is picked or styled."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, tools-programmer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin CesiumForUnreal (Apache-2.0) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [CesiumForUnreal]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [designer, programming]
  content_kinds: [level, blueprint, material]
  engine_574: "plugin installed (2.27.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.29.1); workflow NOT ASSESSED until run"
  trigger_keywords: ["Cesium", "raster overlay", "GeoJSON", "polygon clipping", "metadata picking", "feature ID", "tile excluder", "cartographic polygon"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `CesiumForUnreal`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Cesium for Unreal: raster overlays, polygon clipping, GeoJSON and feature metadata

Overlays drape imagery or vector data on tilesets; cartographic polygons cut holes where authored levels replace streamed terrain; metadata libraries read per-feature properties for picking or styling. Cesium for Unreal is Apache-2.0 (Cesium GS, Inc.; LICENSE in the plugin folder). Streamed data (Cesium ion, Google Photorealistic 3D Tiles, Bing) has its own terms and attribution requirements, separate from the plugin licence.

## What the plugin contains (read-only analysis)

- Overlay components: `UCesiumIonRasterOverlay` (`IonAssetID`, `IonAccessToken`), `UCesiumWebMapServiceRasterOverlay`, `UCesiumWebMapTileServiceRasterOverlay`, `UCesiumTileMapServiceRasterOverlay`, `UCesiumUrlTemplateRasterOverlay`, `UCesiumBingMapsRasterOverlay`, `UCesiumGoogleMapTilesRasterOverlay`, `UCesiumAzureMapsRasterOverlay`, `UCesiumGeoJsonDocumentRasterOverlay`, `UCesiumVectorTilesRasterOverlay`, `UCesiumPolygonRasterOverlay`, `UCesiumDebugColorizeTilesRasterOverlay`.
- Clipping: `ACesiumCartographicPolygon` used by `UCesiumPolygonRasterOverlay`; `UCesiumTileExcluder` for custom exclusion.
- GeoJSON: `UCesiumLoadGeoJsonDocumentFromIonAsyncAction`, `UCesiumLoadGeoJsonDocumentFromUrlAsyncAction`, document/object/feature/polygon blueprint libraries and iterators.
- Metadata: `UCesiumMetadataPickingBlueprintLibrary`, `UCesiumPrimitiveFeaturesBlueprintLibrary`, feature ID set/attribute/texture libraries, property table/texture/attribute libraries, `UCesiumFeaturesMetadataComponent`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Cesium for Unreal 2.27.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Cesium for Unreal 2.29.1 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Cesiumfo5b7c98b8073cV11/`. Public header list identical to the 5.7 copy (compared 2026-11-17); depends on the SunPosition and Water engine plugins. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Imagery or map data must appear on streamed terrain.
- Authored levels replace part of the streamed world.
- Clicking a building must read its properties.

## When not to use

tileset streaming settings (`plugin-cesium-tileset-streaming`), generic material work (`ue-material-graph-effects`).

## Workflow

1. Pick the overlay type by data source and record its licence and attribution requirement; keep any API keys outside committed assets.
2. For authored areas, draw `ACesiumCartographicPolygon` splines around them and add a polygon overlay that clips the tileset; check edges at ground level.
3. Load GeoJSON with the async actions and iterate features with the libraries; validate the coordinate system before placing actors.
4. For picking, trace against the tileset and read feature IDs then property table values through the metadata libraries; handle missing properties.
5. Limit overlay count and resolution per tileset to stay within texture memory.
6. Capture before/after screenshots and a log of picked feature properties.

## Verify

- Screenshots show overlays and clipped areas without seams at ground level.
- Picking log lists feature IDs and properties for test points, including a missing-property case.

## Gotchas found in the plugin

- Overlays from commercial providers have usage terms and key limits.
- Clipping polygons that do not reach the ground leave gaps.
- Property names differ between datasets; hard-coded names fail silently.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Large World Coordinates (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.7)
- [Large World Coordinates (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/` (read-only; never copied into the project)

## Related skills

- `plugin-cesium-tileset-streaming`
- `plugin-cesium-georeference-origin`
- `ue-material-graph-effects`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Cesium raster overlays, polygon clipping, GeoJSON or feature metadata are used. Do NOT use it for: tileset streaming settings (`plugin-cesium-tileset-streaming`), generic material work (`ue-material-graph-effects`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Choose overlay by source; keep keys outside assets.
3. Clip authored areas with cartographic polygons.
4. Load and validate GeoJSON.
5. Pick features and read properties safely.
6. Limit overlays and capture evidence.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Cesium for Unreal is installed for both pins (2.27.0 on 5.7.4, 2.29.1 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER commit overlay API keys or tokens.
- NEVER ship provider imagery without checking its terms and attribution.
- NEVER assume a metadata property exists without a fallback.
- NEVER copy Cesium source into P.P. without its Apache-2.0 notice.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the overlay list with data licences, clipping screenshots, and the picking log.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Overlay source and licence recorded
- [ ] Keys outside the repo
- [ ] Clipping verified at ground level
- [ ] GeoJSON validated
- [ ] Picking handles missing properties

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Cesium for Unreal 2.27.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Cesium for Unreal 2.29.1 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Cesiumfo5b7c98b8073cV11/`. Public header list identical to the 5.7 copy (compared 2026-11-17); depends on the SunPosition and Water engine plugins. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: polygon overlays need the polygon actors loaded; in sub-levels, missing actors mean no clipping.
- 5.8.4: same public API on 2.29.1; check release notes of the plugin for behaviour changes before relying on 5.7 results.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) CesiumForUnreal tagged `Apache-2.0`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Large World Coordinates (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.7)
- [Large World Coordinates (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.8)
<!-- skill-contract:end -->
