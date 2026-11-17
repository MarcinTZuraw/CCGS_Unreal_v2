---
name: ue-audio-gameplay-volumes
description: "MUST use when an Audio Gameplay Volume (AAudioGameplayVolume and official mutators) is placed or proven with a CCGS_AUDIO AGV line. AudioGameplayVolume is beta and off by default; 5.8-only AGV CVars are forbidden on 5.7.4."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, sound-designer, level-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Engine audio runtime, AudioMixer, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Systems / level audio (official volume actors and mutator components). Complements `ue-audio-submix-spatial` (asset wiring) and `ue-audio-modulation`.

# Audio Gameplay Volumes and mutators

The official plugins are `AudioGameplayVolume` (`Engine/Plugins/AudioGameplayVolume/AudioGameplayVolume.uplugin`) and its dependency `AudioGameplay`. Both are marked beta on 5.7.4 and 5.8.4, and neither declares `EnabledByDefault` true — treat them as off until the project enables them after sign-off, a lock, and "May I write this to [path]?".

Actor and subsystem on both pins: `AAudioGameplayVolume` (a volume actor), `UAudioGameplayVolumeComponent`, `UAudioGameplayVolumeSubsystem` (an `UAudioEngineSubsystem`), and mutators derived from `UAudioGameplayVolumeMutator`: `UAttenuationVolumeComponent`, `UFilterVolumeComponent`, `UReverbVolumeComponent`, `USubmixOverrideVolumeComponent`, `USubmixSendVolumeComponent`.

5.8-only CVars (forbidden as requirements on 5.7.4): `au.AudioGameplayVolumes.FilterListenerMutatorsByPriority` and `au.AudioGameplayVolumes.MicroSecsBeforeWarnContainsPositionTooLong`.

Proof host: no `-nosound`; commandlets need `-AllowCommandletAudio`; 5.7.4 uses `-RenderOffScreen`. The listener must actually be tested against the volume.

The host must print:

`CCGS_AUDIO AGV pin=<5.7.4|5.8.4> volume=<name> mutators=<int> overlap=<0|1>`

FAIL if the line is missing, if either plugin was required but not enabled, if `mutators` is 0 when a mutator was required, or if `overlap` is 0 when the listener was supposed to be inside.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugins `AudioGameplayVolume`, `AudioGameplay` (beta, not default-on) | available | available |
| `AAudioGameplayVolume`, `UAudioGameplayVolumeComponent`, `UAudioGameplayVolumeSubsystem` | available | available |
| Mutators `UAttenuationVolumeComponent`, `UFilterVolumeComponent`, `UReverbVolumeComponent`, `USubmixOverrideVolumeComponent`, `USubmixSendVolumeComponent` | available | available |
| `au.AudioGameplayVolumes.FilterListenerMutatorsByPriority` (and the MicroSecs warn CVar) | absent (5.8-only) | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an Audio Gameplay Volume or its official mutators must be placed or proven with `CCGS_AUDIO AGV`. Do NOT use it for: static attenuation assets with no volume actor (`ue-audio-submix-spatial`); control buses (`ue-audio-modulation`); requiring 5.8-only AGV CVars on 5.7.4.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the volume actor, the mutator components it must carry, the listener test point, and the expected `overlap` value.
3. Confirm plugins `AudioGameplayVolume` and `AudioGameplay` on this pin and that they are enabled (beta, not default). Enable only after sign-off and a lock.
4. Place or locate `AAudioGameplayVolume` and attach only official mutators (`UAttenuationVolumeComponent`, `UFilterVolumeComponent`, `UReverbVolumeComponent`, `USubmixOverrideVolumeComponent`, `USubmixSendVolumeComponent`). Do not require 5.8-only AGV CVars on 5.7.4.
5. Move or sample the listener and capture `CCGS_AUDIO AGV` on an audio-capable host (no `-nosound`; commandlets use `-AllowCommandletAudio`). On 5.7.4 use `-RenderOffScreen`. FAIL if `overlap` is wrong or required mutators are missing.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`.
- NEVER report PASS when the `CCGS_AUDIO` line is missing or when a written FAIL threshold is crossed.
- NEVER require `au.AudioGameplayVolumes.FilterListenerMutatorsByPriority` or `au.AudioGameplayVolumes.MicroSecsBeforeWarnContainsPositionTooLong` on 5.7.4.
- NEVER assume the plugins are on; they are beta and not declared enabled by default.
- NEVER invent a mutator class outside the official component list above.

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state, the volume name, the mutator classes, the listener sample, the launch command, and a `CCGS_AUDIO AGV pin=... volume=... mutators=... overlap=...` line.
- FAIL if the line is missing, if a required plugin was disabled, if required mutators are missing, if `overlap` is wrong, or if a 5.8-only AGV CVar was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `AudioGameplayVolume` and `AudioGameplay` are enabled (beta, not default)
- [ ] Actor is `AAudioGameplayVolume`
- [ ] Mutators are official component types only
- [ ] 5.8-only AGV CVars were not required on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_AUDIO AGV` overlap matches the written expectation

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Both plugins and the listed actor, subsystem and mutator classes are present (beta, not default-on). The 5.8 AGV CVars are absent. A live overlap test was not executed in this staging pass. |
| 5.8.4 | The same plugins and classes are present. Two additional AGV CVars exist on this pin only and must not be back-ported to 5.7.4. A live overlap test was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: enabling only `AudioGameplayVolume` without `AudioGameplay` is incomplete — the volume plugin lists AudioGameplay as a dependency. The 5.8 priority/filter CVars do not exist here.
- 5.8.4: those CVars may help diagnosis but they are not a substitute for an `overlap` proof.
- Both pins: these plugins are beta. Shipping them needs an explicit project decision, not a silent enable.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/AudioGameplayVolume/` public headers (`AudioGameplayVolume.h`, mutator component headers, `AudioGameplayVolumeSubsystem.h`) and both `.uplugin` files.
<!-- skill-contract:end -->
