---
licence: wlasny_PP
agent: writer
zrodlo: wlasny_PP
---

# Prompts for agent `writer`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-writer-01 — Lore guard for one existing player-facing text

- **Agent:** `writer`
- **Skill:** `lore-guard` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing dialogue, lore entry, item description, or environment text, indicated in the task.
- **Place:** An existing text file indicated in the task, for example under `design/narrative/`.
- **Context:** A sentence without a source is not lore. The prompt does not add sectors, text, or assets of a game that is not in this repository.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated text: claims that require a source. Out of scope: a new act, new characters, translation, the whole canon.
- **Criterion:** Every claim in the text is with a source or without a source. No new line is added.
- **Large task:**
  1. List the claims from the indicated text. **Point criterion:** The list comes from the file.
     A failed point starts over. The next point waits.
  2. Check the source of each claim. **Point criterion:** A missing source is a mark, not new content.
     A failed point starts over. The next point waits.
  3. Record the report, without editing the text. **Point criterion:** The file stays untouched.
     A failed point starts over. The next point waits.

## P-writer-02 — Review of one existing conversation and its identifiers

- **Agent:** `writer`
- **Skill:** `disc-dialogue-systems` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing graph or dialogue file (Ink, Yarn, JSON, or another format already used in the input).
- **Place:** An existing dialogue file indicated in the task.
- **Context:** One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Review
- **Scope:** Only the indicated conversation: lines, choices, conditions, and localization identifiers already present. Out of scope: a new act, a new dialogue system, adding endings. The skill is engine-independent; the pins remain 5.7.4 and 5.8.4.
- **Criterion:** The report points out missing identifiers, dead choices, and lines without a source, if the lore requires it. No new line is written.
- **Large task:**
  1. Record the lines, choices, and identifiers of the indicated conversation. **Point criterion:** The list comes from the file.
     A failed point starts over. The next point waits.
  2. Review the completeness of the identifiers and the consistency of the choices. **Point criterion:** Every gap points to a node in the file.
     A failed point starts over. The next point waits.
  3. Record the report, without editing the dialogue. **Point criterion:** The dialogue file stays untouched.
     A failed point starts over. The next point waits.

## P-writer-03 — Recording descriptions from one string table or widget

- **Agent:** `writer`
- **Skill:** `ue-ui-string-tables` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing `UStringTable`, an existing `FText` set, or an existing widget with item, ability, or interface descriptions, indicated in the task.
- **Place:** An existing table asset or widget indicated in the task.
- **Context:** The skill is not for running GatherText or for inventing translations.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated set of player-facing descriptions. Out of scope: translations, a new item, the whole dictionary, a gather commandlet.
- **Criterion:** The record shows the keys and texts already present, and hardcoded strings if any exist. No new description is added as a fact. The line `CCGS_UI STRINGS` or a list of hardcoded strings ends the work.
- **Large task:**
  1. Record the keys and texts from the indicated table or widget. **Point criterion:** The list comes from the asset.
     A failed point starts over. The next point waits.
  2. Mark hardcoded strings and missing keys, without writing new entries. **Point criterion:** A missing key is a gap, not new text.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI STRINGS` or the record, without editing. **Point criterion:** The table and the widget stay untouched.
     A failed point starts over. The next point waits.

## P-writer-04 — Extraction of writer text for a string freeze

- **Agent:** `writer`
- **Skill:** `localize` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An indicated existing set of player-facing texts (dialogue, descriptions, environment text) and, if it exists, an existing string-freeze record.
- **Place:** An existing text file indicated in the task, or a freeze record.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Extract
- **Scope:** Only the indicated text set: which texts are already fit to freeze, which are hardcoded, which are still changing in editorial. Out of scope: translation, VO, the whole project, new lines.
- **Criterion:** The list splits texts into ready to freeze, still open, and hardcoded. No text is translated or added.
- **Large task:**
  1. Extract from the indicated set the player-facing texts and their places. **Point criterion:** Every text has a relative path and a place in the file.
     A failed point starts over. The next point waits.
  2. Mark the state against the freeze, if a freeze record exists; otherwise mark the lack of a record. **Point criterion:** A missing record is not replaced by a new freeze date.
     A failed point starts over. The next point waits.
  3. Record the list for review, without editing texts and without new locales. **Point criterion:** The source files stay untouched.
     A failed point starts over. The next point waits.

## P-writer-05 — Recording lines from the track of one dialogue sequence

- **Agent:** `writer`
- **Skill:** `ue-cine-dialogue-subtitles` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing sequence with a text track or dialogue audio, indicated in the task.
- **Place:** An existing sequence indicated in the task.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4. The prompt does not add lines.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated sequence: the existing `UMovieSceneTextTrack` / `UMovieSceneTextSection` and `UMovieSceneAudioSection`. Out of scope: new dialogue, translations, the whole film, types outside the skill.
- **Criterion:** The list of lines and timings comes from the track. The line `CCGS_CINE DIAL` or an explicit lack of data ends the work. No line is added to the track.
- **Large task:**
  1. Record the existing text and audio sections from the track of the indicated sequence. **Point criterion:** The list comes from the sequence.
     A failed point starts over. The next point waits.
  2. Mark lines without text, without timing, or without a source, if the text claims a world fact. **Point criterion:** A gap points to a section on the track, not to a new line.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_CINE DIAL` or the lack of data, without editing the sequence. **Point criterion:** The sequence stays untouched.
     A failed point starts over. The next point waits.
