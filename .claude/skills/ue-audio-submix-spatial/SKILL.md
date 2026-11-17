---
name: ue-audio-submix-spatial
description: "MUST use when submix routing, submix effects, spatialization or attenuation assets are wired with a CCGS_AUDIO SUBMIX line (USoundSubmix, USoundAttenuation, UAudioComponent::SetSubmixSend). Not for Audio Insights monitoring."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [sound-designer, audio-director, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Engine audio runtime, AudioMixer, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Sound design (official submix and attenuation wiring). Complements `ue-metasounds` (overview only) and `ue-audio-insights` (diagnosis only).

# Submix routing, effects, spatialization and attenuation

This skill is the wiring proof for mix routing. Official types on both pins: `USoundSubmix` / `USoundSubmixBase` / `USoundSubmixWithParentBase` in `Engine/Source/Runtime/Engine/Classes/Sound/SoundSubmix.h`, `USoundEffectSubmixPreset` for effects on a submix (not on every source), `USoundAttenuation` with `FSoundAttenuationSettings`, and `UAudioComponent::SetSubmixSend`. Spatialisation is a setting on the attenuation (including `bSpatialize`); do not invent a project-specific spatial plugin as a required dependency.

Optional official spatial plugins exist (`Spatialization`, `MicroSoftSpatialSound`, beta `ResonanceAudio` with `EnabledByDefault` true). Use one only after confirming it on this pin and after sign-off. `ResonanceAudio` is marked beta on both pins.

5.8-only CVars `au.submix.mute` and `au.submix.solo` must not be required on 5.7.4. Shared diagnostic CVars such as `au.DisableReverbSubmix` exist on both pins but are not success evidence.

Proof host: no `-nosound`; commandlets need `-AllowCommandletAudio`; 5.7.4 uses `-RenderOffScreen`.

The host must print:

`CCGS_AUDIO SUBMIX pin=<5.7.4|5.8.4> submix=<name> atten=<0|1> spatialize=<0|1>`

FAIL if the line is missing, if `submix` is empty, or if a 3D sound that required attenuation reports `atten=0`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `USoundSubmix`, `USoundSubmixBase`, `USoundEffectSubmixPreset` | available | available |
| `USoundAttenuation`, `FSoundAttenuationSettings`, `SetSubmixSend`, `bSpatialize` | available | available |
| `au.submix.mute`, `au.submix.solo` | absent (5.8-only) | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when submix sends, submix effects, spatialization or attenuation must be wired and proven with `CCGS_AUDIO SUBMIX`. Do NOT use it for: event-table mix notes without assets (`ue-metasounds`); live Audio Insights monitoring (`ue-audio-insights`); control-bus modulation (`ue-audio-modulation`); concurrency caps (`ue-audio-concurrency-voices`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the source sound, the target `USoundSubmix`, any `USoundEffectSubmixPreset`, the `USoundAttenuation` asset, and whether the sound is 3D (`bSpatialize`).
3. Confirm the submix chain in the project (parent/child via `USoundSubmixWithParentBase`). Put effects on the submix preset, not as ad-hoc guessed source effects.
4. Attach attenuation for 3D sounds and apply `SetSubmixSend` on `UAudioComponent` when a send is required. Optional spatial plugins are used only after a pin check and sign-off.
5. Capture `CCGS_AUDIO SUBMIX` on an audio-capable host (no `-nosound`; commandlets use `-AllowCommandletAudio`). On 5.7.4 use `-RenderOffScreen`. Do not require `au.submix.mute` or `au.submix.solo` on 5.7.4.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`.
- NEVER report PASS when the `CCGS_AUDIO` line is missing or when a written FAIL threshold is crossed.
- NEVER require `au.submix.mute` or `au.submix.solo` on 5.7.4 (those CVars are 5.8-only).
- NEVER skip a `USoundAttenuation` on a 3D sound that the brief marked as spatialized.
- NEVER treat Audio Insights screenshots as a substitute for the `CCGS_AUDIO SUBMIX` line.

### 4. Definition of Done (evidence required)

- Required evidence: the submix and attenuation asset paths, the send setup, the launch command, and a `CCGS_AUDIO SUBMIX pin=... submix=... atten=... spatialize=...` line.
- FAIL if the line is missing, if `submix` is empty, if a required 3D attenuation is missing (`atten=0`), or if a 5.8-only submix CVar was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Target is an official `USoundSubmix` (or documented subclass)
- [ ] 3D sounds have `USoundAttenuation` and a recorded `bSpatialize`
- [ ] Sends used `SetSubmixSend` when a send was required
- [ ] `au.submix.mute` / `au.submix.solo` were not required on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_AUDIO SUBMIX` line is in the log

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Submix, effect-preset, attenuation and `SetSubmixSend` are in the Engine audio tree. `au.submix.mute` / `au.submix.solo` are absent. A live routing run was not executed in this staging pass. |
| 5.8.4 | The same types are present, plus optional 5.8-only `au.submix.mute` and `au.submix.solo` (not required). A live routing run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a script that solos or mutes via `au.submix.solo` / `au.submix.mute` will not find those CVars. Use a documented send or a mix preset instead.
- 5.8.4: those CVars are available but they are not a substitute for a named `USoundSubmix` in the proof line.
- Both pins: beta `ResonanceAudio` is official and default-enabled, but it is still beta — do not silently make it a hard project dependency.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Classes/Sound/SoundSubmix.h`, attenuation settings on `USoundAttenuation`, `UAudioComponent::SetSubmixSend`.
<!-- skill-contract:end -->
