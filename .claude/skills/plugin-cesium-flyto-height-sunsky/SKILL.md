---
name: plugin-cesium-flyto-height-sunsky
description: "MUST use when Cesium moves cameras across the globe (UCesiumFlyToComponent), samples terrain height (SampleHeightMostDetailed), geocodes place names, or lights the scene with ACesiumSunSky."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, world-builder, level-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin CesiumForUnreal (Apache-2.0) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [CesiumForUnreal]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [programming, designer]
  content_kinds: [blueprint, cpp, level]
  engine_574: "plugin installed (2.27.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.29.1); workflow NOT ASSESSED until run"
  trigger_keywords: ["Cesium", "fly to", "UCesiumFlyToComponent", "sample height", "SampleHeightMostDetailed", "Cesium sun sky", "geocoder", "globe pawn"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `CesiumForUnreal`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Cesium for Unreal: fly-to camera moves, height sampling, geocoding and sun/sky

Global navigation needs curved flights rather than straight lerps, ground placement needs height queries against streamed tiles, and lighting needs a sun placed by date and location. Cesium for Unreal is Apache-2.0 (Cesium GS, Inc.; LICENSE in the plugin folder). Streamed data (Cesium ion, Google Photorealistic 3D Tiles, Bing) has its own terms and attribution requirements, separate from the plugin licence.

## What the plugin contains (read-only analysis)

- `CesiumFlyToComponent.h`: `FlyToLocationLongitudeLatitudeHeight`, `FlyToLocationEarthCenteredEarthFixed`, `FlyToLocationUnreal`, `InterruptFlight`, `OnFlightComplete`, `Duration`, `ProgressCurve`, `HeightPercentageCurve`, `RotationToUse`.
- `Cesium3DTileset.h`: `SampleHeightMostDetailed(...)` with `FCesiumSampleHeightMostDetailedCallback`; Blueprint `UCesiumSampleHeightMostDetailedAsyncAction`; results in `CesiumSampleHeightResult.h`.
- `CesiumGeocoderServiceBlueprintLibrary.h`: `UCesiumGeocoderServiceIonGeocoderAsyncAction` and `UCesiumGeocoderServiceResult` (uses Cesium ion).
- `CesiumSunSky.h`: `ACesiumSunSky` with `SkyLight`, `DirectionalLight`, `SkyAtmosphere`, `GlobeAnchor`, `UpdateAtmosphereAtRuntime`, `UseLevelDirectionalLight`, `Elevation`, `Azimuth`, `UseMobileRendering`, `MobileDirectionalLightIntensity`; relies on the SunPosition plugin.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Cesium for Unreal 2.27.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Cesium for Unreal 2.29.1 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Cesiumfo5b7c98b8073cV11/`. Public header list identical to the 5.7 copy (compared 2026-11-17); depends on the SunPosition and Water engine plugins. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Cameras or vehicles move between distant places.
- Actors must be placed on streamed ground.
- Time-of-day lighting must match a real location.

## When not to use

non-geographic time of day (`ue-sky-time-of-day`), camera rigs (`ue-cpp-gameplay-cameras`).

## Workflow

1. Use the fly-to component on the pawn for long moves; tune `Duration` and the height curve so the arc clears terrain; call `InterruptFlight` on player input.
2. Sample heights with `SampleHeightMostDetailed` (or the async action) after tiles are loaded; treat failed samples as data and retry or fall back.
3. Geocoding uses Cesium ion; keep the token out of the repository and handle no-result and network errors.
4. Use one `ACesiumSunSky` per level, anchored to the georeference; decide whether it updates atmosphere at runtime and which directional light it drives.
5. Test a flight between two far points, a batch of height samples and two times of day; record logs and screenshots.

## Verify

- Flight log shows `OnFlightComplete` and no terrain clipping; height sample log includes failures handled.
- Screenshots at two times of day show correct sun direction for the location.

## Gotchas found in the plugin

- Height sampling before tiles load returns failures.
- Two directional lights fight if `UseLevelDirectionalLight` is misconfigured.
- Geocoding needs network and a valid token.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Large World Coordinates (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.7)
- [Large World Coordinates (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/` (read-only; never copied into the project)

## Related skills

- `plugin-cesium-georeference-origin`
- `ue-sky-time-of-day`
- `ue-cpp-gameplay-cameras`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Cesium fly-to, height sampling, geocoding or sun/sky is used. Do NOT use it for: non-geographic time of day (`ue-sky-time-of-day`), camera rigs (`ue-cpp-gameplay-cameras`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Fly-to with tuned duration and interruptible.
3. Sample heights after tiles load; handle failures.
4. Geocode with tokens outside the repo.
5. One sun/sky per level anchored to the globe.
6. Test flight, heights and lighting.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Cesium for Unreal is installed for both pins (2.27.0 on 5.7.4, 2.29.1 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER place actors from height samples without checking the success flag.
- NEVER commit geocoder or ion tokens.
- NEVER add a second sun/sky to the same level.
- NEVER copy Cesium source into P.P. without its Apache-2.0 notice.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the flight test log, the height sample log with failure handling, and the time-of-day screenshots.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Flight interruptible and clears terrain
- [ ] Height samples checked
- [ ] Tokens outside repo
- [ ] Single sun/sky
- [ ] Evidence captured

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Cesium for Unreal 2.27.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Cesiumfo9eaf76ca58f3V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Cesium for Unreal 2.29.1 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Cesiumfo5b7c98b8073cV11/`. Public header list identical to the 5.7 copy (compared 2026-11-17); depends on the SunPosition and Water engine plugins. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `ACesiumSunSky` depends on the SunPosition engine plugin; the plugin descriptor enables it, but a project that disables it breaks the actor.
- 5.8.4: same public API on 2.29.1; check release notes of the plugin for behaviour changes before relying on 5.7 results.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) CesiumForUnreal tagged `Apache-2.0`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Large World Coordinates (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.7)
- [Large World Coordinates (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/large-world-coordinates-in-unreal-engine-5?application_version=5.8)
<!-- skill-contract:end -->
