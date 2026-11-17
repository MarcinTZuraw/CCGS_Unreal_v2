---
name: ue-audio-perf-budgets
description: "MUST use when audio voice or mixer timing budgets are gated from device caps (FAudioDevice::GetMaxChannels, au.SetAudioChannelCount, au.EnableRelativeRenderCostVoiceLimit) with a CCGS_AUDIO PERF line. Live monitoring: ue-audio-insights."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, audio-director, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Engine audio runtime, AudioMixer, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (official channel caps and written mixer-time gates). Complements `ue-audio-insights` and `ue-audio-concurrency-voices`.

# Audio performance budgets and voice gates

`ue-audio-insights` is the live monitoring skill. `ue-audio-concurrency-voices` is the concurrency-asset skill. This skill is the budget gate: written voice and time thresholds compared to official device numbers.

On both pins, read `FAudioDevice::GetMaxChannels` (and `SetMaxChannels` only after sign-off). The CVar `au.SetAudioChannelCount` is the official numeric override (`AudioDevice.cpp`). `au.EnableRelativeRenderCostVoiceLimit` is present on both pins when the brief wants render-cost limiting rather than a raw channel cap. `au.streamcaching.TrimCacheWhenOverBudget` is also present on both pins; use it only when stream-cache budget is in scope.

Do not invent a `stat sounds` or `stat audio` token unless it is sourced on this pin. If those console names are not sourced, log `voices`, `max_channels` and `time_ms` from cited device APIs and the host clock. Do not require 5.8-only CVars (`au.submix.solo`, `au.NeverDisableSubmixes`, and others found only in the 5.8 tree) on 5.7.4. Do not require 5.7-only CVars such as `au.DirectProceduralRendering` or `au.PerSourceResampling` on 5.8.4.

Proof host: no `-nosound` (a disabled device makes every budget look green). Commandlets need `-AllowCommandletAudio`. Mute with `-muteaudio` or `au.MuteAudio 1` so the mixer still runs. Official comments warn that `-nosound` produces an incorrect performance and memory profile. On 5.7.4 use `-RenderOffScreen`.

The host must print:

`CCGS_AUDIO PERF pin=<5.7.4|5.8.4> voices=<int> max_channels=<int> time_ms=<float>`

FAIL if the line is missing, if `voices` exceeds the written voice budget or `max_channels`, or if `time_ms` exceeds the written cap.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `FAudioDevice::GetMaxChannels`, `SetMaxChannels`, `au.SetAudioChannelCount` | available | available |
| `au.EnableRelativeRenderCostVoiceLimit`, `au.streamcaching.TrimCacheWhenOverBudget` | available | available |
| `au.DirectProceduralRendering`, `au.PerSourceResampling` | available (do not require on 5.8.4) | absent |
| `au.NeverDisableSubmixes`, `au.submix.mute`, `au.submix.solo` | absent | available (5.8-only, do not require on 5.7.4) |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when audio voice or mixer-time budgets must be gated with `CCGS_AUDIO PERF`. Do NOT use it for: live Audio Insights sessions (`ue-audio-insights`); setting concurrency assets (`ue-audio-concurrency-voices`); proving a host device for Python (`ue-audio-python-validation`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the written voice budget, the `time_ms` cap, the scene or sound set under test, and whether render-cost limiting or stream-cache trimming is in scope.
3. Read `FAudioDevice::GetMaxChannels` (or the `au.SetAudioChannelCount` value) on this pin. Do not invent a stat command. Do not require 5.8-only CVars on 5.7.4, or 5.7-only CVars on 5.8.4.
4. Run the load on an audio-capable host (no `-nosound`; commandlets use `-AllowCommandletAudio`; mute via `-muteaudio` or `au.MuteAudio 1` if speakers must stay quiet). On 5.7.4 use `-RenderOffScreen`.
5. Capture `CCGS_AUDIO PERF` and compare `voices` and `time_ms` to the written budgets. FAIL if `voices` exceeds the budget or `max_channels`, or if `time_ms` exceeds the cap.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`.
- NEVER report PASS when the `CCGS_AUDIO` line is missing or when a written FAIL threshold is crossed.
- NEVER pass `-nosound` on a perf pass; official comments warn it yields a false performance and memory profile.
- NEVER require 5.8-only CVars (`au.submix.solo`, `au.NeverDisableSubmixes`, and similar) on 5.7.4, or 5.7-only CVars (`au.DirectProceduralRendering`, `au.PerSourceResampling`) on 5.8.4.
- NEVER treat an Insights screenshot as a substitute for the `CCGS_AUDIO PERF` line.
- NEVER invent `stat sounds` / `stat audio` when those tokens are not sourced on this pin.

### 4. Definition of Done (evidence required)

- Required evidence: the written budgets, `GetMaxChannels` or `au.SetAudioChannelCount`, the launch command with audio-host flags, and a `CCGS_AUDIO PERF pin=... voices=... max_channels=... time_ms=...` line compared to those budgets.
- FAIL if the line is missing, if `voices` exceeds the written budget or `max_channels`, if `time_ms` exceeds the cap, if `-nosound` was used, or if a pin-foreign CVar was required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Voice cap came from `GetMaxChannels` or `au.SetAudioChannelCount`
- [ ] Written voice and `time_ms` budgets existed before the run
- [ ] `-nosound` was not used; mute used `-muteaudio` or `au.MuteAudio` if needed
- [ ] No 5.8-only CVar was required on 5.7.4; no 5.7-only CVar was required on 5.8.4
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_AUDIO PERF` is under both budgets

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `GetMaxChannels`, `SetMaxChannels`, `au.SetAudioChannelCount`, `au.EnableRelativeRenderCostVoiceLimit` and `au.streamcaching.TrimCacheWhenOverBudget` are present. Several 5.8-only mixer CVars are absent. A live budgeted run was not executed in this staging pass. |
| 5.8.4 | The shared cap APIs remain. Additional 5.8-only mixer CVars exist and must not be required when the same test also targets 5.7.4. Two 5.7-only CVars are absent here. A live budgeted run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nosound` makes `voices=0` and a fake PASS. `au.submix.solo` does not exist. Prefer `-muteaudio` so the mixer still spends time.
- 5.8.4: do not call `au.DirectProceduralRendering` or `au.PerSourceResampling` — they were not found on this pin.
- Both pins: Audio Insights can illustrate a spike, but the gate is the `CCGS_AUDIO PERF` line versus written numbers.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Public/AudioDevice.h`, `AudioDevice.cpp` (`au.SetAudioChannelCount`, `au.EnableRelativeRenderCostVoiceLimit`), `AudioStreamingCache.cpp` (`au.streamcaching.TrimCacheWhenOverBudget`), `App.h` mute/`-nosound` comments.
<!-- skill-contract:end -->
