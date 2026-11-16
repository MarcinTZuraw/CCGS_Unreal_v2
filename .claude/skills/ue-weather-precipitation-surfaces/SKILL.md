---
name: ue-weather-precipitation-surfaces
description: "Native rain, snow, lightning and seasons: camera-local Niagara precipitation with depth-buffer collision, wetness/puddle/snow masks driven by the weather MPC, lightning flashes. MUST use when precipitation or wet surfaces are built."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, world-builder, gameplay-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic list follows the feature areas of a paid third-party Marketplace sky/weather pack (Ultra Dynamic Sky / Ultra Dynamic Weather), which is not installed here and whose documentation, code and naming were not read or copied; everything below uses native engine features only. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Precipitation and weather surfaces (native)

Precipitation is a Niagara system kept around the camera: GPU sprites spawned in a box above the view, Wind Force for slant, Kill Particles in Volume or lifetime for cleanup, and GPU collision against the depth buffer for splashes (Niagara collisions docs; only what is in the depth buffer collides). Surfaces react through materials reading the weather MPC: wetness darkens base colour and lowers roughness, puddles use a mask (height or painted landscape layer) thresholded by wetness, snow blends a snow layer by upward-facing `PixelNormalWS` and a snow amount. Lightning is a short intensity pulse on a light (or the sun) plus an optional Niagara ribbon bolt, triggered by the weather owner. Seasons are a project parameter in the same MPC that shifts foliage and landscape tints; Unreal has no native season feature (NOT SOURCEABLE as engine feature).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Sky Atmosphere, Volumetric Cloud, Sky Lights, Directional Lights, Exponential Height Fog, Material Parameter Collections pages for 5.7). CVars checked in the 5.7.4 Renderer source: `r.SkyAtmosphere.SampleCountMax`, `r.SkyAtmosphere.FastSkyLUT`, `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution`, `r.SkyLight.RealTimeReflectionCapture.TimeSlice`, `r.VolumetricRenderTarget.Mode`. Niagara collision and module references identical for 5.7. |
| UE 5.8.4 | Documented (same pages for 5.8; several pages were rewritten with more property tables). Same CVars present in the 5.8.4 Renderer source. Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`). Niagara pages identical. |

## When to use

- Rain, snow, hail or ash must fall and react to geometry.
- Surfaces must get wet, form puddles or collect snow during play.
- Storms need lightning or seasons need colour shifts.

## When not to use

Weather timing and state (`ue-weather-state-system`); generic Niagara setup (`ue-niagara`); landscape layer blending (`ue-auto-landscape-materials`).

## Workflow

1. Build a camera-attached GPU precipitation emitter with spawn rate from a User parameter set by the weather owner; fixed bounds around the camera box.
2. Add Wind Force fed by the weather wind vector, and depth-buffer GPU collision with a splash emitter driven by collision events only if the emitter is CPU; otherwise spawn splashes from a separate GPU emitter on surfaces near the camera.
3. Add a shared material function for wetness (base colour darkening, roughness down) reading the MPC wetness scalar; apply through master materials (`ue-master-material-authoring`).
4. Add puddles as a mask (landscape layer or height) thresholded by wetness; add snow by up-facing `PixelNormalWS` times snow amount.
5. Add lightning: the weather owner picks a time, pulses a light intensity curve and optionally spawns a ribbon bolt; schedule thunder audio with distance delay via the audio hooks skill.
6. Add a season scalar to the MPC and tint foliage/landscape materials from it; document that it is a project feature.
7. Cap particle counts and splash spawns per scalability level and check indoor areas (no rain under roofs: use volumes or depth occlusion).

## Verify

- Captures of dry, wet, puddled and snow-covered states of the same scene, with the MPC values printed in the log by the weather debug command, on the active pin.
- `stat gpu` and Niagara Debugger particle counts at heaviest precipitation in a Standalone build.

## Gotchas

- GPU collision misses off-screen and occluded geometry: no splashes behind the camera.
- CPU-only events: do not plan collision events on GPU emitters (see `ue-niagara-sequenced-effects`).
- Rain indoors breaks immersion: plan occlusion volumes early.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Collisions in Niagara (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/collisions-in-niagara-for-unreal-engine?application_version=5.8)
- [Collisions in Niagara (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/collisions-in-niagara-for-unreal-engine?application_version=5.7)
- [Particle Update Group Reference (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8)
- [Particle Update Group Reference (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7)
- [Material Parameter Collections (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.8)
- [Material Parameter Collections (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.7)
- [Landscape Materials (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.8)
- [Landscape Materials (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.7)
- [Vector Material Expressions (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine?application_version=5.8)
- [Vector Material Expressions (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/vector-material-expressions-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-weather-state-system`
- `ue-niagara`
- `ue-auto-landscape-materials`
- `ue-master-material-authoring`
- `ue-sky-weather-performance`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when rain, snow, splashes, wet or snowy surfaces, puddles, lightning or seasons are built. Do NOT use it for: Weather timing and state (`ue-weather-state-system`); generic Niagara setup (`ue-niagara`); landscape layer blending (`ue-auto-landscape-materials`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Build a camera-attached GPU precipitation emitter with spawn rate from a User parameter set by the weather owner; fixed bounds around the camera box.
3. Add Wind Force fed by the weather wind vector, and depth-buffer GPU collision with a splash emitter driven by collision events only if the emitter is ...
4. Add a shared material function for wetness (base colour darkening, roughness down) reading the MPC wetness scalar; apply through master materials ...
5. Add puddles as a mask (landscape layer or height) thresholded by wetness; add snow by up-facing `PixelNormalWS` times snow amount.
6. Add lightning: the weather owner picks a time, pulses a light intensity curve and optionally spawns a ribbon bolt; schedule thunder audio with ...
7. Add a season scalar to the MPC and tint foliage/landscape materials from it; document that it is a project feature.
8. Cap particle counts and splash spawns per scalability level and check indoor areas (no rain under roofs: use volumes or depth occlusion).
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use collision events on GPU emitters; NEVER add per-material weather parameters outside the shared MPC.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: captures of dry, wet, puddled and snowy states with the MPC values printed by the weather debug command, plus stat gpu and Niagara Debugger particle counts at peak precipitation.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Precipitation follows the camera with fixed bounds
- [ ] Wetness and snow use one shared material function
- [ ] Season is documented as a project feature, not an engine feature
- [ ] Captures of dry, wet, puddled and snow-covered states of the same scene, with the MPC values printed in the log by the weather debug command, on the ...
- [ ] `stat gpu` and Niagara Debugger particle counts at heaviest precipitation in a Standalone build.
- [ ] GPU collision misses off-screen and occluded geometry: no splashes behind the camera.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Sky Atmosphere, Volumetric Cloud, Sky Lights, Directional Lights, Exponential Height Fog, Material Parameter Collections pages for 5.7). CVars checked in the 5.7.4 Renderer source: `r.SkyAtmosphere.SampleCountMax`, `r.SkyAtmosphere.FastSkyLUT`, `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution`, `r.SkyLight.RealTimeReflectionCapture.TimeSlice`, `r.VolumetricRenderTarget.Mode`. Niagara collision and module references identical for 5.7. |
| 5.8.4 | Documented (same pages for 5.8; several pages were rewritten with more property tables). Same CVars present in the 5.8.4 Renderer source. Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`). Niagara pages identical. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 (not available there): Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`).
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-weather-precipitation-surfaces` before relying on them.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: native-engine design written from the Epic pages below and identifier/CVar checks in the installed 5.7.4 and 5.8.4 trees. Topic areas follow Ultra Dynamic Sky / Ultra Dynamic Weather (paid Marketplace pack, not installed; no text, code or naming copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/collisions-in-niagara-for-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/collisions-in-niagara-for-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->
