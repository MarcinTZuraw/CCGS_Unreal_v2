---
licence: wlasny_PP
agent: accessibility-specialist
zrodlo: wlasny_PP
---

# Prompts for agent `accessibility-specialist`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-accessibility-specialist-01 — Check of rebinding one Enhanced Input action

- **Agent:** `accessibility-specialist`
- **Skill:** `ue-enhanced-input` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing Input Action and an existing Mapping Context indicated in the task, plus an existing description of the binding-change screen (a specification or a widget).
- **Place:** An existing Mapping Context indicated in the task, or an existing record in `production/team/accessibility-specialist/notes.md`.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only one indicated Enhanced Input action and its rebinding in one Mapping Context. Out of scope: new actions, CommonUI, GAS, new CVars.
- **Criterion:** The note names the existing action and the existing mapping context, and states whether rebinding can be confirmed without inventing new input types. Lack of consent for a script remains no script run.
- **Large task:**
  1. Read the indicated Input Action and Mapping Context. Record the action name, the existing triggers, and the modifiers. **Point criterion:** The list comes only from the existing asset or from the existing description. Nothing is added.
     A failed point starts over. The next point waits.
  2. Compare that record with the existing description of the binding-change screen. **Point criterion:** Every difference has an indicated place in the file or in the asset. A lack of difference is recorded too.
     A failed point starts over. The next point waits.
  3. Write the verdict in the team note: can be confirmed / data is missing / needs a fix in the indicated file. **Point criterion:** The verdict fits one of the three states and does not introduce a new input action.
     A failed point starts over. The next point waits.

## P-accessibility-specialist-02 — Accessibility review of one UX specification or one HUD

- **Agent:** `accessibility-specialist`
- **Skill:** `ux-review` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing UX specification, HUD design, or pattern library, indicated in the task.
- **Place:** An existing UX or HUD specification file indicated in the task.
- **Context:** The result must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Assess
- **Scope:** Only the indicated document or the indicated HUD, and only for accessibility (contrast, text scale, labels, control). Out of scope: a new look, a new mechanic, the whole project.
- **Criterion:** The verdict is exactly one of: APPROVED / NOT ASSESSED / NEEDS REVISION / MAJOR REVISION NEEDED, with a list of gaps tied to existing places in the file.
- **Large task:**
  1. Read the indicated file and list the accessibility requirements that are already in it. **Point criterion:** The list quotes existing sentences or headings. Nothing is added as a new design requirement.
     A failed point starts over. The next point waits.
  2. Assess the completeness of those requirements against the `ux-review` skill checklist (accessibility, agreement with the GDD, readiness). **Point criterion:** Every gap points to a missing place in the same file, without creating a new document.
     A failed point starts over. The next point waits.
  3. Issue one verdict from the four allowed states and record it for review before writing changes. **Point criterion:** The verdict is one of the four skill states. A file change waits for confirmation.
     A failed point starts over. The next point waits.

## P-accessibility-specialist-03 — HUD accessibility evidence: color-vision preview, subtitles, bindings screen

- **Agent:** `accessibility-specialist`
- **Skill:** `ue-ui-accessibility-hud` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An indicated existing HUD or an indicated existing bindings screen and, if it exists, an existing record of subtitle font size.
- **Place:** An existing HUD widget or bindings screen indicated in the task; the result in `production/team/accessibility-specialist/notes.md`.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Verify
- **Scope:** Only one indicated HUD or one bindings screen. Evidence allowed by the skill: a color-vision deficiency preview, subtitle font size, availability of the binding-change screen. Out of scope: inventing CVars outside the skill, authoring new Enhanced Input mappings, the whole UI system.
- **Criterion:** The note contains the evidence line `CCGS_UI A11Y_HUD` or a clear reason why the line cannot be issued without consent for a script or without the missing input. No invented CVars appear.
- **Large task:**
  1. Determine which of the three skill proofs applies to the indicated place: color-vision preview, subtitle font size, bindings screen. **Point criterion:** Exactly one primary proof is chosen. The others are marked as outside this run.
     A failed point starts over. The next point waits.
  2. Gather the existing settings and assets needed for that proof. Do not add CVars that the skill forbids inventing. **Point criterion:** Every name comes from the skill or from an existing file. A missing name is recorded as missing data.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI A11Y_HUD` or the verdict "input is missing / no consent for a script". **Point criterion:** The result is one evidence line or an explicit gap, with no new engine settings.
     A failed point starts over. The next point waits.

## P-accessibility-specialist-04 — Check of screen-reader support in one Slate or UMG widget

- **Agent:** `accessibility-specialist`
- **Skill:** `ue-ui-accessibility-screen-reader` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing Slate or UMG widget indicated in the task and, if it exists, an existing description of accessibility labels.
- **Place:** An existing widget indicated in the task; the result in `production/team/accessibility-specialist/notes.md`.
- **Context:** The result must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Indicate
- **Scope:** Only one indicated widget and its labels, or the text-to-speech path described in the skill. Out of scope: Enhanced Input, ECN notifications, a new TTS system, the whole HUD.
- **Criterion:** The note lists the existing labels or their absence on the widget and ends with the line `CCGS_UI A11Y_SR` or an explicit lack of data. No new widget is created.
- **Large task:**
  1. Read the indicated widget and record the existing labels, accessibility texts, or their absence. **Point criterion:** The list concerns only that widget and comes from the existing asset or description.
     A failed point starts over. The next point waits.
  2. Compare that record with the skill requirements for a screen reader or text-to-speech in Slate/UMG. **Point criterion:** Every gap points to a concrete place in the widget. No invented APIs.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI A11Y_SR` or the verdict "input is missing". **Point criterion:** The result stays inside the indicated widget and does not run a script without consent.
     A failed point starts over. The next point waits.

## P-accessibility-specialist-05 — Check of labels, focus, and confirmations on one menu screen

- **Agent:** `accessibility-specialist`
- **Skill:** `ue-designops-motor-cognitive` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing menu screen or one existing HUD indicated in the task, plus whether gamepad focus is required.
- **Place:** An existing menu-screen or HUD file indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only one indicated screen: accessibility labels or tooltips, focus, navigation, and confirmation of destructive actions, according to the skill `ue-designops-motor-cognitive`. Out of scope: anchors and the safe zone as a separate audit, typography scale (`ue-designops-text-scaling`), Enhanced Input, a screen reader, a new style, the whole product.
- **Criterion:** The report ends with the line `CCGS_DESIGNOPS MOTORCOG` or an explicit lack of data. Every controllable control has an existing label or tooltip. `SetAccessibleText` and `SetMinimumDesiredSize` are not invented. The screen is not edited.
- **Large task:**
  1. Record the controllable controls of the indicated screen and their existing labels, tooltips, and focus state. **Point criterion:** The list comes from the screen or from the specification. A missing label is explicit.
     A failed point starts over. The next point waits.
  2. Check them against the skill: `GetAccessibleText` / `ToolTipText`, focus (`SetUserFocus` / `SetAllUserFocus`), and written confirmation of destructive actions, if any exist. **Point criterion:** `SetAccessibleText` and `SetMinimumDesiredSize` do not appear. No types outside the skill.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_DESIGNOPS MOTORCOG` or the lack of data, without changing the widget and without authoring Enhanced Input. **Point criterion:** The asset stays untouched. No Mapping Context is created.
     A failed point starts over. The next point waits.
