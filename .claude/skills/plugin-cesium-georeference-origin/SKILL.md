---
name: plugin-cesium-georeference-origin
description: "MUST use when a level is placed on the globe with Cesium: ACesiumGeoreference origin, UCesiumGlobeAnchorComponent on actors, UCesiumOriginShiftComponent, Cesium sub-levels and ECEF/longitude-latitude-height transforms."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, engine-programmer, level-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin CesiumForUnreal (Apache-2.0) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [CesiumForUnreal]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [designer, programming]
  content_kinds: [level, cpp, blueprint]
  engine_574: "plugin installed (2.27.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.29.1); workflow NOT ASSESSED until run"
  trigger_keywords: ["Cesium", "georeference", "globe anchor", "ECEF", "longitude latitude height", "origin shift", "sub-level", "large world"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `CesiumForUnreal`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Cesium for Unreal: georeference, globe anchors, origin shifting and geo sub-levels

Cesium ties Unreal coordinates to the Earth through one `ACesiumGeoreference` per level. Actors that must stay at a geographic position carry a globe anchor, and large travel needs origin shifting or Cesium sub-levels so precision stays usable. Cesium for Unreal is Apache-2.0 (Cesium GS, Inc.; LICENSE in the plugin folder). Streamed data (Cesium ion, Google Photorealistic 3D Tiles, Bing) has its own terms and attribution requirements, separate from the plugin licence.

## What the plugin contains (read-only analysis)

- `CesiumGeoreference.h`: `ACesiumGeoreference` with `GetOriginLongitudeLatitudeHeight`, `GetOriginEarthCenteredEarthFixed`/`SetOriginEarthCenteredEarthFixed`, `GetOriginPlacement`, `GetScale`, `GetEllipsoid`/`SetEllipsoid`, transforms `ComputeUnrealToEarthCenteredEarthFixedTransformation`, `ComputeEastSouthUpToUnrealTransformation`, `PlaceGeoreferenceOriginHere`, `CreateSubLevelHere`, static `GetDefaultGeoreference`/`GetDefaultGeoreferenceForActor`; events `OnGeoreferenceUpdated`, `OnEllipsoidChanged`.
- `CesiumGlobeAnchorComponent.h`: `MoveToLongitudeLatitudeHeight`, `MoveToEarthCenteredEarthFixedPosition`, `GetLongitudeLatitudeHeight`, `SnapToEastSouthUp`, `SnapLocalUpToEllipsoidNormal`, `SetAdjustOrientationForGlobeWhenMoving`, `SetTeleportWhenUpdatingTransform`, `SetDetectTransformChanges`, `SetGeoreference`.
- `CesiumOriginShiftComponent.h`: `ECesiumOriginShiftMode` (`Disabled`, `SwitchSubLevelsOnly` default, and modes that move the georeference origin), `GetMode`/`SetMode`.
- `CesiumSubLevelComponent.h` / `CesiumSubLevelSwitcherComponent.h`: sub-levels with `GetEnabled`/`SetEnabled` and `GetLoadRadius`/`SetLoadRadius`; `GlobeAwareDefaultPawn.h` for a pawn that follows the globe.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Cesium for Unreal 2.27.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Cesium for Unreal 2.29.1 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Cesiumfo5b7c98b8073cV11/`. Public header list identical to the 5.7 copy (compared 2026-11-17); depends on the SunPosition and Water engine plugins. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A level, city or flight area must sit at real coordinates.
- Players travel far enough that floating-point precision or sub-level switching matters.

## When not to use

World Partition streaming of non-geographic worlds (`ue-world-wp-streaming`), tileset loading and cost (`plugin-cesium-tileset-streaming`).

## Workflow

1. Keep exactly one georeference per persistent level; set its origin with `PlaceGeoreferenceOriginHere` or explicit longitude/latitude/height near the play area.
2. Add a globe anchor to every actor that must stay at a geographic position; move such actors with `MoveToLongitudeLatitudeHeight` instead of raw transforms when coordinates come from data.
3. Decide orientation behaviour: keep `AdjustOrientationForGlobeWhenMoving` on for vehicles moving long distances; snap to East-South-Up for placed props.
4. For large travel, add `UCesiumOriginShiftComponent` to the pawn and choose the mode; use Cesium sub-levels with load radii for authored areas at different places.
5. Never change the georeference origin during multiplayer play without a plan for all clients; origin moves change Unreal positions.
6. Log the georeference origin and a few anchored actor coordinates at startup and after a long flight to prove precision and placement.

## Verify

- Startup and post-travel logs show the same longitude/latitude/height for anchored actors within tolerance.
- Sub-levels load and unload at their configured radii.

## Gotchas found in the plugin

- Two georeferences in one world fight over placement.
- Moving an anchored actor with a plain transform while detection is off desynchronises its stored coordinates.
- Origin shifting breaks naive multiplayer position replication.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Large World Coordinates (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.7)
- [Large World Coordinates (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/` (read-only; never copied into the project)

## Related skills

- `ue-world-wp-streaming`
- `plugin-cesium-tileset-streaming`
- `ue-cpp-level-streaming`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a level is georeferenced with Cesium, actors are globe-anchored, or origin shifting/sub-levels are set up. Do NOT use it for: World Partition streaming of non-geographic worlds (`ue-world-wp-streaming`), tileset loading and cost (`plugin-cesium-tileset-streaming`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. One georeference per level with an explicit origin.
3. Globe anchors on geographic actors.
4. Choose orientation behaviour.
5. Origin shift or sub-levels for long travel.
6. Log origin and anchored coordinates.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Cesium for Unreal is installed for both pins (2.27.0 on 5.7.4, 2.29.1 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER place more than one georeference in a persistent level.
- NEVER shift the origin in multiplayer without handling every client.
- NEVER hard-code ECEF numbers without stating the ellipsoid used.
- NEVER copy Cesium source into P.P. without its Apache-2.0 notice.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the georeference origin values, the list of anchored actors, and startup/post-travel coordinate logs.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Single georeference
- [ ] Anchors on geographic actors
- [ ] Orientation mode chosen
- [ ] Long-travel strategy chosen
- [ ] Coordinate logs captured

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Cesium for Unreal 2.27.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Cesium for Unreal 2.29.1 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Cesiumfo5b7c98b8073cV11/`. Public header list identical to the 5.7 copy (compared 2026-11-17); depends on the SunPosition and Water engine plugins. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `GetDefaultGeoreference` creates one if missing; a missing actor in a sub-level can silently spawn a second georeference.
- 5.8.4: same public API on 2.29.1; check release notes of the plugin for behaviour changes before relying on 5.7 results.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) CesiumForUnreal tagged `Apache-2.0`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Large World Coordinates (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.7)
- [Large World Coordinates (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.8)
<!-- skill-contract:end -->
