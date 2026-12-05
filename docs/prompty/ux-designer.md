---
licence: wlasny_PP
agent: ux-designer
zrodlo: wlasny_PP
---

# Prompts for agent `ux-designer`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-ux-designer-01 — Specification of the UX of one screen or flow

- **Agent:** `ux-designer`
- **Skill:** `ux-design` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing UX specification, an existing player-journey record, or an existing description of one screen, indicated in the task.
- **Place:** An existing UX specification or player-journey file indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Specify
- **Scope:** Only the indicated screen, flow, or HUD. Out of scope: the whole product, implementation, a new mechanic, a full accessibility audit (that is a separate run).
- **Criterion:** The specification has the skill sections filled with a quote or marked as missing. The document is not overwritten without confirmation.
- **Large task:**
  1. List the existing flow steps and the elements of the indicated screen. **Point criterion:** The list comes from the file.
     A failed point starts over. The next point waits.
  2. Specify the missing sections as questions, including the accessibility minima already required by this skill, without expanding the scope to the whole product. **Point criterion:** A question is not a new screen.
     A failed point starts over. The next point waits.
  3. Hand the supplement to review before writing. **Point criterion:** The file stays untouched until confirmation.
     A failed point starts over. The next point waits.

## P-ux-designer-02 — Assessment of the readiness of one UX specification or HUD

- **Agent:** `ux-designer`
- **Skill:** `ux-review` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing UX specification, HUD design, or pattern library, indicated in the task.
- **Place:** An existing specification or HUD file indicated in the task.
- **Context:** The result must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Assess
- **Scope:** Only the indicated document: completeness, accessibility described in the document, agreement with the GDD if the GDD is in the input, readiness. Out of scope: implementation, the whole product, a new look.
- **Criterion:** The verdict is exactly one of: APPROVED / NOT ASSESSED / NEEDS REVISION / MAJOR REVISION NEEDED, with a list of gaps in this file.
- **Large task:**
  1. Read the document and list the flow and accessibility requirements already recorded. **Point criterion:** The list quotes existing places.
     A failed point starts over. The next point waits.
  2. Assess completeness and agreement with the GDD, if a GDD is indicated. **Point criterion:** A missing GDD gives the state "agreement not assessed", not a guess.
     A failed point starts over. The next point waits.
  3. Issue one of the four verdicts and hand it over for confirmation. **Point criterion:** The file is not edited in this run.
     A failed point starts over. The next point waits.

## P-ux-designer-03 — Review of the action map and rebinding of one scheme

- **Agent:** `ux-designer`
- **Skill:** `disc-input-systems` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of input actions, an existing map, or an existing rebinding screen, indicated in the task.
- **Place:** An existing input description indicated in the task, or an existing bindings screen.
- **Context:** One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Review
- **Scope:** Only the indicated scheme: named actions, stick dead zone if it is described, buffered presses, rebinding, and conflicts. Out of scope: a new scheme, Enhanced Input implementation (another skill beyond this review), the whole combat system. The skill is engine-independent; the pins remain 5.7.4 and 5.8.4.
- **Criterion:** The report marks conflicts and gaps in the existing scheme. No new action is added.
- **Large task:**
  1. Record the named actions and binding rules from the input. **Point criterion:** The list comes from the file or from the screen.
     A failed point starts over. The next point waits.
  2. Review conflicts, the dead zone, and the buffer, if they are in the skill scope and in the input. **Point criterion:** Every charge has a source. A missing dead-zone record is a gap, not a new value.
     A failed point starts over. The next point waits.
  3. Record the report, without changing the scheme. **Point criterion:** The input description stays untouched.
     A failed point starts over. The next point waits.

## P-ux-designer-04 — Extraction of UX findings from one playtest

- **Agent:** `ux-designer`
- **Skill:** `playtest-report` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** Existing notes from one playtest, indicated in the task.
- **Place:** An existing playtest-notes file indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Extract
- **Scope:** Only the indicated playtest and observations about flow, onboarding, or interface clarity. Out of scope: changing the GDD, public communication, the whole backlog.
- **Criterion:** The list of UX findings has quotes from the notes and does not change design documents. Opinion is separated from fact.
- **Large task:**
  1. Extract from the notes the observations about flow, onboarding, and the interface. **Point criterion:** Every observation has a place in the notes.
     A failed point starts over. The next point waits.
  2. Separate fact from opinion and record questions for the UX specification. **Point criterion:** A question is not a new screen or a new mechanic.
     A failed point starts over. The next point waits.
  3. Hand the list to review, without editing the specification. **Point criterion:** The UX specification stays untouched.
     A failed point starts over. The next point waits.

## P-ux-designer-05 — Check of the readability of one HUD for color vision and subtitles

- **Agent:** `ux-designer`
- **Skill:** `ue-ui-accessibility-hud` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing HUD or an existing HUD specification, indicated in the task, plus an existing subtitle-size record if one exists.
- **Place:** An existing HUD indicated in the task, or its specification.
- **Context:** CVars outside the skill are not invented. Enhanced Input is not the subject of this prompt.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated HUD: a color-vision deficiency preview, subtitle font size, readability of the information the skill covers. Out of scope: the rebinding screen as a separate audit, a screen reader, a new HUD.
- **Criterion:** The note ends with the line `CCGS_UI A11Y_HUD` or a list of documentation gaps, without invented CVars and without changing the HUD.
- **Large task:**
  1. Record from the HUD or from the specification the decisions about color, subtitles, and contrasting markers. **Point criterion:** The list comes from the input. A missing decision is explicit.
     A failed point starts over. The next point waits.
  2. Check them against the skill proofs, without inventing CVars. **Point criterion:** Every gap points to a place in the HUD or in the specification.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI A11Y_HUD` or the lack of data, without editing. **Point criterion:** The HUD stays untouched.
     A failed point starts over. The next point waits.
