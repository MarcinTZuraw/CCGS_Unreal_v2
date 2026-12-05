---
licence: wlasny_PP
agent: narrative-director
zrodlo: wlasny_PP
---

# Prompts for agent `narrative-director`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-narrative-director-01 — Lore guard for one existing record

- **Agent:** `narrative-director`
- **Skill:** `lore-guard` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing file under `design/narrative/`, or an indicated existing record of story, dialogue, or lore, for example an approved canon file in `design/narrative/`, if that is the one indicated.
- **Place:** An existing narrative file indicated in the task.
- **Context:** A sentence without a source is not lore. The prompt does not add sectors, text, or assets of a game that is not in this repository.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated file: whether every claim has a source. Out of scope: adding story, new characters, new locations, the whole canon.
- **Criterion:** The report marks every claim as with a source or without a source. No new lore sentence is added.
- **Large task:**
  1. List the claims from the indicated file. **Point criterion:** The list comes from the file. Nothing is added.
     A failed point starts over. The next point waits.
  2. Check whether each has a source according to the skill. **Point criterion:** A claim without a source is marked, not fixed with new content.
     A failed point starts over. The next point waits.
  3. Record the guard report, without editing the canon. **Point criterion:** The narrative file stays untouched.
     A failed point starts over. The next point waits.

## P-narrative-director-02 — Comparison of two documents for story contradictions

- **Agent:** `narrative-director`
- **Skill:** `consistency-check` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** Two existing documents (a GDD, canon, a registry, or a character record), indicated in the task, and the entity registry if it is needed.
- **Place:** Two existing files indicated in the task.
- **Context:** An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Compare
- **Scope:** Only these two documents: contradictory names, facts, and numbers that concern the story. Out of scope: a new story, the whole document set, mechanics beyond the facts in the files.
- **Criterion:** The report quotes contradictory pairs or states that there is no contradiction. The files are not corrected in this run.
- **Large task:**
  1. List from both files the facts about characters, places, and events. **Point criterion:** Every fact has a place in a file.
     A failed point starts over. The next point waits.
  2. Compare the pairs and mark contradiction or agreement. **Point criterion:** A contradiction requires two quotes.
     A failed point starts over. The next point waits.
  3. Record the report, without editing the documents and without adding lore. **Point criterion:** Both files stay untouched.
     A failed point starts over. The next point waits.

## P-narrative-director-03 — Assessment of the architecture of one existing dialogue tree

- **Agent:** `narrative-director`
- **Skill:** `disc-dialogue-systems` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing dialogue graph, Ink, Yarn, or JSON file, indicated in the task.
- **Place:** An existing dialogue file indicated in the task.
- **Context:** One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Assess
- **Scope:** Only the indicated graph: lines, choices, conditions, variables, localization identifiers already present. Out of scope: writing new acts, the whole dialogue system, inventing an engine, new endings without a source.
- **Criterion:** The assessment concerns the structure of the existing graph (dead branches, missing identifiers, conditions without a variable). No new line is added. The skill is engine-independent; the pins remain 5.7.4 and 5.8.4.
- **Large task:**
  1. Record the nodes, choices, and identifiers from the indicated graph. **Point criterion:** The list comes from the file.
     A failed point starts over. The next point waits.
  2. Assess dead branches, missing conditions, and missing localization identifiers. **Point criterion:** Every charge points to a node in the file.
     A failed point starts over. The next point waits.
  3. Record the assessment, without editing the dialogue. **Point criterion:** The dialogue file stays untouched.
     A failed point starts over. The next point waits.

## P-narrative-director-04 — Arrangement of narrative team coordination for one scene

- **Agent:** `narrative-director`
- **Skill:** `team-narrative` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of one scene, one act, or one story-driven level, indicated in the task.
- **Place:** An existing scene description indicated in the task.
- **Context:** Every task handoff is a task card.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Arrange
- **Scope:** Only the indicated scene: the split among narrative direction, the writer, the world builder, and the level designer. Out of scope: writing the scene, a new story, the whole act.
- **Criterion:** The draft of cards and the role split quotes only facts from the scene description. Cards are not written without confirmation.
- **Large task:**
  1. List from the description the scene goals and the deliveries already named (text, lore, space). **Point criterion:** The list comes from the description.
     A failed point starts over. The next point waits.
  2. Arrange the role split and the scope of each card, with an explicit out of scope. **Point criterion:** No role receives work outside the scene description.
     A failed point starts over. The next point waits.
  3. Hand the draft over for confirmation, without writing cards and without adding story. **Point criterion:** No card is created without consent. No lore is added.
     A failed point starts over. The next point waits.

## P-narrative-director-05 — Check of the structure of one story sequence

- **Agent:** `narrative-director`
- **Skill:** `ue-cine-sequencer-authoring` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing story sequence (Level Sequence) indicated in the task.
- **Place:** An existing sequence indicated in the task.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated sequence: shot tracks, subsequences, and take tracks described in the skill. Out of scope: validator tools and Ease from `ue-sequencer-anim-tools`, a new edit, adding dialogue, the whole film.
- **Criterion:** The report describes the existing structure and ends with the line `CCGS_CINE SEQ` or an explicit lack of data. The sequence is not rewritten.
- **Large task:**
  1. Record the shot tracks, subsequences, and take tracks already present in the indicated sequence. **Point criterion:** The list comes from the sequence.
     A failed point starts over. The next point waits.
  2. Check the completeness of the structure against the skill, without adding shots. **Point criterion:** Gaps point to existing tracks or to their absence.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_CINE SEQ` or the lack of data, without editing. **Point criterion:** The sequence stays untouched.
     A failed point starts over. The next point waits.
