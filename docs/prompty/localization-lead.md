---
licence: wlasny_PP
agent: localization-lead
zrodlo: wlasny_PP
---

# Prompts for agent `localization-lead`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-localization-lead-01 — Extraction of hardcoded text and the freeze state

- **Agent:** `localization-lead`
- **Skill:** `localize` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An indicated existing set of files, or one existing screen with player-facing text, and, if it exists, an existing string-freeze record.
- **Place:** An existing source file, string table, or freeze record indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Extract
- **Scope:** Only the indicated slice: hardcoded strings, existing tables, the freeze state. Out of scope: translation into new locales, recording VO, the whole project, inventing translations.
- **Criterion:** The report lists hardcoded strings with their place in the file and the freeze state (present / absent / broken). No text is translated in this run.
- **Large task:**
  1. Extract from the indicated slice the strings written in hard form and the strings already in tables. **Point criterion:** Every string has a relative path and a place in the file. No drive letters.
     A failed point starts over. The next point waits.
  2. Check whether the string freeze is recorded and whether the slice breaks it. **Point criterion:** The freeze state has a source or is "undocumented".
     A failed point starts over. The next point waits.
  3. Record the report, without editing texts and without new locales. **Point criterion:** The source files stay untouched.
     A failed point starts over. The next point waits.

## P-localization-lead-02 — Check of one UI text gather pass

- **Agent:** `localization-lead`
- **Skill:** `ue-ui-localization-gather` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing record of a Localization Dashboard or GatherText pass, or an indicated existing UI slice to gather, plus whether there is consent for a script.
- **Place:** An existing gather report indicated in the task, or `production/team/localization-lead/notes.md`.
- **Context:** Lack of consent for a script remains lack of consent.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Verify
- **Scope:** Only one UI text gather pass. The skill is not for inventing translations. Out of scope: new locales, translation, the whole project, a commandlet without consent.
- **Criterion:** The note ends with the line `CCGS_UI LOCGATHER` from an existing pass, or the verdict "pass not performed / no consent / input missing".
- **Large task:**
  1. Determine whether a Localization Dashboard or GatherText result already exists for the indicated slice. **Point criterion:** The existence of a result is confirmed by a file or marked as missing.
     A failed point starts over. The next point waits.
  2. If a result exists, verify whether it covers the indicated UI slice. If it does not exist, do not run a gather without consent. **Point criterion:** Lack of consent stops the script. A missing result is not replaced by a manual translation.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI LOCGATHER` or an explicit gap. **Point criterion:** No new translations are created.
     A failed point starts over. The next point waits.

## P-localization-lead-03 — Check of UI text in FText and string tables

- **Agent:** `localization-lead`
- **Skill:** `ue-ui-string-tables` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An indicated existing widget, C++ file, or `UStringTable` asset with player-facing text.
- **Place:** An existing widget, source file, or string table indicated in the task.
- **Context:** The result must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated slice: whether player text is in `FText` or in `UStringTable`. Out of scope: running GatherText, translations, the whole UI.
- **Criterion:** The report ends with the line `CCGS_UI STRINGS` or a list of hardcoded strings in the indicated slice. No text is translated.
- **Large task:**
  1. Record the player-facing texts in the indicated slice and their type (`FText`, table, hardcoded string). **Point criterion:** Every item has a place in the file or in the asset.
     A failed point starts over. The next point waits.
  2. Check agreement with the skill, without running commandlets. **Point criterion:** No new keys appear without a source in the slice.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI STRINGS` or a list of departures for confirmation. **Point criterion:** Files are not edited in this run.
     A failed point starts over. The next point waits.

## P-localization-lead-04 — Check of dialogue text on the track of one sequencer

- **Agent:** `localization-lead`
- **Skill:** `ue-cine-dialogue-subtitles` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing sequence with text or a dialogue path, indicated in the task.
- **Place:** An existing sequence (Level Sequence) indicated in the task, or its existing record.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated sequence: the text and audio tracks described in the skill (`UMovieSceneTextTrack`, `UMovieSceneTextSection`, `UMovieSceneAudioSection`). Out of scope: new translations, new dialogue, the whole film, inventing types outside the skill.
- **Criterion:** The list of lines and timings comes from the existing sequence. The line `CCGS_CINE DIAL` or an explicit lack of data ends the work. No line is added.
- **Large task:**
  1. Record the existing text and audio sections on the track of the indicated sequence. **Point criterion:** The list comes from the sequence. A missing track is explicit.
     A failed point starts over. The next point waits.
  2. Mark which lines have timing and which are empty, using only types from the skill. **Point criterion:** No types appear outside the skill.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_CINE DIAL` or the lack of data, without editing the sequence. **Point criterion:** The sequence stays untouched.
     A failed point starts over. The next point waits.

## P-localization-lead-05 — Comparison of audio subtitles with locale preparation

- **Agent:** `localization-lead`
- **Skill:** `ue-audio-subtitles` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing set of subtitles or closed captions under the indicated sound and, if it exists, an existing locale table.
- **Place:** An existing subtitle asset or caption file indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Compare
- **Scope:** Only the indicated subtitle set against locale preparation (keys, timing, the `UEngine::bSubtitlesEnabled` flag, if it is present). Out of scope: translating content, new dialogue, the whole film.
- **Criterion:** The report shows whether the subtitles are ready for locale gathering (key, timing, no hardcoded language in the asset), without creating translations.
- **Large task:**
  1. Record the existing captions, timing, and any keys. **Point criterion:** The list comes from the asset or the file.
     A failed point starts over. The next point waits.
  2. Compare them with the locale-preparation requirements, without translating. **Point criterion:** Every gap concerns a key, timing, or hardcoded text, not a new line.
     A failed point starts over. The next point waits.
  3. Record the result, without editing the asset and without new locales. **Point criterion:** The asset stays untouched.
     A failed point starts over. The next point waits.
