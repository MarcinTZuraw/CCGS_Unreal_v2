---
licence: wlasny_PP
agent: creative-director
zrodlo: wlasny_PP
---

# Prompts for agent `creative-director`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-creative-director-01 — Examination of one idea before a GDD exists

- **Agent:** `creative-director`
- **Skill:** `brainstorm` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing problem sentence or one existing pillar record, indicated in the task. Not the whole game concept.
- **Place:** An existing pillar record, brief, or question indicated in the task.
- **Context:** One prompt does not cover the whole project. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Examine
- **Scope:** Only the indicated idea or the indicated pillar. Out of scope: a full GDD, architecture, production, a new world, a list of every system.
- **Criterion:** The note has three short variants of the indicated idea and one verdict: develop / defer / reject, with a reference to the existing pillar or brief. No variant becomes a project fact.
- **Large task:**
  1. Read the indicated sentence and the related pillar or brief, if one exists. **Point criterion:** The source is quoted. A missing pillar is explicit.
     A failed point starts over. The next point waits.
  2. Examine up to three variants of only this idea, without expanding the whole title. **Point criterion:** Every variant stays inside the scope of the indicated idea.
     A failed point starts over. The next point waits.
  3. Issue one verdict and hand it over for confirmation. Do not open a GDD in this run. **Point criterion:** No new design document is created as project truth.
     A failed point starts over. The next point waits.

## P-creative-director-02 — Review of one design document before handoff

- **Agent:** `creative-director`
- **Skill:** `design-review` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing GDD or one existing design document, indicated in the task.
- **Place:** An existing design document indicated in the task.
- **Context:** The result must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Review
- **Scope:** Only the indicated document: completeness, internal consistency, feasibility, agreement with the design standard. Out of scope: all GDDs at once, code, a new vision of the title.
- **Criterion:** The review verdict is unambiguous and points to gaps in the same document. The document is not overwritten without confirmation.
- **Large task:**
  1. Read the document and list the goals and the missing sections according to the skill. **Point criterion:** Gaps point to concrete places or missing headings in this file.
     A failed point starts over. The next point waits.
  2. Review internal consistency and feasibility at pins 5.7.4 and 5.8.4, without inventing APIs. **Point criterion:** Every feasibility doubt has a sentence in the document as its source.
     A failed point starts over. The next point waits.
  3. Issue a verdict and a list of fixes for confirmation. **Point criterion:** The source file stays untouched until confirmation.
     A failed point starts over. The next point waits.

## P-creative-director-03 — Search for contradictions between two indicated GDDs

- **Agent:** `creative-director`
- **Skill:** `review-all-gdds` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** Exactly two existing GDDs or two existing system documents, indicated in the task.
- **Place:** Two existing design files indicated in the task.
- **Context:** One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Compare
- **Scope:** Only these two documents: contradictions, the dominant strategy, an economic imbalance, or a departure from the pillar, if the pillar is in the input. Out of scope: the full set of all GDDs, fixing code, a new pillar.
- **Criterion:** The report lists only contradictions between these two files, with quotes. A lack of contradiction is recorded too. Other documents are not assessed.
- **Large task:**
  1. List claims from both documents that concern the same concepts. **Point criterion:** Every claim has a place in one of the two files.
     A failed point starts over. The next point waits.
  2. Compare the pairs and mark agreement or contradiction. **Point criterion:** A contradiction requires two quotes. A missing pair is not a contradiction.
     A failed point starts over. The next point waits.
  3. Record the report for review, without editing either GDD. **Point criterion:** Both files stay untouched.
     A failed point starts over. The next point waits.

## P-creative-director-04 — Assessment of scope growth against the original plan

- **Agent:** `creative-director`
- **Skill:** `scope-check` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing original plan or an existing milestone scope, and an existing list of current work, indicated in the task.
- **Place:** An existing plan indicated in the task and an existing scope list.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Indicate
- **Scope:** Only the indicated milestone or the indicated slice of the plan. Out of scope: the whole backlog forever, a cut without confirmation, a new scope.
- **Criterion:** The report shows added, removed, and unchanged items against the original plan, with a source. A cut recommendation waits for confirmation and does not remove work.
- **Large task:**
  1. Record the scope from the original plan and the current scope, only in the indicated slice. **Point criterion:** Both lists have a source in existing files.
     A failed point starts over. The next point waits.
  2. Indicate additions and any growth, with a short justification from the documents. **Point criterion:** No addition comes from memory or from a guess.
     A failed point starts over. The next point waits.
  3. Propose what stays and what returns for confirmation as a cut candidate. Cut nothing. **Point criterion:** No plan item is removed in this run.
     A failed point starts over. The next point waits.

## P-creative-director-05 — Determination of the criteria of one vertical slice

- **Agent:** `creative-director`
- **Skill:** `vertical-slice` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing GDD, an existing architecture, or an existing UX specification indicated as the basis of the slice, plus the indicated slice scope, if it is already recorded.
- **Place:** An existing slice-basis document indicated in the task.
- **Context:** One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Determine
- **Scope:** Only the criteria of one indicated vertical slice: what must be playable from the start to the end of the loop. Out of scope: building the slice, the whole title, new systems outside the basis documents.
- **Criterion:** The criterion list follows from existing documents and has checkable points. Nothing that is not in the basis enters the slice as a fact.
- **Large task:**
  1. List from the basis documents the elements already named as part of the slice or the loop. **Point criterion:** The list has sources. A missing slice record is explicit.
     A failed point starts over. The next point waits.
  2. Determine checkable end criteria for the slice only from those elements. **Point criterion:** Every criterion can be confirmed or refuted from the existing description.
     A failed point starts over. The next point waits.
  3. Hand the list over for confirmation. Do not start the build and do not add systems. **Point criterion:** No new system is added to the scope.
     A failed point starts over. The next point waits.
