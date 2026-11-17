---
name: ue-audio-metasound-assets
description: "MUST use when a MetaSound Source, Patch or Preset asset is authored, classified or play-proven with a CCGS_AUDIO META_ASSET line. Event-table specs stay in ue-metasounds, node interfaces in ue-metasound-node-config. Not C++ nodes."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [sound-designer, audio-director, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Engine audio runtime, AudioMixer, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Sound design (official MetaSound asset types and a play proof). Complements `ue-metasounds` and `ue-metasound-node-config`.

# MetaSound Source, Patch and Preset asset proof

`ue-metasounds` writes event tables and wiring plans and never creates sound assets. This skill is the producer pass: confirm the asset is one of the official classes `UMetaSoundSource`, `UMetaSoundPatch` or `UMetaSoundPreset` (all three exist on 5.7.4 and 5.8.4 under the `Metasound` plugin) and emit a play proof.

The official plugin is `Metasound` (`Engine/Plugins/Runtime/Metasound/Metasound.uplugin`). It is `EnabledByDefault` true and not marked beta on either pin. Do not require `MetasoundExperimental` (`EnabledByDefault` false, experimental on both pins) for Source/Patch/Preset work; 5.8 experimental template work stays in `ue-metasound-node-config`.

Play through `UAudioComponent`. Do not invent pin names or graph operators; if an input is not listed on the document, report `NOT SOURCEABLE`.

Proof host: never pass `-nosound`. If the host is a commandlet, pass `-AllowCommandletAudio` (`LaunchEngineLoop.cpp` sets `PRIVATE_GAllowCommandletAudio`). To mute speakers without stopping the mixer, use `-muteaudio` or `au.MuteAudio 1`. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

The host must print:

`CCGS_AUDIO META_ASSET pin=<5.7.4|5.8.4> class=<UMetaSoundSource|UMetaSoundPatch|UMetaSoundPreset> play=<0|1> time_ms=<float>`

FAIL if the line is missing, if `class` is not one of those three, if `play` is 0, or if `time_ms` exceeds the written cap.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `Metasound` (`EnabledByDefault` true) | available | available |
| `UMetaSoundSource`, `UMetaSoundPatch`, `UMetaSoundPreset` | available | available |
| Plugin `MetasoundExperimental` (experimental, not default) | present, do not require | present, do not require |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a MetaSound Source, Patch or Preset asset must be classified and play-proven with `CCGS_AUDIO META_ASSET`. Do NOT use it for: event-table specifications that do not touch assets (`ue-metasounds`); node interface or 5.8 template configuration (`ue-metasound-node-config`); writing a native C++ MetaSound node (`ue-audio-metasound-cpp-nodes`); weather-driven inputs (`ue-weather-audio-and-gameplay-hooks`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the asset path, the expected class (Source, Patch or Preset), who may play it, and the `time_ms` cap.
3. Confirm plugin `Metasound` is present on this pin. Do not enable `MetasoundExperimental` just to author a Source, Patch or Preset.
4. Load the asset and record its official class (`UMetaSoundSource`, `UMetaSoundPatch` or `UMetaSoundPreset`). Stop with FAIL if the class is any other sound type.
5. Play it through `UAudioComponent` on a host that can render audio (no `-nosound`; commandlets need `-AllowCommandletAudio`). Capture `CCGS_AUDIO META_ASSET` and compare `play` and `time_ms` to the written cap. On 5.7.4 use `-RenderOffScreen`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`.
- NEVER report PASS when the `CCGS_AUDIO` line is missing or when a written FAIL threshold is crossed.
- NEVER treat this skill as permission to invent a MetaSound graph or to create binary assets without a lock and "May I write this to [path]?".
- NEVER require `MetasoundExperimental` or 5.8 template features to classify a Source, Patch or Preset on 5.7.4.
- NEVER emit an event-table-only verdict and call it a play proof.

### 4. Definition of Done (evidence required)

- Required evidence: the asset path, the official class name, the launch command (including audio-host flags), and a `CCGS_AUDIO META_ASSET pin=... class=... play=... time_ms=...` line compared to the written cap.
- FAIL if the line is missing, if `class` is not `UMetaSoundSource`, `UMetaSoundPatch` or `UMetaSoundPreset`, if `play` is 0, or if `time_ms` exceeds the cap.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Asset class is one of the three official MetaSound types
- [ ] `MetasoundExperimental` was not required for this pass
- [ ] Play went through `UAudioComponent`
- [ ] Host did not pass `-nosound`; commandlets used `-AllowCommandletAudio`
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_AUDIO META_ASSET` line is in the log

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `Metasound` is present and enabled by default. The three asset classes were found in the official tree. A live play was not executed in this staging pass. |
| 5.8.4 | The same plugin and the same three asset classes are present. `MetasoundExperimental` remains optional and is not required here. A live play was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can exit before the play call; a missing line then looks like a bad asset. `-nosound` leaves `FAudioDeviceManager` uninitialized, so `play=0` is a host flag bug, not a graph bug.
- 5.8.4: do not require experimental template files from `MetasoundExperimental` to accept a Preset that already loads as `UMetaSoundPreset`.
- Both pins: a Patch is not a playable source by itself. Playing a Patch as if it were `UMetaSoundSource` must FAIL.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- Official plugin: `Engine/Plugins/Runtime/Metasound/Metasound.uplugin`. Classes checked in the MetaSound and AudioEditor trees.
<!-- skill-contract:end -->
