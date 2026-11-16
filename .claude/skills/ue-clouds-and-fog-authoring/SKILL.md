---
name: ue-clouds-and-fog-authoring
description: "Native clouds and fog for changing weather: Volumetric Cloud component and material, cloud shadows, Sky Light cloud AO, Exponential Height Fog layers and Volumetric Fog, weather-driven values. MUST use when clouds or fog are authored."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, art-director, world-builder, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic list follows the feature areas of a paid third-party Marketplace sky/weather pack (Ultra Dynamic Sky / Ultra Dynamic Weather), which is not installed here and whose documentation, code and naming were not read or copied; everything below uses native engine features only. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Clouds and fog authoring (native)

Volumetric clouds are a Volumetric Cloud component rendering a volumetric material by ray marching a cloud layer whose altitude and thickness are set on the component; the atmospheric Directional Light can Cast Cloud Shadows (scene shadows and light shafts), and the Sky Light can apply cloud ambient occlusion. Quality is set with component properties (view and shadow sample count scales) and CVars such as `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution` and `r.VolumetricRenderTarget.Mode`. Exponential Height Fog offers a second fog layer, directional inscattering and Volumetric Fog; 5.8 adds Fog Screen Space Scattering. Weather changes cloud coverage, density and fog density by writing to a Material Parameter Collection and component properties, never by swapping levels.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Sky Atmosphere, Volumetric Cloud, Sky Lights, Directional Lights, Exponential Height Fog, Material Parameter Collections pages for 5.7). CVars checked in the 5.7.4 Renderer source: `r.SkyAtmosphere.SampleCountMax`, `r.SkyAtmosphere.FastSkyLUT`, `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution`, `r.SkyLight.RealTimeReflectionCapture.TimeSlice`, `r.VolumetricRenderTarget.Mode`. |
| UE 5.8.4 | Documented (same pages for 5.8; several pages were rewritten with more property tables). Same CVars present in the 5.8.4 Renderer source. Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`). |

## When to use

- Clouds must change with weather (clear to overcast to storm).
- Fog density or height must follow weather or time of day.
- Cloud shadows or light shafts are part of the look.

## When not to use

Heterogeneous volumes and FSSS details (`ue-volumetrics`); sun and time (`ue-sky-time-of-day`); precipitation particles (`ue-weather-precipitation-surfaces`).

## Workflow

1. Start from the Epic initial level setup: Sky Atmosphere, atmospheric Directional Light, Sky Light (Real Time Capture), Volumetric Cloud with a cloud material.
2. Author the cloud material with a coverage and density input read from the weather MPC; keep the noise texture sample count low (Epic: optimizing your volume cloud material).
3. Enable Cast Cloud Shadows on the atmospheric Directional Light only if shadows are in the art target; record the cost.
4. Set fog: base layer, optional second layer, Volumetric Fog only on platforms that can afford it; on 5.8 decide on Fog Screen Space Scattering via `ue-volumetrics`.
5. Define per-weather targets (coverage, density, fog density, fog height falloff) as data, and blend them through the weather system, not by hand per level.
6. Set quality per scalability level with the documented component properties and CVars; write the chosen values into DefaultScalability or device profiles.
7. Review at dawn, noon, dusk and night because clouds and fog read differently with sun angle.

## Verify

- Screenshots for clear, overcast and storm targets at the same camera, plus console output of `r.VolumetricCloud.ViewRaySampleMaxCount` and `r.VolumetricRenderTarget.Mode` values used, on the active pin.
- `stat gpu` capture per weather target in a Standalone build.

## Gotchas

- Cloud shadow maps are a separate cost from directional cascaded shadows (`r.VolumetricCloud.ShadowMap.MaxResolution`).
- Epic: clouds take the expensive path when `r.PostProcessing.PropagateAlpha` is enabled and a feature (fog, clouds, atmosphere) has alpha holdout enabled; leave it off unless compositing needs it.
- Changing material parameters per frame on many instances is slower than one MPC write.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Volumetric Cloud Component (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-cloud-component-in-unreal-engine?application_version=5.8)
- [Volumetric Cloud Component (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-cloud-component-in-unreal-engine?application_version=5.7)
- [Exponential Height Fog (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.8)
- [Exponential Height Fog (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.7)
- [Sky Atmosphere Component (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.8)
- [Sky Atmosphere Component (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.7)
- [Material Parameter Collections (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.8)
- [Material Parameter Collections (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-volumetrics`
- `ue-sky-time-of-day`
- `ue-weather-state-system`
- `ue-sky-weather-performance`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when volumetric clouds, cloud shadows or height/volumetric fog are authored or changed per weather. Do NOT use it for: Heterogeneous volumes and FSSS details (`ue-volumetrics`); sun and time (`ue-sky-time-of-day`); precipitation particles ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Start from the Epic initial level setup: Sky Atmosphere, atmospheric Directional Light, Sky Light (Real Time Capture), Volumetric Cloud with a cloud ...
3. Author the cloud material with a coverage and density input read from the weather MPC; keep the noise texture sample count low (Epic: optimizing your ...
4. Enable Cast Cloud Shadows on the atmospheric Directional Light only if shadows are in the art target; record the cost.
5. Set fog: base layer, optional second layer, Volumetric Fog only on platforms that can afford it; on 5.8 decide on Fog Screen Space Scattering via ...
6. Define per-weather targets (coverage, density, fog density, fog height falloff) as data, and blend them through the weather system, not by hand per ...
7. Set quality per scalability level with the documented component properties and CVars; write the chosen values into DefaultScalability or device ...
8. Review at dawn, noon, dusk and night because clouds and fog read differently with sun angle.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER leave r.PostProcessing.PropagateAlpha on with alpha holdout without a measured need; NEVER swap levels to change clouds.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: same-camera screenshots for clear, overcast and storm plus the console readback of r.VolumetricCloud.ViewRaySampleMaxCount and r.VolumetricRenderTarget.Mode and a stat gpu capture on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Cloud and fog values come from the weather MPC
- [ ] Cloud shadow cost is measured separately
- [ ] Volumetric Fog is enabled per platform deliberately
- [ ] Screenshots for clear, overcast and storm targets at the same camera, plus console output of `r.VolumetricCloud.ViewRaySampleMaxCount` and ...
- [ ] `stat gpu` capture per weather target in a Standalone build.
- [ ] Cloud shadow maps are a separate cost from directional cascaded shadows (`r.VolumetricCloud.ShadowMap.MaxResolution`).

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Sky Atmosphere, Volumetric Cloud, Sky Lights, Directional Lights, Exponential Height Fog, Material Parameter Collections pages for 5.7). CVars checked in the 5.7.4 Renderer source: `r.SkyAtmosphere.SampleCountMax`, `r.SkyAtmosphere.FastSkyLUT`, `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution`, `r.SkyLight.RealTimeReflectionCapture.TimeSlice`, `r.VolumetricRenderTarget.Mode`. |
| 5.8.4 | Documented (same pages for 5.8; several pages were rewritten with more property tables). Same CVars present in the 5.8.4 Renderer source. Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 (not available there): Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`).
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-clouds-and-fog-authoring` before relying on them.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: native-engine design written from the Epic pages below and identifier/CVar checks in the installed 5.7.4 and 5.8.4 trees. Topic areas follow Ultra Dynamic Sky / Ultra Dynamic Weather (paid Marketplace pack, not installed; no text, code or naming copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-cloud-component-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-cloud-component-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->
