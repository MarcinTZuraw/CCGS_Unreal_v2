---
licence: wlasny_PP
agent: producer
zrodlo: wlasny_PP
---

# Prompts for agent `producer`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-producer-01 — Arrangement of a sprint plan from an existing milestone

- **Agent:** `producer`
- **Skill:** `sprint-plan` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing milestone, an existing list of completed work, and an existing capacity record, indicated in the task.
- **Place:** An existing milestone plan indicated in the task, or an existing sprint backlog.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Arrange
- **Scope:** Only one indicated sprint based on existing data. Out of scope: changing the milestone, a new product scope, implementation.
- **Criterion:** The sprint-plan draft contains only items from the input and does not exceed the recorded capacity, or it explicitly marks an overrun. The plan is not written without confirmation.
- **Large task:**
  1. Record the unfinished milestone items and the recorded capacity. **Point criterion:** The source is existing files. A missing capacity is explicit.
     A failed point starts over. The next point waits.
  2. Arrange a sprint proposal that does not add work outside the input. **Point criterion:** Every item has a source. A capacity overrun is marked, not hidden.
     A failed point starts over. The next point waits.
  3. Hand the draft over for confirmation, without overwriting the plan. **Point criterion:** The existing plan stays untouched until confirmation.
     A failed point starts over. The next point waits.

## P-producer-02 — Indication of scope growth in the indicated slice

- **Agent:** `producer`
- **Skill:** `scope-check` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing original plan of the slice and an existing list of the current scope, indicated in the task.
- **Place:** Existing plan and scope files indicated in the task.
- **Context:** One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Indicate
- **Scope:** Only the indicated slice of the plan. Out of scope: cutting work, the whole product, a new milestone.
- **Criterion:** The report shows additions, gaps, and unchanged items, with a source. No item is removed.
- **Large task:**
  1. Record the original scope and the current scope in the indicated slice. **Point criterion:** Both lists have a source.
     A failed point starts over. The next point waits.
  2. Indicate growth or a reduction. **Point criterion:** Every difference quotes both sources or an explicit absence.
     A failed point starts over. The next point waits.
  3. Propose questions for a decision, without cutting the scope. **Point criterion:** The plans stay untouched.
     A failed point starts over. The next point waits.

## P-producer-03 — Estimate of the effort of one indicated task

- **Agent:** `producer`
- **Skill:** `estimate` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing task, story, or card, indicated in the task, plus existing data on dependencies, velocity, or risk, if any exist.
- **Place:** An existing card or story indicated in the task.
- **Context:** The result must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Estimate
- **Scope:** Only the indicated task. Out of scope: the whole sprint, changing the task scope, implementation.
- **Criterion:** The estimate has a value, a confidence level, and sources (complexity, dependencies, velocity, risk) only from the input. Missing data lowers confidence; it is not replaced by a guess.
- **Large task:**
  1. List from the card the scope, dependencies, and known risks. **Point criterion:** The list comes from the card. A missing field is explicit.
     A failed point starts over. The next point waits.
  2. Estimate the effort with a confidence level, according to the skill. **Point criterion:** Every component of the estimate has a source or lowers confidence.
     A failed point starts over. The next point waits.
  3. Hand the estimate to review, without changing the card without confirmation. **Point criterion:** The card stays untouched until confirmation.
     A failed point starts over. The next point waits.

## P-producer-04 — Review of the progress of one milestone

- **Agent:** `producer`
- **Skill:** `milestone-review` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of one milestone and an existing progress or metrics list, indicated in the task.
- **Place:** An existing milestone document indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Assess
- **Scope:** Only the indicated milestone: completeness, quality insofar as it is measured, risk, a go / no-go recommendation. Out of scope: other milestones, changing the vision, implementation.
- **Criterion:** The go / no-go / data-missing verdict rests on existing goals and the progress list. A missing metric is not replaced by a feeling.
- **Large task:**
  1. Record the milestone goals and the existing progress. **Point criterion:** Every goal has a source in the document.
     A failed point starts over. The next point waits.
  2. Assess completeness and the recorded risks. **Point criterion:** Every assessment points to evidence or to a lack of evidence.
     A failed point starts over. The next point waits.
  3. Issue a recommendation and hand it over for confirmation, without changing the goals. **Point criterion:** The milestone document stays untouched.
     A failed point starts over. The next point waits.

## P-producer-05 — Check of readiness to pass one phase

- **Agent:** `producer`
- **Skill:** `gate-check` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An indicated existing phase (concept, pre-production, production, or release) and existing artifacts or a list of required artifacts.
- **Place:** An existing artifact list indicated in the task, or an existing phase document.
- **Context:** A change waits for confirmation. The review step is before the write, not after it.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Verify
- **Scope:** Only the indicated phase transition. The skill verdict: PASS / CONCERNS / NOT ASSESSED / FAIL. Out of scope: other phases, implementation, changing the engine pin.
- **Criterion:** The verdict is one of the four skill states, with a list of blockers and missing artifacts. The phase is not moved in this run.
- **Large task:**
  1. Record the artifacts required for the transition and those that already exist. **Point criterion:** Every artifact has a relative path or the state "missing".
     A failed point starts over. The next point waits.
  2. Verify the blockers only on that list. **Point criterion:** Blockers point to missing or defective artifacts from the input.
     A failed point starts over. The next point waits.
  3. Issue the verdict and stop before changing the phase. **Point criterion:** The phase state in the documents stays untouched until confirmation.
     A failed point starts over. The next point waits.
