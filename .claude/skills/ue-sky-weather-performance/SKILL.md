---
name: ue-sky-weather-performance
description: "Budgets and scalability for native sky and weather on 5.7.4/5.8.4: atmosphere LUT/sample CVars, cloud ray and shadow samples, Sky Light capture time slicing, fog cost, precipitation caps. MUST use when sky or weather cost is tuned."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, technical-artist, engine-programmer, qa-tester, release-manager]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic list follows the feature areas of a paid third-party Marketplace sky/weather pack (Ultra Dynamic Sky / Ultra Dynamic Weather), which is not installed here and whose documentation, code and naming were not read or copied; everything below uses native engine features only. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Sky and weather performance and scalability

Sky and weather cost comes from a few documented sources: Sky Atmosphere LUTs and sample counts (`r.SkyAtmosphere.FastSkyLUT`, `r.SkyAtmosphere.SampleCountMax`; cinematic quality disables the LUT optimizations), volumetric cloud ray marching and cloud shadow maps (`r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution`, `r.VolumetricRenderTarget.Mode`), Sky Light Real Time Capture (time sliced via `r.SkyLight.RealTimeReflectionCapture.TimeSlice`), Exponential Height Fog (Epic: cost similar to two layers of constant-density height fog, reduced by Start Distance) and Volumetric Fog, precipitation particles, and lights (MegaLights directional support needs `r.MegaLights.DirectionalLights 1`; Lumen tiers in `ue-lumen-gi`). All listed CVars were found in the Renderer source of both installed pins.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Sky Atmosphere, Volumetric Cloud, Sky Lights, Directional Lights, Exponential Height Fog, Material Parameter Collections pages for 5.7). CVars checked in the 5.7.4 Renderer source: `r.SkyAtmosphere.SampleCountMax`, `r.SkyAtmosphere.FastSkyLUT`, `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution`, `r.SkyLight.RealTimeReflectionCapture.TimeSlice`, `r.VolumetricRenderTarget.Mode`. `r.MegaLights.DirectionalLights` present (MegaLights Beta on 5.7). |
| UE 5.8.4 | Documented (same pages for 5.8; several pages were rewritten with more property tables). Same CVars present in the 5.8.4 Renderer source. Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`). `r.MegaLights.DirectionalLights` present. |

The 5.8 Directional Lights page describes cascade depth reuse (`r.Shadow.CSMShadowDepthReuse*`); that CVar was NOT found in the Renderer source of either installed pin, so it MUST NOT be used until found.

## When to use

- Sky or weather pushes the frame over budget.
- Defining scalability levels or device profiles for sky and weather.
- Before a milestone performance review of outdoor levels.

## When not to use

Generic profiling workflow (`perf-profile`, `ue-insights-profile`); platform tiers (`ue-platform-targets`).

## Workflow

1. Set the frame budget share for sky, clouds, fog and precipitation per platform in the performance plan.
2. Measure baseline with `stat unit` and `stat gpu` (and `stat startfile`/`stat stopfile` for a file) in a Standalone or packaged build at clear noon, storm and night.
3. Tune clouds first: view ray samples, shadow map resolution, volumetric render target mode; then atmosphere sample counts and LUT options.
4. Keep Sky Light Real Time Capture time slicing enabled; avoid forcing full recaptures every frame.
5. Decide Volumetric Fog per platform; on 5.8 evaluate FSSS with `ue-volumetrics`.
6. Cap precipitation spawn rate and splash counts per scalability level; verify with the Niagara Debugger.
7. Write the chosen CVars per scalability level into DefaultScalability.ini or DefaultDeviceProfiles.ini and record before/after numbers.

## Verify

- Before/after `stat gpu` files (`stat startfile`/`stopfile`) for the three test conditions, plus the ini diff with the CVar values, labelled with pin and device.
- Console readback of each tuned CVar in the packaged build matches the ini.

## Gotchas

- Editor viewport numbers include editor overhead; measure Standalone or packaged.
- Cloud cost scales with resolution: test at target resolution and upscaler setting.
- A CVar copied from a doc page without a source check may not exist on the pin (see the cascade reuse note).

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Sky Atmosphere Component (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.8)
- [Sky Atmosphere Component (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.7)
- [Volumetric Cloud Component (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-cloud-component-in-unreal-engine?application_version=5.8)
- [Volumetric Cloud Component (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-cloud-component-in-unreal-engine?application_version=5.7)
- [Sky Lights (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-lights-in-unreal-engine?application_version=5.8)
- [Sky Lights (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-lights-in-unreal-engine?application_version=5.7)
- [Exponential Height Fog (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.8)
- [Exponential Height Fog (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.7)
- [MegaLights (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/megalights-in-unreal-engine?application_version=5.8)
- [MegaLights (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/megalights-in-unreal-engine?application_version=5.7)
- [Stat Commands (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine?application_version=5.8)
- [Stat Commands (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine?application_version=5.7)
- Engine source (both pins): `Engine/Source/Runtime/Renderer/Private/SkyAtmosphereRendering.cpp`, `VolumetricCloudRendering.cpp`, `VolumetricRenderTarget.cpp`, `ReflectionEnvironmentRealTimeCapture.cpp`, `MegaLights/MegaLights.cpp` (CVar names checked 2026-11-16).

## Related skills

- `ue-sky-time-of-day`
- `ue-clouds-and-fog-authoring`
- `ue-lumen-gi`
- `ue-megalights`
- `ue-volumetrics`
- `perf-profile`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when sky, clouds, fog or precipitation cost is measured, budgeted or tuned per scalability level. Do NOT use it for: Generic profiling workflow (`perf-profile`, `ue-insights-profile`); platform tiers (`ue-platform-targets`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Set the frame budget share for sky, clouds, fog and precipitation per platform in the performance plan.
3. Measure baseline with `stat unit` and `stat gpu` (and `stat startfile`/`stat stopfile` for a file) in a Standalone or packaged build at clear noon, ...
4. Tune clouds first: view ray samples, shadow map resolution, volumetric render target mode; then atmosphere sample counts and LUT options.
5. Keep Sky Light Real Time Capture time slicing enabled; avoid forcing full recaptures every frame.
6. Decide Volumetric Fog per platform; on 5.8 evaluate FSSS with `ue-volumetrics`.
7. Cap precipitation spawn rate and splash counts per scalability level; verify with the Niagara Debugger.
8. Write the chosen CVars per scalability level into DefaultScalability.ini or DefaultDeviceProfiles.ini and record before/after numbers.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER set a CVar that was not found in the active pin source (for example r.Shadow.CSMShadowDepthReuse); NEVER judge cost from the editor viewport.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: stat startfile/stopfile captures before and after for clear noon, storm and night, the ini diff with CVar values, and console readback of each tuned CVar in the packaged build.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Measured in Standalone or packaged builds
- [ ] Values are written per scalability level or device profile
- [ ] Pin and device label every capture
- [ ] Before/after `stat gpu` files (`stat startfile`/`stopfile`) for the three test conditions, plus the ini diff with the CVar values, labelled with pin ...
- [ ] Console readback of each tuned CVar in the packaged build matches the ini.
- [ ] Editor viewport numbers include editor overhead; measure Standalone or packaged.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Sky Atmosphere, Volumetric Cloud, Sky Lights, Directional Lights, Exponential Height Fog, Material Parameter Collections pages for 5.7). CVars checked in the 5.7.4 Renderer source: `r.SkyAtmosphere.SampleCountMax`, `r.SkyAtmosphere.FastSkyLUT`, `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution`, `r.SkyLight.RealTimeReflectionCapture.TimeSlice`, `r.VolumetricRenderTarget.Mode`. `r.MegaLights.DirectionalLights` present (MegaLights Beta on 5.7). |
| 5.8.4 | Documented (same pages for 5.8; several pages were rewritten with more property tables). Same CVars present in the 5.8.4 Renderer source. Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`). `r.MegaLights.DirectionalLights` present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 (not available there): Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`).
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-sky-weather-performance` before relying on them.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: native-engine design written from the Epic pages below and identifier/CVar checks in the installed 5.7.4 and 5.8.4 trees. Topic areas follow Ultra Dynamic Sky / Ultra Dynamic Weather (paid Marketplace pack, not installed; no text, code or naming copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-cloud-component-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-cloud-component-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-lights-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-lights-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->
