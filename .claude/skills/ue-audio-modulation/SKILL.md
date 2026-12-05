---
name: ue-audio-modulation
description: "MUST use when Audio Modulation control buses or bus mixes are activated through UAudioModulationStatics (USoundControlBus, USoundControlBusMix) with a CCGS_AUDIO MOD line. AudioModulation is off by default; its Insights module is 5.8-only."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [audio-director, sound-designer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Engine audio runtime, AudioMixer, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Audio direction (official control buses and bus mixes). Complements `ue-metasounds` and `disc-audio-design` (engine-neutral mix language).

# Audio Modulation control buses and mixes

The official plugin is `AudioModulation` (`Engine/Plugins/Runtime/AudioModulation/AudioModulation.uplugin`). It is `EnabledByDefault` false on both 5.7.4 and 5.8.4 (not beta). Enable it in the project only after sign-off, a lock, and "May I write this to [path]?". The plugin lists `MetaSound` and `WaveTable` as dependencies (`WaveTable` itself is not enabled by default and is marked beta — record that if the enable set pulls it in).

Use `UAudioModulationStatics` in `AudioModulationStatics.h`: `ActivateBus`, `ActivateBusMix`, `DeactivateBusMix`, with `USoundControlBus` and `USoundControlBusMix`. Do not invent other mix APIs.

`AudioModulationInsights` is a separate plugin present only on 5.8.4 (`EnabledByDefault` true there). It is forbidden as a required tool on 5.7.4. Likewise, the 5.8-only CVars `au.Modulation.ClearParameterClampOverride`, `au.Modulation.SetParameterClampOverride`, `au.Modulation.ForceClampAllModulationValues` and `au.Modulation.ClearAllParameterClampOverrides` must not be required on 5.7.4. The shared CVar `au.EnableAudioModulation` exists on both pins after the plugin is present.

Proof host: no `-nosound`; commandlets need `-AllowCommandletAudio`; 5.7.4 uses `-RenderOffScreen`.

The host must print:

`CCGS_AUDIO MOD pin=<5.7.4|5.8.4> bus=<name> mix=<name> active=<0|1>`

FAIL if the line is missing, if the plugin was not enabled, or if `active` is 0 when the mix was supposed to be on.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `AudioModulation` (`EnabledByDefault` false) | available | available |
| `UAudioModulationStatics::ActivateBus`, `ActivateBusMix`, `DeactivateBusMix` | available | available |
| `USoundControlBus`, `USoundControlBusMix` | available | available |
| Plugin `AudioModulationInsights` | absent (5.8-only) | available (`EnabledByDefault` true) |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

## Execution pack: Blueprint, data, Python, tests, genres (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Modules (`Build.cs`) | `AudioModulation`, `AudioModulationEditor` | same | `Engine/Plugins/Runtime/AudioModulation/Source/*/*.Build.cs` |
| Bus data (`USoundControlBus`) | `Parameter` (EditAnywhere, BlueprintReadOnly), `Address`, `bOverrideAddress`, `bBypass`, `Generators` | same plus `Description` | `AudioModulation/Public/SoundControlBus.h` |
| Mix data (`USoundControlBusMix`) | `MixStages` (EditAnywhere, BlueprintReadOnly), `ProfileIndex`, `Duration`, `bRetriggerOnActivation` | same | `SoundControlBusMix.h` |
| Blueprint on `UAudioModulationStatics` | `ActivateBus`, `DeactivateBus`, `ActivateBusMix`, `DeactivateBusMix`, `DeactivateAllBusMixes`, `IsControlBusMixActive`, `ActivateGenerator`, `DeactivateGenerator`, `CreateBus`, `CreateBusMix`, `CreateBusMixStage`, `CreateBusMixFromValue`, `CreateLFOGenerator`, `CreateEnvelopeFollowerGenerator`, `CreateADEnvelopeGenerator`, `UpdateMix`, `UpdateMixByFilter`, `UpdateMixFromObject`, `UpdateModulator`, `SetGlobalBusMixValue`, `ClearGlobalBusMixValue`, `ClearAllGlobalBusMixValues`, `SaveMixToProfile`, `LoadMixFromProfile`, `GetModulatorValue`, `GetModulatorsFromDestination` | same | `AudioModulationStatics.h` |
| Engine automation tests | none | 1: `System.Engine.AudioModulation.ControlBusTrack.SimpleParameterUpdate` | plugin sources |

Python audit (read-only). This needs `PythonScriptPlugin`, which is on the `engine_plugins` allowlist for both pins (`Q-ARCHITECTURE-002`) but must be enabled in the project `.uproject`; without it the step is "not applicable" and the same values are read in the editor. Run through `python tools/ue_run.py python --script <file>`; confirm every property name with `dir()` on the pin.

```python
import unreal
pin = unreal.SystemLibrary.get_engine_version()
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for a in reg.get_assets_by_class(unreal.TopLevelAssetPath("/Script/AudioModulation", "SoundControlBus")):
    b = a.get_asset()
    p = b.get_editor_property("parameter")
    unreal.log("CCGS_MOD_BUS pin={} bus={} parameter={} bypass={}".format(pin, a.package_name, p.get_name() if p else "NONE", b.get_editor_property("bypass")))
for a in reg.get_assets_by_class(unreal.TopLevelAssetPath("/Script/AudioModulation", "SoundControlBusMix")):
    unreal.log("CCGS_MOD_MIX pin={} mix={} stages={}".format(pin, a.package_name, len(a.get_asset().get_editor_property("mix_stages"))))
```

FAIL when a bus has `parameter=NONE` or a mix used by the game has `stages=0`.

Tests: on 5.8.4 run `python tools/ue_run.py test --filter System.Engine.AudioModulation` (1 test). On 5.7.4 there is no engine test. On both pins the project test is a PIE run that activates the mix the design names and logs `GetModulatorValue` for the bus before and after.

Genre profile (from `.claude/docs/genres/genres.json`): `racing`, system "Engine audio and modulation". Other genres use modulation buses only when their audio design names them.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a control bus or bus mix from the official Audio Modulation plugin must be activated and proven with `CCGS_AUDIO MOD`. Do NOT use it for: engine-neutral bus language with no Unreal types (`disc-audio-design`); submix effect chains (`ue-audio-submix-spatial`); requiring `AudioModulationInsights` on 5.7.4.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the bus asset, the mix asset, whether the mix must be active, and the written `active` expectation.
3. Confirm plugin `AudioModulation` on this pin and that it is enabled in the project (it is not enabled by default). Do not require `AudioModulationInsights` on 5.7.4.
4. Call `UAudioModulationStatics::ActivateBus` and/or `ActivateBusMix` (and `DeactivateBusMix` when the mix must turn off). Lock before any project-file plugin edit.
5. Capture `CCGS_AUDIO MOD` on an audio-capable host (no `-nosound`; commandlets use `-AllowCommandletAudio`). On 5.7.4 use `-RenderOffScreen`. FAIL if `active` does not match the written expectation.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`.
- NEVER report PASS when the `CCGS_AUDIO` line is missing or when a written FAIL threshold is crossed.
- NEVER require plugin `AudioModulationInsights` or the 5.8-only `au.Modulation.*Clamp*` CVars on 5.7.4.
- NEVER assume the plugin is on; `EnabledByDefault` is false on both pins.
- NEVER substitute a third-party middleware bus for `USoundControlBus` and still call this a native Modulation proof.

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state, the bus and mix names, the statics calls used, the launch command, and a `CCGS_AUDIO MOD pin=... bus=... mix=... active=...` line.
- FAIL if the line is missing, if `AudioModulation` was not enabled, if a 5.8-only insights plugin or clamp CVar was required on 5.7.4, or if `active` is wrong.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `AudioModulation` is enabled in the project (not default)
- [ ] Calls went through `UAudioModulationStatics`
- [ ] `AudioModulationInsights` was not required on 5.7.4
- [ ] 5.8-only clamp CVars were not required on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_AUDIO MOD` matches the written `active` value
- [ ] Every control bus in the audio design has a parameter, and every mix used by the game has at least one stage
- [ ] The project test logs the bus value before and after the mix the design names is activated

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `AudioModulation` is present and off by default. Statics and bus/mix types were found. `AudioModulationInsights` is absent. A live bus-mix activation was not executed in this staging pass. |
| 5.8.4 | The same plugin and statics are present and still off by default. `AudioModulationInsights` exists on this pin only and stays optional. A live bus-mix activation was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: requiring `AudioModulationInsights` or `au.Modulation.SetParameterClampOverride` fails the pin. Enabling the plugin may also pull beta `WaveTable` — record that dependency; do not pretend WaveTable is default-on.
- 5.8.4: Insights is a separate plugin, not a substitute for `ActivateBusMix`. The 5.7 `.uplugin` listed an `AudioInsights` dependency that is not listed the same way on 5.8 — do not require Audio Insights here (that workflow is `ue-audio-insights`).
- Both pins: leaving the plugin disabled and then calling statics is not a PASS.
- 5.7.4: the engine test `System.Engine.AudioModulation.ControlBusTrack.SimpleParameterUpdate` and `USoundControlBus::Description` do not exist.
- Both pins: a bus with `bBypass` set ignores every mix; check the flag before debugging the mix values.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Runtime/AudioModulation/AudioModulation.uplugin`, `Public/AudioModulationStatics.h`, `SoundControlBus.h`, `SoundControlBusMix.h`.
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Runtime/AudioModulation/Source/AudioModulation/Public/SoundControlBus.h`, `SoundControlBusMix.h`, `AudioModulationStatics.h`; repository `.claude/docs/genres/genres.json`.
<!-- skill-contract:end -->
