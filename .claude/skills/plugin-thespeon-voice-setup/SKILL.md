---
name: plugin-thespeon-voice-setup
description: "Use when NPC voices are generated on device with Lingotion Thespeon: character module install and ValidateCharacterModule, model licences, PreloadCharacter memory, Synthesize/CancelSynthesis, and when recorded voice is required instead."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [audio-director, producer, sound-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin LingotionThespeon (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [LingotionThespeon]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [audio]
  content_kinds: [sound, config]
  engine_574: "plugin installed (1.1.1); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.0.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["Thespeon", "on-device TTS", "voice model", "character module", "NNE", "Lingotion"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `LingotionThespeon`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Lingotio00b9a0f02b34V1`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Lingotion Thespeon: on-device voice synthesis setup and voice-model licensing

Thespeon runs voice models locally, so no audio leaves the device. The questions are model licences, memory for loaded characters, and where synthetic voice is acceptable at all.

## What the plugin contains (read-only analysis)

- On-device voice synthesis through NNERuntimeORT (Win64, Mac): no cloud calls, but voice models are separate downloads with their own licence. `UThespeonComponent`: `Synthesize`, `CancelSynthesis`, `IsSynthesizing`, `PreloadCharacter`, `PreloadCharacterGroup`, `TryUnloadCharacter`; `ManifestHandler` (`GetAllAvailableCharacters`, `GetAllLanguagesInCharacterModule`); `LingotionBlueprintLibrary` (`ValidateCharacterModule`, `SaveAudioAsWav`); `AudioStreamComponent::SubmitAudioToStream`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Lingotion Thespeon 1.1.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Lingotio00b9a0f02b34V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Lingotion Thespeon 2.0.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Lingotio659021813276V2/`. Header comparison with 5.7 (2026-11-17): 5.8 (2.0.0) adds `IsLoaded`, audio-stream buffer queries and sample GUI widgets; the PythonScriptPlugin dependency is gone. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A game needs dynamic NPC lines without cloud TTS.

## When not to use

cloud conversation (`plugin-convai-character-setup`), recorded VO pipeline (`ue-audio-import-wav`).

## Workflow

1. Record which voice models are used and their licence terms; tag them separately from the plugin.
2. Validate character modules with `ValidateCharacterModule` after install.
3. Preload only characters in the current area; unload with `TryUnloadCharacter`.
4. Decide with the audio director which lines may be synthetic.
5. Measure memory and synthesis time per character on min-spec.

## Verify

- Model licence list, validation log, memory/time table.

## Gotchas found in the plugin

- Models are large; preloading everything runs out of memory.
- Voice-model licences may forbid some uses.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Lingotio00b9a0f02b34V1/` (read-only; never copied into the project)

## Related skills

- `plugin-thespeon-runtime-streaming`
- `ue-audio-perf-budgets`
- `plugin-convai-character-setup`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Thespeon voices are set up. Do NOT use it for: cloud conversation (`plugin-convai-character-setup`), recorded VO pipeline (`ue-audio-import-wav`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Record which voice models are used and their licence terms.
3. Validate character modules with `ValidateCharacterModule` after install.
4. Preload only characters in the current area.
5. Decide with the audio director which lines may be synthetic.
6. Measure memory and synthesis time per character on min-spec.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Lingotion Thespeon is installed for both pins (1.1.1 on 5.7.4, 2.0.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship voice models with unclear licences.
- NEVER preload all characters at start.
- NEVER replace contracted VO with synthesis without approval.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: licence list and measurements on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Model licences
- [ ] Validation
- [ ] Preload/unload
- [ ] Line policy
- [ ] Min-spec numbers

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Lingotion Thespeon 1.1.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Lingotio00b9a0f02b34V1/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Lingotion Thespeon 2.0.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Lingotio659021813276V2/`. Header comparison with 5.7 (2026-11-17): 5.8 (2.0.0) adds `IsLoaded`, audio-stream buffer queries and sample GUI widgets; the PythonScriptPlugin dependency is gone. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Thespeon 1.1.1 (needs PythonScriptPlugin in editor).
- 5.8.4: Thespeon 2.0.0; `IsLoaded` and buffer queries added.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) LingotionThespeon tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
