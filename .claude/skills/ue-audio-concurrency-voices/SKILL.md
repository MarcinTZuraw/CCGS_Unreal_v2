---
name: ue-audio-concurrency-voices
description: "MUST use when USoundConcurrency caps, EMaxConcurrentResolutionRule or FAudioDevice channel limits are set or proven with a CCGS_AUDIO CONCUR line. Voice budgets: ue-audio-perf-budgets. Not for Audio Insights live views."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [sound-designer, audio-director, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Engine audio runtime, AudioMixer, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Sound design (official concurrency assets and device channel caps). Complements `ue-metasounds` and `ue-audio-perf-budgets`.

# Sound concurrency and voice-count caps

Concurrency is an Engine type, not a plugin. Official API on both pins: `USoundConcurrency` and `FSoundConcurrencySettings` in `Engine/Source/Runtime/Engine/Classes/Sound/SoundConcurrency.h`, with `GetMaxCount` / `SetMaxCount` and `EMaxConcurrentResolutionRule`. The audio device exposes `FAudioDevice::GetMaxChannels` and `SetMaxChannels` (`AudioDevice.h` / `AudioDevice.cpp`). The CVar `au.SetAudioChannelCount` exists on both pins. `au.EnableRelativeRenderCostVoiceLimit` also exists on both pins; use it only when the brief actually wants relative-render-cost limiting, and cite `AudioDevice.cpp`.

This skill proves the cap: a concurrency asset's max count, the resolution rule, and the device channel limit. Frame-time budgets and render-cost rollups belong in `ue-audio-perf-budgets`. Do not invent a `stat sounds` token unless it is sourced on this pin; if it is not sourced, log voices from the device API you can cite.

Proof host: no `-nosound`; commandlets need `-AllowCommandletAudio`; 5.7.4 uses `-RenderOffScreen`. A muted output (`-muteaudio` / `au.MuteAudio 1`) is allowed and keeps the voice graph honest.

The host must print:

`CCGS_AUDIO CONCUR pin=<5.7.4|5.8.4> max_count=<int> active_voices=<int> max_channels=<int>`

FAIL if the line is missing, if `max_count` is less than 1 when a concurrency asset was required, or if `active_voices` is greater than `max_channels`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `USoundConcurrency`, `FSoundConcurrencySettings::GetMaxCount` / `SetMaxCount`, `EMaxConcurrentResolutionRule` | available | available |
| `FAudioDevice::GetMaxChannels`, `SetMaxChannels`, `au.SetAudioChannelCount` | available | available |
| `au.EnableRelativeRenderCostVoiceLimit` | available | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a `USoundConcurrency` cap or the audio device channel limit must be proven with `CCGS_AUDIO CONCUR`. Do NOT use it for: mix wiring (`ue-audio-submix-spatial`); frame-time or render-cost budgets (`ue-audio-perf-budgets`); Audio Insights views (`ue-audio-insights`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the concurrency asset, the resolution rule, the expected `max_count`, and the device `max_channels` (or `au.SetAudioChannelCount` value) for this pin.
3. Read `FSoundConcurrencySettings` on the asset (`GetMaxCount`) and the device cap via `FAudioDevice::GetMaxChannels`. Do not invent a stat command as the only evidence.
4. Play the overlapping sounds that should stress the cap. Record the resolution rule (`EMaxConcurrentResolutionRule`) that applied.
5. Capture `CCGS_AUDIO CONCUR` on an audio-capable host (no `-nosound`; commandlets use `-AllowCommandletAudio`). On 5.7.4 use `-RenderOffScreen`. FAIL if `active_voices` exceeds `max_channels`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`.
- NEVER report PASS when the `CCGS_AUDIO` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a `stat sounds` (or similar) token when it is not sourced on this pin; use `GetMaxChannels` and a cited voice count.
- NEVER treat this skill as a frame-time budget; that is `ue-audio-perf-budgets`.
- NEVER raise `max_channels` in a live project without a lock and sign-off.

### 4. Definition of Done (evidence required)

- Required evidence: the concurrency asset, `max_count`, the resolution rule, `GetMaxChannels` / `au.SetAudioChannelCount`, the launch command, and a `CCGS_AUDIO CONCUR pin=... max_count=... active_voices=... max_channels=...` line.
- FAIL if the line is missing, if a required concurrency asset has `max_count` < 1, or if `active_voices` is greater than `max_channels`.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `USoundConcurrency` max count was read from `FSoundConcurrencySettings`
- [ ] Resolution rule is an official `EMaxConcurrentResolutionRule` value
- [ ] Device cap came from `GetMaxChannels` or `au.SetAudioChannelCount`
- [ ] No unsourced stat command was treated as evidence
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `active_voices` is not greater than `max_channels`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Concurrency settings, resolution rules, `GetMaxChannels` / `SetMaxChannels` and `au.SetAudioChannelCount` are present. A live overlap play was not executed in this staging pass. |
| 5.8.4 | The same concurrency and device-cap APIs are present. A live overlap play was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nosound` yields `active_voices=0` and a false PASS if you only check that voices are under the cap. Require a real device (`device` must exist) and a play that actually requested voices.
- 5.8.4: do not require 5.8-only CVars such as `au.EnableRelativeRenderCostVoiceLimit` changes that you did not already confirm are shared — this one is shared, but other voice CVars may not be.
- Both pins: `SetMaxCount` and platform scaling helpers exist on `FSoundConcurrencySettings`; do not invent a different setter name.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Classes/Sound/SoundConcurrency.h`, `Engine/Source/Runtime/Engine/Public/AudioDevice.h`, `au.SetAudioChannelCount` in `AudioDevice.cpp`.
<!-- skill-contract:end -->
