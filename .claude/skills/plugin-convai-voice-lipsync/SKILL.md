---
name: plugin-convai-voice-lipsync
description: "Use when Convai voice is wired to characters: capture device selection and VAD on the player component, emotion blendshapes and scores, talking-time queries, CC5 lipsync blendshape fix-ups, and mute/consent handling."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [audio-director, ai-programmer, technical-artist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin ConvAI (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [ConvAI]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [audio, animation]
  content_kinds: [sound, animation]
  engine_574: "plugin installed (4.0.0-beta.23-hotfix); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (4.0.0-beta.27); workflow NOT ASSESSED until run"
  trigger_keywords: ["Convai voice", "lip sync", "blendshapes", "emotion", "audio capture", "VAD"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `ConvAI`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Convai: microphone capture, voice playback, emotions and lip sync

Voice brings latency and privacy questions on top of animation. Capture must be explicit, lip sync must match the rig, and the player must be able to mute.

## What the plugin contains (read-only analysis)

- `UConvaiPlayerComponent`: `GetAvailableCaptureDeviceNames`, `SetCaptureDeviceByName`, `SetMicrophoneVolumeMultiplier`, `UpdateVadBP`, `MuteStreamingAudio`/`UnmuteStreamingAudio`; `UConvaiChatbotComponent`: `GetEmotionBlendshapes`, `GetEmotionScore`, `ForceSetEmotion`, `GetTalkingTimeRemaining`.
- `UConvaiUtils::FixCC5LipsyncPostProcessBlendshapes`; `ConvaiAnimGraph` module (anim graph nodes).
- Cloud service: player voice and text leave the machine for Convai servers; the API key (`UConvaiUtils::GetAPI_Key`/`SetAPI_Key`, stored in Convai settings) is a secret. Modules: `Convai`, `ConvaiEditor`, `ConvaiAnimGraph`, `ConvaiVisionBase` (Win64, Android).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Convai 4.0.0-beta.23-hotfix installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Convai 4.0.0-beta.27 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AIforNPCde8bd93434f1V9/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `ConvaiMicrophoneSubsystem.h`. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Convai NPCs speak with animated faces.

## When not to use

MetaHuman local audio-to-face (`ue-metahuman-audio-to-face`), subtitles (`ue-audio-subtitles`).

## Workflow

1. Show a mic indicator and push-to-talk or VAD with a clear mute control.
2. Select capture devices explicitly and handle device loss.
3. Map emotion and viseme blendshapes to the character rig; verify names match.
4. Measure round-trip latency from end of speech to first audio.
5. Provide subtitles for NPC speech.

## Verify

- Latency log and a capture showing lip sync on the target rig; mute test.

## Gotchas found in the plugin

- Blendshape names differ between rigs (CC5 needs the fix-up).
- Background noise triggers VAD.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8/` (read-only; never copied into the project)

## Related skills

- `plugin-convai-character-setup`
- `ue-metahuman-audio-to-face`
- `ue-audio-subtitles`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Convai voice and lip sync are wired. Do NOT use it for: MetaHuman local audio-to-face (`ue-metahuman-audio-to-face`), subtitles (`ue-audio-subtitles`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Show a mic indicator and push-to-talk or VAD with a clear mute control.
3. Select capture devices explicitly and handle device loss.
4. Map emotion and viseme blendshapes to the character rig.
5. Measure round-trip latency from end of speech to first audio.
6. Provide subtitles for NPC speech.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Convai is installed for both pins (4.0.0-beta.23-hotfix on 5.7.4, 4.0.0-beta.27 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER record without a visible indicator and mute option.
- NEVER ship voice NPCs without subtitles.
- NEVER send audio before the project approval in `plugin-convai-character-setup`.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: latency log, lip-sync capture and mute test on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Mic indicator/mute
- [ ] Device handling
- [ ] Blendshape mapping
- [ ] Latency measured
- [ ] Subtitles

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Convai 4.0.0-beta.23-hotfix installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AIforNPCb346e0c968b9V8/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Convai 4.0.0-beta.27 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AIforNPCde8bd93434f1V9/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `ConvaiMicrophoneSubsystem.h`. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no microphone subsystem.
- 5.8.4: `ConvaiMicrophoneSubsystem` added in beta.27.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) ConvAI tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
