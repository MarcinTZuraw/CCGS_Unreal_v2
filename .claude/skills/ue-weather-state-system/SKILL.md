---
name: ue-weather-state-system
description: "Native weather state machine: weather presets as data, one owner blending transitions, global wind and wetness/snow values in a Material Parameter Collection, events for gameplay, save and replication. MUST use when weather changes at runtime."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, technical-artist, game-designer, network-programmer, sound-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic list follows the feature areas of a paid third-party Marketplace sky/weather pack (Ultra Dynamic Sky / Ultra Dynamic Weather), which is not installed here and whose documentation, code and naming were not read or copied; everything below uses native engine features only. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Weather state system (native)

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Unreal has no weather system; a native one is built from documented parts. Material Parameter Collections hold up to 1024 scalar and 1024 vector parameters that any material can read and that Blueprint or C++ updates once per change (Epic: Updating Material Parameter Collections through Blueprints; limitations section). Weather presets become data assets; one owner (a World Subsystem, see `ue-subsystems`) holds the current and target preset, blends values over a transition time, writes the MPC (cloud coverage, fog density, wetness, snow, wind direction/strength), updates component properties (clouds, fog, lights), raises events for gameplay and audio, and is the only thing saved or replicated. Wind for Niagara uses the documented Wind Force module with values read from the same source; foliage wind is covered by `ue-nanite-foliage` (Dynamic Wind plugin).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Sky Atmosphere, Volumetric Cloud, Sky Lights, Directional Lights, Exponential Height Fog, Material Parameter Collections pages for 5.7). CVars checked in the 5.7.4 Renderer source: `r.SkyAtmosphere.SampleCountMax`, `r.SkyAtmosphere.FastSkyLUT`, `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution`, `r.SkyLight.RealTimeReflectionCapture.TimeSlice`, `r.VolumetricRenderTarget.Mode`. |
| UE 5.8.4 | Documented (same pages for 5.8; several pages were rewritten with more property tables). Same CVars present in the 5.8.4 Renderer source. Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`). |

## When to use

- Weather changes during play or between sessions.
- Several systems (materials, VFX, audio, AI, gameplay) must agree on the current weather.
- Multiplayer clients must see the same weather.

## When not to use

Visual authoring of clouds/fog (`ue-clouds-and-fog-authoring`) or precipitation (`ue-weather-precipitation-surfaces`); audio design (`ue-weather-audio-and-gameplay-hooks`).

## Workflow

1. List weather states and the values each needs (coverage, density, fog, precipitation rate, wetness target, snow target, wind vector, light multipliers) in a design table.
2. Create a weather preset data asset type and one asset per state (see `ue-cpp-data-assets-tables`).
3. Create the MPC with named scalars/vectors for every value materials read; never add per-material weather parameters.
4. Implement one weather owner (World Subsystem) with SetTargetWeather(Preset, TransitionSeconds); blend on tick or timer and write the MPC once per update.
5. Accumulate slow values (wetness, snow depth) toward targets with separate rates so they lag behind precipitation.
6. Broadcast a multicast delegate on state change and on threshold crossings (rain started, storm, snow covered) for gameplay and audio.
7. Replicate only preset id, transition start and server time; clients blend locally. Save the same fields.
8. Add a debug command or editor panel to force each state and print current values.

## Verify

- Automation test forcing Clear -> Rain -> Clear with a 2 s transition asserts MPC wetness rises then falls; run `UnrealEditor-Cmd <project> -ExecCmds="Automation RunTests <Project>.Weather; Quit"` and keep the success log line.
- Two-client PIE log shows the same preset id and transition start on both clients.

## Gotchas

- MPC changes recompile nothing but adding/removing MPC parameters invalidates materials that reference it: freeze the parameter list early.
- Writing the MPC every frame from several actors races; one owner only.
- Replicating blended floats every tick wastes bandwidth; replicate the target and time.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Material Parameter Collections (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.8)
- [Material Parameter Collections (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.7)
- [Particle Update Group Reference (Wind Force) (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8)
- [Particle Update Group Reference (Wind Force) (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7)
- [Programming Subsystems (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine?application_version=5.8)
- [Programming Subsystems (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-subsystems`
- `ue-sky-time-of-day`
- `ue-clouds-and-fog-authoring`
- `ue-weather-precipitation-surfaces`
- `ue-weather-audio-and-gameplay-hooks`
- `ue-nanite-foliage`
- `ue-replication-audit`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when weather changes at runtime or several systems must agree on the current weather. Do NOT use it for: Visual authoring of clouds/fog (`ue-clouds-and-fog-authoring`) or precipitation (`ue-weather-precipitation-surfaces`); audio design ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. List weather states and the values each needs (coverage, density, fog, precipitation rate, wetness target, snow target, wind vector, light ...
3. Create a weather preset data asset type and one asset per state (see `ue-cpp-data-assets-tables`).
4. Create the MPC with named scalars/vectors for every value materials read; never add per-material weather parameters.
5. Implement one weather owner (World Subsystem) with SetTargetWeather(Preset, TransitionSeconds); blend on tick or timer and write the MPC once per ...
6. Accumulate slow values (wetness, snow depth) toward targets with separate rates so they lag behind precipitation.
7. Broadcast a multicast delegate on state change and on threshold crossings (rain started, storm, snow covered) for gameplay and audio.
8. Replicate only preset id, transition start and server time; clients blend locally. Save the same fields.
9. Add a debug command or editor panel to force each state and print current values.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER write the weather MPC from more than one owner; NEVER replicate blended weather floats every tick.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: an automation test forcing Clear to Rain to Clear asserting the MPC wetness curve, plus a two-client PIE log with matching preset id and transition start.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Presets are data assets
- [ ] One World Subsystem owns blending and MPC writes
- [ ] Replication and save carry preset id and times only
- [ ] Automation test forcing Clear -> Rain -> Clear with a 2 s transition asserts MPC wetness rises then falls; run `UnrealEditor-Cmd <project> ...
- [ ] Two-client PIE log shows the same preset id and transition start on both clients.
- [ ] MPC changes recompile nothing but adding/removing MPC parameters invalidates materials that reference it: freeze the parameter list early.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Sky Atmosphere, Volumetric Cloud, Sky Lights, Directional Lights, Exponential Height Fog, Material Parameter Collections pages for 5.7). CVars checked in the 5.7.4 Renderer source: `r.SkyAtmosphere.SampleCountMax`, `r.SkyAtmosphere.FastSkyLUT`, `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ShadowMap.MaxResolution`, `r.SkyLight.RealTimeReflectionCapture.TimeSlice`, `r.VolumetricRenderTarget.Mode`. |
| 5.8.4 | Documented (same pages for 5.8; several pages were rewritten with more property tables). Same CVars present in the 5.8.4 Renderer source. Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 (not available there): Fog Screen Space Scattering on Exponential Height Fog is 5.8 only and Experimental (see `ue-volumetrics`); MegaLights is Production Ready on 5.8 (see `ue-megalights`).
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-weather-state-system` before relying on them.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: native-engine design written from the Epic pages below and identifier/CVar checks in the installed 5.7.4 and 5.8.4 trees. Topic areas follow Ultra Dynamic Sky / Ultra Dynamic Weather (paid Marketplace pack, not installed; no text, code or naming copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/particle-update-group-reference-for-niagara-effects-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->
