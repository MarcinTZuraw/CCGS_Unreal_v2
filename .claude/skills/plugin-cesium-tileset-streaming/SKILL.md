---
name: plugin-cesium-tileset-streaming
description: "MUST use when ACesium3DTileset streams 3D Tiles: source (ion asset or URL), access tokens kept out of the repo, MaximumScreenSpaceError, cache, culling, physics/nav collision, load progress and failure handling."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, performance-analyst, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin CesiumForUnreal (Apache-2.0) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [CesiumForUnreal]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [designer, qa]
  content_kinds: [level, config]
  engine_574: "plugin installed (2.27.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.29.1); workflow NOT ASSESSED until run"
  trigger_keywords: ["Cesium", "3D Tiles", "ACesium3DTileset", "Cesium ion", "access token", "screen space error", "tile cache", "physics meshes"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `CesiumForUnreal`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Cesium for Unreal: 3D Tiles streaming, ion tokens, quality and collision cost

A tileset streams geometry from Cesium ion or a URL as the camera moves. Quality, memory and collision cost are set per tileset, and tokens for ion or other services must not end up in the repository. Cesium for Unreal is Apache-2.0 (Cesium GS, Inc.; LICENSE in the plugin folder). Streamed data (Cesium ion, Google Photorealistic 3D Tiles, Bing) has its own terms and attribution requirements, separate from the plugin licence.

## What the plugin contains (read-only analysis)

- `Cesium3DTileset.h`: `ETilesetSource` (`FromCesiumIon`, `FromUrl`), `Url`, `IonAssetID`, `IonAccessToken`, `GetCesiumIonServer`, `RequestHeaders` (`TMap<FString,FString>`), `MaximumScreenSpaceError` 16.0, `MaximumCachedBytes` 256 MB, `PreloadAncestors`, `PreloadSiblings`, `ForbidHoles`, `EnableFrustumCulling`, `CanEnableOcclusionCulling`, `CreatePhysicsMeshes` true, `CreateNavCollision` false, `LoadProgress`, `OnTilesetLoaded`, `SuspendUpdate`, `LogSelectionStats`.
- `CesiumIonServer.h`: data asset holding `DefaultIonAccessToken` and `DefaultIonAccessTokenId`; `CesiumRuntimeSettings.h` notes that tokens are now configured on CesiumIonServer data assets.
- `Cesium3DTilesetLoadFailureDetails.h` and `CesiumRasterOverlayLoadFailureDetails.h` describe load failures; `CesiumCreditSystem.h` shows data attributions.
- Tile cache and request behaviour are per tileset; editor updates controlled by `UpdateInEditor` and `UnloadEditorTilesInPlayMode`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Cesium for Unreal 2.27.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Cesium for Unreal 2.29.1 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Cesiumfo5b7c98b8073cV11/`. Public header list identical to the 5.7 copy (compared 2026-11-17); depends on the SunPosition and Water engine plugins. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Terrain, cities or photogrammetry stream as 3D Tiles.
- Tileset quality, memory or collision cost is tuned or a streaming bug is debugged.

## When not to use

georeferencing (`plugin-cesium-georeference-origin`), overlays and metadata (`plugin-cesium-overlays-metadata`).

## Workflow

1. Choose the source: ion asset ID or URL; store tokens in a `CesiumIonServer` asset or request headers filled at runtime from environment or a local config that is git-ignored (follow the project.local.yaml pattern), never in a committed asset.
2. Keep attribution on screen where the data provider requires it (credit system), and record the provider terms with the asset licence tag.
3. Set `MaximumScreenSpaceError` per platform (higher number = lower detail) and `MaximumCachedBytes` within the memory budget.
4. Enable `CreatePhysicsMeshes` only where gameplay needs collision; enable `CreateNavCollision` only for navmesh generation on that tileset.
5. Bind `OnTilesetLoaded` and read `LoadProgress` for loading screens; handle load failures with the failure details and show a clear message.
6. Capture memory, frame time and loaded-tile stats (`LogSelectionStats`) on a fixed camera path at two quality settings.

## Verify

- A grep of the repository finds no ion token or API key; tokens come from a git-ignored local file or environment.
- Fixed camera path capture shows frame time and memory inside budget at the chosen screen space error.

## Gotchas found in the plugin

- A token saved in a CesiumIonServer asset gets committed with the content.
- Physics meshes on photogrammetry cost memory and cook time.
- Very low screen space error explodes requests and memory.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Large World Coordinates (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.7)
- [Large World Coordinates (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/` (read-only; never copied into the project)

## Related skills

- `plugin-cesium-georeference-origin`
- `ue-world-perf-budgets`
- `ue-frame-budget-gates`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an ACesium3DTileset is configured, tuned or debugged. Do NOT use it for: georeferencing (`plugin-cesium-georeference-origin`), overlays and metadata (`plugin-cesium-overlays-metadata`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Choose source; keep tokens out of committed assets.
3. Keep provider attribution.
4. Set screen space error and cache per platform.
5. Enable collision and nav only where needed.
6. Handle load progress/failure and capture stats.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Cesium for Unreal is installed for both pins (2.27.0 on 5.7.4, 2.29.1 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER commit ion access tokens, Google or Bing keys, or request headers carrying secrets.
- NEVER remove required data attributions.
- NEVER enable physics or nav collision on every tileset by default.
- NEVER ship streamed third-party data in P.P. without checking its terms.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the tileset settings table, the token storage method with a clean repository grep, and the camera-path capture with memory and frame time.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Source chosen
- [ ] Tokens outside the repo
- [ ] Attribution kept
- [ ] Quality per platform
- [ ] Collision only where needed
- [ ] Load failures handled

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Cesium for Unreal 2.27.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Cesium for Unreal 2.29.1 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Cesiumfo5b7c98b8073cV11/`. Public header list identical to the 5.7 copy (compared 2026-11-17); depends on the SunPosition and Water engine plugins. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: editor tiles keep loading while editing unless `UpdateInEditor` is off; this can mask in-game streaming problems.
- 5.8.4: same public API on 2.29.1; check release notes of the plugin for behaviour changes before relying on 5.7 results.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) CesiumForUnreal tagged `Apache-2.0`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Large World Coordinates (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.7)
- [Large World Coordinates (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.8)
<!-- skill-contract:end -->
