---
licence: wlasny_PP
agent: audio-director
zrodlo: wlasny_PP
---

# Prompts for agent `audio-director`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-audio-director-01 — Review of the bus layout and loudness of one mix

- **Agent:** `audio-director`
- **Skill:** `disc-audio-design` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of buses, volume sliders, or a mix, indicated in the task.
- **Place:** An existing audio-direction file or an existing bus description indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Assess
- **Scope:** Only the existing bus layout and volume sliders in decibels and, if it is in the file, ducking music under dialogue. Out of scope: new events, new WAV assets, the whole soundtrack, inventing FMOD or Wwise buses that are not in the input.
- **Criterion:** The report collates the existing layout with the skill rules (buses, decibels, ducking). Gaps are questions, not new buses.
- **Large task:**
  1. Record the existing buses and sliders from the indicated file. **Point criterion:** The list comes from the file. No new bus.
     A failed point starts over. The next point waits.
  2. Assess whether loudness is described in decibels and whether ducking music under dialogue is described, if that case is in the task scope. **Point criterion:** Every assessment has a quote or a mark that the record is missing.
     A failed point starts over. The next point waits.
  3. Record recommendations as a list of fixes for confirmation, without changing assets. **Point criterion:** The mix in the project stays untouched.
     A failed point starts over. The next point waits.

## P-audio-director-02 — Diagnosis of one mix problem in Audio Insights

- **Agent:** `audio-director`
- **Skill:** `ue-audio-insights` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** A description of one existing audio problem (for example too loud, too many voices, a missing event) and, if it exists, an existing Audio Insights session record.
- **Place:** An existing measurement record indicated in the task, or `production/team/audio-director/notes.md`.
- **Context:** Audio cost and behavior are confirmed by the measurement described in the skill, not by guessing a budget.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Verify
- **Scope:** Only one indicated problem and the Audio Insights tools named in the skill (live preview, loudness measurement, signal flow, event log, graphs). The Waveform Editor is available only on pin 5.8.4 and only when the task indicates it. Out of scope: setting a new frame budget, the whole mix, new MetaSounds.
- **Criterion:** The note ties the symptom to an existing measurement, or states that the measurement was not performed because there is no consent for a script or no session. A budget of 60 frames is not adopted as the project budget.
- **Large task:**
  1. Record the symptom in one sentence and indicate which Audio Insights view the skill says to use. **Point criterion:** The view comes from the skill. The Waveform Editor is marked ONLY 5.8.4, if it comes into play at all.
     A failed point starts over. The next point waits.
  2. Collate the symptom with an existing measurement, or mark the lack of a measurement. **Point criterion:** No new budget is created. A missing measurement is not replaced by a guess.
     A failed point starts over. The next point waits.
  3. Give one conclusion: confirmed / unconfirmed / needs a measurement after consent. **Point criterion:** The conclusion does not change assets and does not start the editor without consent.
     A failed point starts over. The next point waits.

## P-audio-director-03 — Check of submix structure and concurrency in MetaSounds

- **Agent:** `audio-director`
- **Skill:** `ue-metasounds` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of audio events, or an existing structure of MetaSound sources, patches, and presets, indicated in the task.
- **Place:** An existing event description indicated in the task, or an existing MetaSound asset.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated structure: source / patch / preset, attenuation, concurrency, and submix already described in the input. Out of scope: new C++ nodes, Quartz, a new soundtrack, changing every event.
- **Criterion:** The report confirms or denies that the indicated structure agrees with the skill, with a reference to existing names. No new events.
- **Large task:**
  1. Record from the input the existing sources, patches, presets, submix, and concurrency rules. **Point criterion:** Names come from the input. A missing name is missing data.
     A failed point starts over. The next point waits.
  2. Compare that record with the requirements of the skill `ue-metasounds`. **Point criterion:** Every departure points to an existing name or a missing record.
     A failed point starts over. The next point waits.
  3. Record the verdict and a list of fixes for confirmation, without editing assets. **Point criterion:** The audio project stays untouched.
     A failed point starts over. The next point waits.

## P-audio-director-04 — Check of the direction of subtitles and closed audio description

- **Agent:** `audio-director`
- **Skill:** `ue-audio-subtitles` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing record of subtitles or closed captions, or an existing audio asset with timing, indicated in the task.
- **Place:** An existing subtitle file indicated in the task, a `SoundBase` asset, or an audio-direction note.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated set of subtitles or captions: timing from `SoundBase`, multiple captions on an asset, the state of `UEngine::bSubtitlesEnabled`, if it is in the input. Out of scope: translations into new locales, new dialogue, the whole film.
- **Criterion:** The record shows what is already tied to the indicated asset, and whether enabling subtitles is documented. Nothing is translated and nothing is added as a new line.
- **Large task:**
  1. Read the indicated asset or file and list the existing captions and their timing. **Point criterion:** The list comes from the input. A lack of captions is explicit.
     A failed point starts over. The next point waits.
  2. Check whether the skill elements (timing from `SoundBase`, multiple captions, the enable flag) are described. **Point criterion:** Every element has a state: present / missing / does not apply to this asset.
     A failed point starts over. The next point waits.
  3. Record the direction of fixes for confirmation, without editing the asset and without new translations. **Point criterion:** No line is added.
     A failed point starts over. The next point waits.

## P-audio-director-05 — Verification of the voice budget and mixer time

- **Agent:** `audio-director`
- **Skill:** `ue-audio-perf-budgets` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing record of channel limits or the audio budget, if one exists, and an indicated device or profile from an existing document.
- **Place:** An existing budget record indicated in the task, or `production/team/audio-director/notes.md`.
- **Context:** A budget is not set by the phrase "make a profile". The default 60 frames is not the project budget.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Collate
- **Scope:** Only the official limits named in the skill: `FAudioDevice::GetMaxChannels`, `au.SetAudioChannelCount`, and optionally `au.EnableRelativeRenderCostVoiceLimit`, against the existing record. Out of scope: inventing new CVars, the render frame budget, changing the whole mix.
- **Criterion:** The note ends with the line `CCGS_AUDIO PERF` or an explicit lack of a measurement or of consent. Only names from the skill or from an existing file are used.
- **Large task:**
  1. List the official limits from the skill and compare them with the existing budget record, if one exists. **Point criterion:** No limit appears outside the skill and the existing file.
     A failed point starts over. The next point waits.
  2. Mark whether the line `CCGS_AUDIO PERF` can be issued without consent for a script. **Point criterion:** Lack of consent gives the verdict "measurement not performed", not a default budget.
     A failed point starts over. The next point waits.
  3. Record the conclusion and stop before changing `au.SetAudioChannelCount`. **Point criterion:** No CVar is changed in this run.
     A failed point starts over. The next point waits.
