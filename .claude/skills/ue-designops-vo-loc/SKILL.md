---
name: ue-designops-vo-loc
description: "MUST use when localized voice-over on official UDialogueWave / UDialogueVoice assets must be proven with a CCGS_DESIGNOPS VOLOC line. Do not invent spoken lines or redo caption-plugin timing in ue-audio-subtitles."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [localization-lead, audio-director, writer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Localized voice-over via official Dialogue Wave / Dialogue Voice assets. Complements `localize` (string freeze), `ue-audio-subtitles` (caption plugin timing), `ue-cine-dialogue-subtitles` (Sequencer text/audio sections), and `ue-designops-rtl` (text flow).

# Voice-over localization

This skill checks one existing `UDialogueWave` (and its `UDialogueVoice` / context mappings) for localized spoken text, subtitles, and recorded audio. It does not invent lines and it does not replace `ue-audio-subtitles`.

Verified on both 5.7.4 and 5.8.4 in `DialogueWave.h` and `DialogueVoice.h`:

- `UDialogueWave` : `UObject`, with `FString SpokenText`, optional `FString SubtitleOverride` (edit condition `bOverride_SubtitleOverride`), `TArray<FDialogueContextMapping> ContextMappings`, and `FGuid LocalizationGUID`
- `FDialogueContextMapping` includes `TObjectPtr<USoundWave> SoundWave` for the recorded line of that context
- `GetLocalizedSpokenText()` / `GetLocalizedSpokenText(const FDialogueContext&)` / `GetLocalizedSpokenText(const FDialogueContextMapping&)`
- `GetLocalizedSubtitle()` and the context overloads
- `GetContextLocalizationKey` and `GetContextRecordedAudioFilename` (context and mapping overloads)
- `GetWaveFromContext(const FDialogueContextMapping& ContextMapping)`
- `FDialogueConstants::DialogueNamespace`, `DialogueNotesNamespace`, `SubtitleKeySuffix`
- `UDialogueVoice` with `TEnumAsByte<EGrammaticalGender::Type> Gender` and a plurality field

`SpokenText` and `SubtitleOverride` are `FString` source fields; player-facing localized text is read from `GetLocalizedSpokenText` / `GetLocalizedSubtitle`, not invented here. A context required to have audio FAILs if `SoundWave` is null. Do not invent a culture CVar on `USoundWave`.

Proof line:

`CCGS_DESIGNOPS VOLOC pin=<5.7.4|5.8.4> wave=<path> contexts=<int> with_audio=<int> localized_text=<int>`

FAIL if the line is missing, `contexts` is 0, a required context has a null `SoundWave`, `localized_text` is 0 when `SpokenText` is non-empty, or a new spoken line was invented.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `UDialogueWave`, `UDialogueVoice`, `FDialogueContextMapping::SoundWave` | available | available |
| `GetLocalizedSpokenText`, `GetLocalizedSubtitle`, `GetContextLocalizationKey`, `GetContextRecordedAudioFilename` | available | available |
| Invented `USoundWave` culture CVar | forbidden | forbidden |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when localized voice-over on official `UDialogueWave` / `UDialogueVoice` assets must emit `CCGS_DESIGNOPS VOLOC`. Do NOT use it for: caption-plugin timing (`ue-audio-subtitles`), Sequencer text/audio sections (`ue-cine-dialogue-subtitles`), string-table authoring (`ue-ui-string-tables`), or RTL flow (`ue-designops-rtl`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing `UDialogueWave` path, the required contexts, and whether audio is required for those contexts.
3. Confirm `UDialogueWave` fields (`SpokenText`, `SubtitleOverride`, `ContextMappings`, `LocalizationGUID`) and `GetLocalizedSpokenText` / `GetLocalizedSubtitle` / `GetContextLocalizationKey` / `GetContextRecordedAudioFilename` on this pin. Do not invent a `USoundWave` culture CVar.
4. For each required context, record `SoundWave` (or a null), the localization key, and whether `GetLocalizedSpokenText` returns non-empty text when `SpokenText` is non-empty. Do not invent a line.
5. Capture `CCGS_DESIGNOPS VOLOC`. FAIL if `contexts` is 0, a required context has no `SoundWave`, or localized text is empty while `SpokenText` is not.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a spoken line, a subtitle, or a `USoundWave` culture CVar.
- NEVER redo `ue-audio-subtitles` caption-plugin timing or Sequencer text tracks here.
- NEVER treat the raw `SpokenText` `FString` as the localized player-facing text; use `GetLocalizedSpokenText`.

### 4. Definition of Done (evidence required)

- Required evidence: the wave path, the context table (SoundWave path or null, localization key, localized spoken/subtitle state), and a `CCGS_DESIGNOPS VOLOC pin=... wave=... contexts=... with_audio=... localized_text=...` line.
- FAIL if the line is missing, `contexts` is 0, a required context has a null `SoundWave`, `localized_text` is 0 while `SpokenText` is non-empty, or a new line was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Wave is an existing UDialogueWave cited by path
- [ ] Every required context was recorded
- [ ] Required audio contexts have a non-null SoundWave
- [ ] Localized text was read via GetLocalizedSpokenText / GetLocalizedSubtitle, not invented
- [ ] No USoundWave culture CVar was invented
- [ ] `CCGS_DESIGNOPS VOLOC` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UDialogueWave`, `UDialogueVoice`, `FDialogueContextMapping`, `GetLocalizedSpokenText`, `GetLocalizedSubtitle`, `GetContextLocalizationKey` and `GetContextRecordedAudioFilename` were found in the official 5.7 tree. A live VO play session was not executed in this staging pass. |
| 5.8.4 | The same Dialogue Wave / Voice types and methods were found in the official 5.8 tree. A live VO play session was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Do not treat `SpokenText` (an FString) as already localized. Call `GetLocalizedSpokenText`.
- 5.8.4: Same as 5.7.4.
- Both pins: Caption plugin timing stays in `ue-audio-subtitles`. Sequencer dialogue sections stay in `ue-cine-dialogue-subtitles`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- `Engine/Source/Runtime/Engine/Classes/Sound/DialogueWave.h`
- `Engine/Source/Runtime/Engine/Classes/Sound/DialogueVoice.h`

<!-- skill-contract:end -->
