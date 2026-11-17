---
name: ue-audio-quartz
description: "MUST use when gameplay audio is beat-synced through the Quartz clock (UQuartzSubsystem, UQuartzClockHandle, UAudioComponent::PlayQuantized) with a CCGS_AUDIO QUARTZ line. Quartz is an AudioMixer subsystem, not a plugin."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, sound-designer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Engine audio runtime, AudioMixer, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay programming (official Quartz clocks and quantized play). Complements `ue-metasounds` (overview only).

# Quartz beat-synced gameplay audio

Quartz is not a plugin. On both pins `UQuartzSubsystem` is a `UTickableWorldSubsystem` in `Engine/Source/Runtime/AudioMixer/Public/Quartz/QuartzSubsystem.h`. Create a clock with `CreateNewClock` (name plus `FQuartzClockSettings`), look it up with `GetHandleForClock`, and obtain `UQuartzClockHandle` (`AudioMixerClockHandle.h`). Start or stop the handle with `StartClock` / `StopClock`. Change tempo with `SetBeatsPerMinute` and a `FQuartzQuantizationBoundary`. Queue sound with `UAudioComponent::PlayQuantized` and `EQuartzCommandQuantization`.

`ResumeQuantized` was not found in the scoped official trees — do not call it. Do not treat `au.Quartz.SimulateNoAudioDevice` as a success path for this proof (the CVar exists on both pins inside `QuartzSubsystem.cpp`, but it is a simulation switch, not evidence that a clock queued). `au.Quartz.HeadlessClockSampleRate` exists on both pins for headless clocks.

Proof host: no `-nosound`; commandlets need `-AllowCommandletAudio`; 5.7.4 uses `-RenderOffScreen`. Mute with `-muteaudio` or `au.MuteAudio 1` if speakers must stay silent.

The host must print:

`CCGS_AUDIO QUARTZ pin=<5.7.4|5.8.4> clock=<name> bpm=<float> queued=<0|1>`

FAIL if the line is missing, if the named clock was not created, or if `queued` is 0.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UQuartzSubsystem::CreateNewClock`, `GetHandleForClock` | available | available |
| `UQuartzClockHandle::StartClock`, `StopClock`, `SetBeatsPerMinute` | available | available |
| `UAudioComponent::PlayQuantized`, `FQuartzClockSettings`, `FQuartzQuantizationBoundary`, `EQuartzCommandQuantization` | available | available |
| `ResumeQuantized` | not found in scoped roots | not found in scoped roots |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when beat-synced gameplay audio is driven by a Quartz clock and must emit `CCGS_AUDIO QUARTZ`. Do NOT use it for: MetaSound asset classification (`ue-audio-metasound-assets`); a wiring-table mention of Quartz without a clock proof (`ue-metasounds`); Audio Modulation buses (`ue-audio-modulation`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the clock name, `FQuartzClockSettings` (including time signature / tempo intent), the sound to queue, the quantization boundary, and the `bpm` expected in the log.
3. Resolve `UQuartzSubsystem` on the world. Call `CreateNewClock` or `GetHandleForClock`. Do not invent a Quartz plugin entry in `.uproject`.
4. Start the `UQuartzClockHandle`, apply `SetBeatsPerMinute` if tempo must change, and queue with `UAudioComponent::PlayQuantized`. Do not call `ResumeQuantized`.
5. Capture `CCGS_AUDIO QUARTZ` on an audio-capable host (no `-nosound`; commandlets use `-AllowCommandletAudio`). On 5.7.4 use `-RenderOffScreen`. FAIL if `queued` is 0 or the clock name is missing.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`.
- NEVER report PASS when the `CCGS_AUDIO` line is missing or when a written FAIL threshold is crossed.
- NEVER call `ResumeQuantized`; it was not found in the scoped official trees.
- NEVER treat `au.Quartz.SimulateNoAudioDevice` as proof that a clock queued a sound.
- NEVER add a non-existent Quartz plugin to the project; Quartz ships in AudioMixer.

### 4. Definition of Done (evidence required)

- Required evidence: the clock name, the subsystem and handle calls used, the launch command, and a `CCGS_AUDIO QUARTZ pin=... clock=... bpm=... queued=...` line compared to the written tempo.
- FAIL if the line is missing, if the clock was not created, if `queued` is 0, or if `ResumeQuantized` was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Clock comes from `UQuartzSubsystem::CreateNewClock` or `GetHandleForClock`
- [ ] Play used `UAudioComponent::PlayQuantized`
- [ ] `ResumeQuantized` was not called
- [ ] `au.Quartz.SimulateNoAudioDevice` was not used as success evidence
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_AUDIO QUARTZ` shows `queued=1`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Quartz types and `PlayQuantized` are in AudioMixer and Engine on this pin. A live quantized play was not executed in this staging pass. |
| 5.8.4 | The same Quartz subsystem, handle and `PlayQuantized` entry points are present. A live quantized play was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nosound` or a commandlet without `-AllowCommandletAudio` means there is no audio device; a Quartz clock may not take a voice. That is a host-flag failure, not a missing API.
- 5.8.4: do not require 5.8-only audio CVars for a basic clock proof.
- Both pins: Quartz is an AudioMixer world subsystem. Looking for a Quartz `.uplugin` and stopping is a false miss.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/AudioMixer/Public/Quartz/QuartzSubsystem.h`, `AudioMixerClockHandle.h`, `Engine/Source/Runtime/Engine/Classes/Components/AudioComponent.h`, `QuartzQuantizationUtilities.h`.
<!-- skill-contract:end -->
