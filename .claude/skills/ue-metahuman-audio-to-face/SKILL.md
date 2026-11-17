---
name: ue-metahuman-audio-to-face
description: "MUST use when official MetaHuman audio-to-face / speech-to-performance is configured or proven (UMetaHumanSpeechToPerformance, speech-to-AnimSequence and LevelSequence settings). Camera capture stays in ue-metahuman-animator."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [sound-designer, systems-designer, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official MetaHuman, RigLogic, LiveLinkFaceImporter and installed Marketplace MetaHuman plugin trees of the 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Licence note:** MetaHuman content (characters, DNA, performances, bundled grooms and similar assets) is under Epic's MetaHuman licence and is limited to Unreal Engine use. This skill's text is `wlasny_PP` and does not restate the licence wording. Confirm the current terms on the official MetaHuman page before shipping. Do not treat third-party Marketplace extras as official Epic plugins. Asset provenance tag for MetaHuman content: `producent_1_1` when unchanged, `pochodny_od_producenta` when edited or exported; MetaHuman content is never tagged `wlasny_PP` (only this skill text is).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Audio / performance (speech to MetaHuman face). Complements `ue-metahuman-animator`.

# MetaHuman audio-to-face

Camera and Live Link Face capture stay in `ue-metahuman-animator`. This skill covers the official speech-to-performance path that lives in the `MetaHuman` (Animator) plugin module `MetaHumanBatchProcessor`.

On both pins the types are `UMetaHumanSpeechToPerformance`, `UMetaHumanSpeechToAnimSequenceProcessingSettings`, `UMetaHumanSpeechToLevelSequenceSettings`, `UMetaHumanExportAnimSequenceSettings`, `UMetaHumanExportLevelSequenceSettings`, and `FMetaHumanSpeechProcessingSettings` (`MetaHumanSpeechProcessingSettings.h`). The settings object includes `bGenerateBlinks`, channel-mix options, a process mask, solve overrides, and `TargetMetaHumanClass`. Do not invent a function named `ProcessAudio` or `RunSpeech2Face`. Invoke only an official batch or editor entry point that you have confirmed on this pin's headers, or report `NOT SOURCEABLE`.

The `MetaHuman` plugin has no `EnabledByDefault` field (treat as not default). Enable it only after sign-off, a lock, and "May I write this to [path]?". `MetaHumanSpeech2Face` is a module of that plugin on both pins, not a separate Marketplace plugin.

Do not require `MetaHumanBodyTracker` (5.8 Marketplace only) or `MetaHumanAnimationTools` (5.8 only) for audio-to-face.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UMetaHumanSpeechToPerformance`, `UMetaHumanSpeechToAnimSequenceProcessingSettings`, `UMetaHumanSpeechToLevelSequenceSettings`, `FMetaHumanSpeechProcessingSettings` | available | available |
| Module `MetaHumanSpeech2Face` inside plugin `MetaHuman` | available | available |
| Invented `ProcessAudio` / `RunSpeech2Face` | not found | not found |

## Proof

Run the official speech-to-performance (or speech-to-anim-sequence) path, then log `CCGS_MH pin=<5.7.4|5.8.4> count=<int> time_ms=<float>`. `count` is the official number of solved performances or exported sequences written in the plan. `time_ms` is a named wall-clock around that path, or a confirmed stat if one exists on this pin. FAIL if no official output asset is produced, if `count` is outside min/max, if `time_ms` exceeds the cap, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official MetaHuman audio-to-face or speech-to-performance is set up or proven. Do NOT use it for: stereo or Live Link Face camera capture (`ue-metahuman-animator`); character creation (`ue-metahuman-creator`); inventing a `ProcessAudio` API; MetaHuman crowds (`ue-metahuman-crowds`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the audio source, the target MetaHuman class or skeleton, the speech settings asset, and the min/max `count` and `time_ms` cap.
3. Confirm `UMetaHumanSpeechToPerformance` (or the official sequence settings type in scope) on this pin. Enable the `MetaHuman` plugin only after sign-off, a lock, and "May I write this to [path]?".
4. Invoke only a confirmed official entry point. Record licence/provenance for the performance and the character. Do not require 5.8-only BodyTracker or AnimationTools plugins.
5. Run the headless or editor host and emit `CCGS_MH`. On 5.7.4 use `-RenderOffScreen`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent `ProcessAudio` or `RunSpeech2Face`.
- NEVER require `MetaHumanBodyTracker` or `MetaHumanAnimationTools` on 5.7.4.
- NEVER ignore the MetaHuman licence for the character or the generated performance.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when no official output asset exists or when the `CCGS_MH` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the speech settings, the official output sequence or performance, a licence note, and a `CCGS_MH pin=... count=... time_ms=...` line against pre-written thresholds.
- FAIL if the official output is missing, if `count` is outside min/max, if `time_ms` exceeds the cap, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Types are official `UMetaHumanSpeechTo*` / `FMetaHumanSpeechProcessingSettings`
- [ ] The invoke path was confirmed on this pin's headers
- [ ] 5.8-only capture plugins were not required on 5.7.4
- [ ] Licence for character and performance was recorded
- [ ] `count` came from official outputs, not a guessed frame helper
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official speech-to-performance and speech-to-sequence settings types are present in the `MetaHuman` plugin. A live audio-to-face run was not executed in this staging pass. |
| 5.8.4 | The same official types are present. A live audio-to-face run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort before the batch processor writes a sequence, so `count` looks like zero. That is a host failure. Do not pull in the 5.8 Marketplace BodyTracker plugin.
- 5.8.4: `MetaHumanAnimationTools` is not required for speech-to-performance and must not be treated as present on 5.7.4.
- Both pins: settings assets are not the solver. Creating `UMetaHumanSpeechToPerformance` without a confirmed invoke path produces no animation and is not a PASS. `TargetMetaHumanClass` must point at an official MetaHuman blueprint or the solve has nothing to drive.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MetaHuman Animator / BatchProcessor trees on 2026-11-17.
- `MetaHumanSpeechProcessingSettings.h`
<!-- skill-contract:end -->
