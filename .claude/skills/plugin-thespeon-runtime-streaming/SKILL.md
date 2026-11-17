---
name: plugin-thespeon-runtime-streaming
description: "Use when Thespeon lines play at runtime: Synthesize into AudioStreamComponent, latency and cancel on interrupt, buffer checks on 5.8 (IsBufferEmpty, ResetBuffer), concurrency with other voices, subtitles and SaveAudioAsWav for review."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [sound-designer, gameplay-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin LingotionThespeon (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [LingotionThespeon]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [audio, programming]
  content_kinds: [sound, blueprint]
  engine_574: "plugin installed (1.1.1); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.0.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["Thespeon", "audio stream", "SubmitAudioToStream", "synthesis latency", "emotion", "subtitles"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `LingotionThespeon`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Lingotio00b9a0f02b34V1`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Lingotion Thespeon: streaming synthesized lines at runtime with subtitles and budgets

Runtime synthesis competes for CPU or GPU with the game. Lines must start fast, stop cleanly when interrupted, and show subtitles.

## What the plugin contains (read-only analysis)

- On-device voice synthesis through NNERuntimeORT (Win64, Mac): no cloud calls, but voice models are separate downloads with their own licence. `UThespeonComponent`: `Synthesize`, `CancelSynthesis`, `IsSynthesizing`, `PreloadCharacter`, `PreloadCharacterGroup`, `TryUnloadCharacter`; `ManifestHandler` (`GetAllAvailableCharacters`, `GetAllLanguagesInCharacterModule`); `LingotionBlueprintLibrary` (`ValidateCharacterModule`, `SaveAudioAsWav`); `AudioStreamComponent::SubmitAudioToStream`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Lingotion Thespeon 1.1.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Lingotio00b9a0f02b34V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Lingotion Thespeon 2.0.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Lingotio659021813276V2/`. Header comparison with 5.7 (2026-11-17): 5.8 (2.0.0) adds `IsLoaded`, audio-stream buffer queries and sample GUI widgets; the PythonScriptPlugin dependency is gone. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Synthesized lines play during gameplay.

## When not to use

setup and licences (`plugin-thespeon-voice-setup`), voice concurrency in general (`ue-audio-concurrency-voices`).

## Workflow

1. Start synthesis early (on approach) and stream with the audio stream component.
2. Cancel synthesis and reset buffers when the line is interrupted.
3. Route through voice concurrency and the dialogue submix.
4. Show subtitles for every synthesized line.
5. Measure latency to first audio and frame cost on min-spec; save sample WAVs for review.

## Verify

- Latency/frame-cost table and sample WAV list.

## Gotchas found in the plugin

- Synthesis spikes frame time on weak CPUs.
- Buffers not reset play stale audio.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Lingotio00b9a0f02b34V1/` (read-only; never copied into the project)

## Related skills

- `plugin-thespeon-voice-setup`
- `ue-audio-concurrency-voices`
- `ue-audio-subtitles`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Thespeon lines stream at runtime. Do NOT use it for: setup and licences (`plugin-thespeon-voice-setup`), voice concurrency in general (`ue-audio-concurrency-voices`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Start synthesis early (on approach) and stream with the audio stream component.
3. Cancel synthesis and reset buffers when the line is interrupted.
4. Route through voice concurrency and the dialogue submix.
5. Show subtitles for every synthesized line.
6. Measure latency to first audio and frame cost on min-spec.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Lingotion Thespeon is installed for both pins (1.1.1 on 5.7.4, 2.0.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER play synthesized lines without subtitles.
- NEVER leave synthesis running after interruption.
- NEVER skip min-spec measurement.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: measurements on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Early start
- [ ] Cancel/reset
- [ ] Concurrency
- [ ] Subtitles
- [ ] Min-spec

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Lingotion Thespeon 1.1.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Lingotio00b9a0f02b34V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Lingotion Thespeon 2.0.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Lingotio659021813276V2/`. Header comparison with 5.7 (2026-11-17): 5.8 (2.0.0) adds `IsLoaded`, audio-stream buffer queries and sample GUI widgets; the PythonScriptPlugin dependency is gone. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: buffer queries limited to `SubmitAudioToStream`.
- 5.8.4: buffer queries `GetPlaybackSampleIndex`, `IsBufferEmpty`, `ResetBuffer` available.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) LingotionThespeon tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
