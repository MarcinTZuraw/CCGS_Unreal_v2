---
licence: wlasny_PP
agent: sound-designer
zrodlo: wlasny_PP
---

# Prompts for agent `sound-designer`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-sound-designer-01 — Classification of one existing MetaSound asset

- **Agent:** `sound-designer`
- **Skill:** `ue-audio-metasound-assets` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing MetaSound asset (Source, Patch, or Preset) indicated in the task.
- **Place:** An existing MetaSound asset indicated in the task.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Mark
- **Scope:** Only the indicated asset: Source / Patch / Preset classification and playback evidence according to the skill. Out of scope: new C++ nodes, the whole sound bank, changing the mix.
- **Criterion:** The note gives the asset type from the skill and ends with the line `CCGS_AUDIO META_ASSET` or an explicit lack of evidence or of consent. The asset is not rewritten.
- **Large task:**
  1. Read the indicated asset and mark whether it is a Source, a Patch, or a Preset. **Point criterion:** The type comes from the asset. Uncertainty is recorded, not guessed as another type.
     A failed point starts over. The next point waits.
  2. Check whether existing playback evidence exists. Do not create a new asset. **Point criterion:** The evidence has a source or is "missing". Lack of consent for a script stops playback.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_AUDIO META_ASSET` or an explicit gap. **Point criterion:** The asset stays untouched.
     A failed point starts over. The next point waits.

## P-sound-designer-02 — Check of the import of one WAV file into a SoundWave

- **Agent:** `sound-designer`
- **Skill:** `ue-audio-import-wav` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing WAV file or one existing `USoundWave`, and an existing licence record of that asset, indicated in the task.
- **Place:** An existing WAV file, `USoundWave` asset, or licence record indicated in the task.
- **Context:** An asset without a licence tag does not proceed as ready.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Verify
- **Scope:** Only the indicated WAV import (or an existing audio Interchange run) into `USoundWave`, plus the licence tag and the line `CCGS_AUDIO IMPORT`. Out of scope: the whole bank, a new recording, MetaSound, inventing an Interchange factory.
- **Criterion:** The report confirms the licence tag and the line `CCGS_AUDIO IMPORT`, or marks their absence. No new sound is imported without confirmation and consent.
- **Large task:**
  1. Determine whether the indicated WAV or `USoundWave` already exists and whether it has a licence tag. **Point criterion:** The tag has a source in the licence record or is "missing".
     A failed point starts over. The next point waits.
  2. Verify whether the line `CCGS_AUDIO IMPORT` already exists, or whether the import may be started at all. **Point criterion:** Lack of consent or lack of a licence stops the import.
     A failed point starts over. The next point waits.
  3. Record the verdict, without an import and without overwriting the asset. **Point criterion:** The project stays untouched in this run.
     A failed point starts over. The next point waits.

## P-sound-designer-03 — Check of the submix, spatialization, and attenuation of one sound

- **Agent:** `sound-designer`
- **Skill:** `ue-audio-submix-spatial` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing sound or event, and existing submix, spatialization, or attenuation assets, indicated in the task.
- **Place:** An existing sound indicated in the task, and the related attenuation or submix assets.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated sound: submix routing, submix effects, spatialization, and attenuation already tied in. Out of scope: a new bus, the whole mix, Audio Modulation, new APIs outside the skill.
- **Criterion:** The note ends with the line `CCGS_AUDIO SUBMIX` or a list of missing ties. No new submix is created.
- **Large task:**
  1. Record the existing routing, attenuation, and spatialization of the indicated sound. **Point criterion:** Names come from the asset. A missing tie is explicit.
     A failed point starts over. The next point waits.
  2. Check them against the skill, without adding effects. **Point criterion:** No types appear outside the skill and the input.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_AUDIO SUBMIX` or the gaps, without editing the asset. **Point criterion:** The sound stays untouched.
     A failed point starts over. The next point waits.

## P-sound-designer-04 — Check of the concurrency limit of one sound event

- **Agent:** `sound-designer`
- **Skill:** `ue-audio-concurrency-voices` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing `USoundConcurrency` asset, or an existing record of the concurrency limit of the indicated event, indicated in the task.
- **Place:** An existing concurrency asset indicated in the task, or a limit record.
- **Context:** A budget is not set by the phrase "make a profile".
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Compare
- **Scope:** Only the indicated limit: `USoundConcurrency`, `EMaxConcurrentResolutionRule`, or the official `FAudioDevice` channel limits named in the skill. Out of scope: the whole mix, new CVars, the render frame budget.
- **Criterion:** The comparison ends with the line `CCGS_AUDIO CONCUR` or an explicit lack of a limit asset. The limit is not changed in this run.
- **Large task:**
  1. Record the existing limit and resolution rule from the indicated asset or record. **Point criterion:** Values come from the input. A missing asset is explicit.
     A failed point starts over. The next point waits.
  2. Compare them with the types and rules of the skill, without inventing new rules. **Point criterion:** Type names come from the skill or from the asset.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_AUDIO CONCUR` or the gap, without editing the limit. **Point criterion:** The concurrency asset stays untouched.
     A failed point starts over. The next point waits.

## P-sound-designer-05 — Recording weather hooks for one set of sounds

- **Agent:** `sound-designer`
- **Skill:** `ue-weather-audio-and-gameplay-hooks` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing weather description or an existing weather-state owner, and existing MetaSound inputs or atmosphere layers, indicated in the task.
- **Place:** An existing weather record indicated in the task, or an existing MetaSound with weather inputs.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated set: MetaSound inputs fed by the weather owner (rain, wind, thunder delay), atmosphere layers already described. Out of scope: a new weather system, the whole map, new effects, gameplay hooks beyond those already in the input.
- **Criterion:** The record shows which inputs are already tied in and which are missing from the existing record. No new input is added.
- **Large task:**
  1. Record the existing weather inputs and atmosphere layers from the input. **Point criterion:** The list comes from the file or the asset.
     A failed point starts over. The next point waits.
  2. Mark missing ties against the skill, without creating new parameters. **Point criterion:** A gap is a question, not a new parameter.
     A failed point starts over. The next point waits.
  3. Record the list for review, without editing the MetaSound and without changing the weather. **Point criterion:** The assets stay untouched.
     A failed point starts over. The next point waits.
