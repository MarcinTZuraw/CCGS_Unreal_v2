---
name: ue-audio-import-wav
description: "MUST use when a WAV (or Interchange audio pipeline) is imported to a USoundWave with a licence tag and a CCGS_AUDIO IMPORT line (UInterchangeAudioTranslator_WAV, UInterchangeAudioSoundWaveFactory). General import: ue-import-interchange."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, sound-designer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Engine audio runtime, AudioMixer, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools (official Interchange audio import and a licence receipt). Complements `ue-import-interchange` and `ue-interchange-58`.

# WAV / Interchange sound import with a licence tag

General Interchange planner/executor work stays in `ue-import-interchange` and `ue-interchange-58`. This skill is the sound-only pass: a WAV (or another format only after its official translator is confirmed on this pin) becomes a `USoundWave` through the official Interchange audio types, and every imported wave carries a licence tag in the project's existing receipt or asset-licence scheme.

Official types on both pins, under the default-on `Interchange` plugin:

- `UInterchangeAudioTranslator_WAV` — `Engine/Plugins/Interchange/Runtime/Source/Import/Public/Audio/Formats/InterchangeAudioTranslator_WAV.h`
- `UInterchangeAudioSoundWaveFactory` — `.../Import/Public/Audio/InterchangeAudioSoundWaveFactory.h`
- `UInterchangeGenericAudioPipeline` — `.../Pipelines/Public/InterchangeGenericAudioPipeline.h`
- Factory node `UInterchangeAudioSoundWaveFactoryNode`

Other official translators exist on both pins (AIF, AIFF, FLAC, MP3, OGG, OPUS). Use one only after confirming the header on this pin. Do not invent `UInterchangeSoundWaveFactory` or `UInterchangeWavTranslator` — those names were not found.

The skill text is `wlasny_PP`. The imported bytes are not: record the licence tag (for example the project's own tag, or a declared third-party licence) before the import is considered done. An import with no licence tag is FAIL. Use exactly one CCGS asset provenance tag: `wlasny_PP` (recorded from scratch by the project), `producent_1_1` (unchanged third-party or Epic file), `pochodny_od_producenta` (edited third-party file) or `licencja_nieznana` (unknown - blocks commercial use and counts as FAIL for a product build).

Proof host: no `-nosound` is required for a factory import that does not play, but if the proof also plays the wave, follow the same audio-host rules (`-AllowCommandletAudio` on commandlets; never `-nosound`; 5.7.4 `-RenderOffScreen`).

The host must print:

`CCGS_AUDIO IMPORT pin=<5.7.4|5.8.4> wave=<asset> licence=<tag> bytes=<int>`

FAIL if the line is missing, if `licence` is empty or not one of the four tags, if it is `licencja_nieznana` for a product build, if `bytes` is 0, or if the result is not a `USoundWave`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `Interchange` (`EnabledByDefault` true) | available | available |
| `UInterchangeAudioTranslator_WAV`, `UInterchangeAudioSoundWaveFactory`, `UInterchangeGenericAudioPipeline` | available | available |
| `USoundWave` | available | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a WAV (or pin-confirmed Interchange audio format) is imported to `USoundWave` and must carry a licence tag plus `CCGS_AUDIO IMPORT`. Do NOT use it for: general Interchange planner/executor work (`ue-import-interchange`, `ue-interchange-58`); MetaSound authoring (`ue-audio-metasound-assets`); skipping the licence tag.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the source file, the expected translator, the destination path, and the licence tag that must be recorded.
3. Confirm plugin `Interchange` and the official audio types on this pin (`UInterchangeAudioTranslator_WAV` for WAV, or another translator only after its header is confirmed). Do not use unsourced factory names.
4. Refuse to import when the licence tag is missing. Run the Interchange audio pipeline / factory to produce a `USoundWave` only after a lock and "May I write this to [path]?".
5. Capture `CCGS_AUDIO IMPORT` with `licence` and `bytes`. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`. FAIL if `licence` is empty, `bytes` is 0, or the object is not `USoundWave`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`.
- NEVER report PASS when the `CCGS_AUDIO` line is missing or when a written FAIL threshold is crossed.
- NEVER import audio without a recorded licence tag.
- NEVER invent factory or translator names such as `UInterchangeSoundWaveFactory`; use the official `UInterchangeAudio*` types.
- NEVER redo the general Interchange planner/executor contract from `ue-import-interchange`.
- NEVER paste official Interchange source into the project as original text.

### 4. Definition of Done (evidence required)

- Required evidence: the source path, the translator and factory used, the licence tag, the resulting `USoundWave` path, and a `CCGS_AUDIO IMPORT pin=... wave=... licence=... bytes=...` line.
- FAIL if the line is missing, if `licence` is empty, if `bytes` is 0, if the result is not a `USoundWave`, or if an unsourced factory name was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Translator is `UInterchangeAudioTranslator_WAV` or another header-confirmed official audio translator
- [ ] Factory is `UInterchangeAudioSoundWaveFactory`
- [ ] Result object is `USoundWave`
- [ ] Licence tag is recorded and present in the proof line
- [ ] `bytes` is greater than 0
- [ ] 5.7.4 editor hosts used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Interchange is default-on. The WAV translator, sound-wave factory, generic audio pipeline and `USoundWave` were found. A live import was not executed in this staging pass. |
| 5.8.4 | The same official audio Interchange types are present. A live import was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: using a guessed factory name will not compile or import. Stick to `UInterchangeAudioTranslator_WAV` and `UInterchangeAudioSoundWaveFactory`.
- 5.8.4: do not pull 5.8-only Interchange plugins (for example cloth/AxF stacks) into a WAV import.
- Both pins: a successful factory call with no licence tag is still FAIL. The skill text being `wlasny_PP` does not licence the WAV bytes.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Interchange/Runtime/Source/Import/Public/Audio/` and `Pipelines/Public/InterchangeGenericAudioPipeline.h`. Plugin `Interchange.uplugin`.
<!-- skill-contract:end -->
