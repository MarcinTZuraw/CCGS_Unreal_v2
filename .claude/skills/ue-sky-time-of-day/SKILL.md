---
name: ue-sky-time-of-day
description: "Native dynamic time of day on 5.7.4/5.8.4: Sky Atmosphere, sun and moon Directional Lights (Atmosphere Sun Light index 0/1), Sky Light Real Time Capture, sun-angle driver, night sky. MUST use when the sun moves at runtime."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, world-builder, art-director, level-designer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic list follows the feature areas of a paid third-party Marketplace sky/weather pack (Ultra Dynamic Sky / Ultra Dynamic Weather), which is not installed here and whose documentation, code and naming were not read or copied; everything below uses native engine features only. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Sky and time of day (native)

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

A native day/night cycle needs four documented parts: a Sky Atmosphere component (physically based sky and aerial perspective), one Directional Light with Atmosphere Sun Light enabled and Atmosphere Sun Light Index 0 (sun) and optionally a second with index 1 (moon), a movable Sky Light with Real Time Capture (dynamic diffuse and specular sky lighting; time-sliced over frames, `r.SkyLight.RealTimeReflectionCapture.TimeSlice`), and Exponential Height Fog (needs Support Sky Atmosphere Affecting Height Fog in Project Settings to be lit by the atmosphere). Time of day is then just the sun (and moon) rotation plus intensity/colour curves driven by one game-time value. There is no native star field or moon disc material: those are project-authored sky materials (NOT SOURCEABLE as an engine feature).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Sky Atmosphere, Volumetric Cloud, Sky Lights, Directional Lights, Exponential Height Fog, Material Parameter Collections pages for 5.7). CVars checked in the 5.7.4 Renderer source: `r.SkyAtmosphere.SampleCountMax`, `r.SkyAtmosphere.FastSkyLUT`, `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution`, `r.SkyLight.RealTimeReflectionCapture.TimeSlice`, `r.VolumetricRenderTarget.Mode`. |
| UE 5.8.4 | Documented (same pages for 5.8; several pages were rewritten with more property tables). Same CVars present in the 5.8.4 Renderer source. Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`). |

## When to use

- A level has a moving sun, a day/night cycle or time-of-day presets.
- Lighting must stay correct in reflections while the sun moves.
- A designer needs a "set time to HH:MM" control.

## When not to use

Cloud and fog look (`ue-clouds-and-fog-authoring`); weather states (`ue-weather-state-system`); GI method choice (`ue-lumen-gi`); many local lights (`ue-megalights`).

## Workflow

1. Place Sky Atmosphere, a Directional Light (Atmosphere Sun Light on, index 0), a movable Sky Light with Real Time Capture, and Exponential Height Fog; enable Support Sky Atmosphere Affecting Height Fog if fog must take atmosphere colour.
2. Add a moon as a second Directional Light with Atmosphere Sun Light index 1, lower intensity, and shadow casting only if the budget allows.
3. Create one owner for game time (a World Subsystem or actor component, see `ue-subsystems`) that exposes time in hours and a rate; everything else reads it.
4. Map time to sun pitch/yaw and to intensity and colour curves (curve assets); drive the moon opposite or from its own curve.
5. Write the normalized time and sun direction into a Material Parameter Collection so sky, cloud and surface materials react without per-material references.
6. Keep Sky Light Real Time Capture time slicing on; mark sky dome meshes that should appear in captures with Visible in Real Time Sky Captures only where needed.
7. Provide editor controls (Call In Editor function or a preview slider) and on 5.8 use the documented Ctrl+L (sun, index 0) / Ctrl+Shift+L (moon, index 1) viewport shortcuts to check angles (shortcut text is on the 5.8 page only; NOT ASSESSED on 5.7).
8. Expose save/load and replication of the single time value, not of the light rotations.

## Verify

- An automation or functional test sets time to 06:00, 12:00 and 22:00 and asserts the sun pitch and MPC values; run with `UnrealEditor-Cmd <project> -ExecCmds="Automation RunTests <Project>.Weather; Quit"` and keep the log line `Test Completed. Result={Success}` (or the project equivalent) from Saved/Logs.
- `stat unit` and `stat gpu` captures at noon and night in a Standalone build on the active pin.

## Gotchas

- Without Atmosphere Sun Light the Directional Light does not drive the sky colour.
- A Static or Stationary Sky Light cannot follow a moving sun; Real Time Capture needs a Movable Sky Light.
- Driving light rotation from many actors causes drift: one time owner only.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Sky Atmosphere Component (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.8)
- [Sky Atmosphere Component (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.7)
- [Sky Lights (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-lights-in-unreal-engine?application_version=5.8)
- [Sky Lights (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-lights-in-unreal-engine?application_version=5.7)
- [Directional Lights (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/directional-lights-in-unreal-engine?application_version=5.8)
- [Directional Lights (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/directional-lights-in-unreal-engine?application_version=5.7)
- [Exponential Height Fog (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.8)
- [Exponential Height Fog (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.7)
- [Material Parameter Collections (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.8)
- [Material Parameter Collections (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-clouds-and-fog-authoring`
- `ue-weather-state-system`
- `ue-lumen-gi`
- `ue-megalights`
- `ue-sky-weather-performance`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the sun or moon moves at runtime, a day/night cycle is built or a time-of-day preset is set. Do NOT use it for: Cloud and fog look (`ue-clouds-and-fog-authoring`); weather states (`ue-weather-state-system`); GI method choice (`ue-lumen-gi`); many local lights ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Place Sky Atmosphere, a Directional Light (Atmosphere Sun Light on, index 0), a movable Sky Light with Real Time Capture, and Exponential Height Fog; ...
3. Add a moon as a second Directional Light with Atmosphere Sun Light index 1, lower intensity, and shadow casting only if the budget allows.
4. Create one owner for game time (a World Subsystem or actor component, see `ue-subsystems`) that exposes time in hours and a rate; everything else ...
5. Map time to sun pitch/yaw and to intensity and colour curves (curve assets); drive the moon opposite or from its own curve.
6. Write the normalized time and sun direction into a Material Parameter Collection so sky, cloud and surface materials react without per-material ...
7. Keep Sky Light Real Time Capture time slicing on; mark sky dome meshes that should appear in captures with Visible in Real Time Sky Captures only ...
8. Provide editor controls (Call In Editor function or a preview slider) and on 5.8 use the documented Ctrl+L (sun, index 0) / Ctrl+Shift+L (moon, index ...
9. Expose save/load and replication of the single time value, not of the light rotations.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER rotate the sun from more than one actor; NEVER use a Static or Stationary Sky Light for a moving sun.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: an automation test that sets 06:00, 12:00 and 22:00 and asserts sun pitch and MPC time values, with its success line from Saved/Logs on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Atmosphere Sun Light is on with index 0 (sun) and 1 (moon)
- [ ] Sky Light is Movable with Real Time Capture
- [ ] Only the game-time value is saved and replicated
- [ ] An automation or functional test sets time to 06:00, 12:00 and 22:00 and asserts the sun pitch and MPC values; run with `UnrealEditor-Cmd <project> ...
- [ ] `stat unit` and `stat gpu` captures at noon and night in a Standalone build on the active pin.
- [ ] Without Atmosphere Sun Light the Directional Light does not drive the sky colour.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Sky Atmosphere, Volumetric Cloud, Sky Lights, Directional Lights, Exponential Height Fog, Material Parameter Collections pages for 5.7). CVars checked in the 5.7.4 Renderer source: `r.SkyAtmosphere.SampleCountMax`, `r.SkyAtmosphere.FastSkyLUT`, `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution`, `r.SkyLight.RealTimeReflectionCapture.TimeSlice`, `r.VolumetricRenderTarget.Mode`. |
| 5.8.4 | Documented (same pages for 5.8; several pages were rewritten with more property tables). Same CVars present in the 5.8.4 Renderer source. Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 (not available there): Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`).
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-sky-time-of-day` before relying on them.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: native-engine design written from the Epic pages below and identifier/CVar checks in the installed 5.7.4 and 5.8.4 trees. Topic areas follow Ultra Dynamic Sky / Ultra Dynamic Weather (paid Marketplace pack, not installed; no text, code or naming copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-atmosphere-component-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-lights-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sky-lights-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/directional-lights-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/directional-lights-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/exponential-height-fog-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->
