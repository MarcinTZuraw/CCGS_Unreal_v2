---
licence: wlasny_PP
agent: ue-umg-specialist
zrodlo: wlasny_PP
---

# Prompts for agent `ue-umg-specialist`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-ue-umg-specialist-01 — Review of the stack of CommonUI activatable widgets

- **Agent:** `ue-umg-specialist`
- **Skill:** `ue-umg-commonui` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing CommonUI widget stack, or one existing activatable widget, indicated in the task.
- **Place:** An existing widget indicated in the task, or an existing UI-stack description.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Review
- **Scope:** Only the indicated stack or widget: activation, input routing and focus, style, event-driven binding (MVVM) if it already exists. Out of scope: a new screen, the whole HUD, Enhanced Input beyond the interaction already described, a millisecond budget (that is another skill).
- **Criterion:** The report describes the existing hierarchy and the marked gaps. The widget is not rewritten.
- **Large task:**
  1. Record the hierarchy of the indicated stack or widget and the activation method. **Point criterion:** The list comes from the asset or the description.
     A failed point starts over. The next point waits.
  2. Review input routing, focus, and the existing binding, without adding widgets. **Point criterion:** Gaps point to existing places. No invented types.
     A failed point starts over. The next point waits.
  3. Record the findings for review, without editing the widget. **Point criterion:** The UI asset stays untouched.
     A failed point starts over. The next point waits.

## P-ue-umg-specialist-02 — Evidence of CommonUI action binding in one widget

- **Agent:** `ue-umg-specialist`
- **Skill:** `ue-ui-commonui-actions` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing CommonUI activatable widget, a stack, or an existing platform-aware action binding, indicated in the task.
- **Place:** An existing CommonUI widget indicated in the task.
- **Context:** The skill supplements `ue-umg-commonui`. It is not for Enhanced Input mappings, GAS input, or ECN notifications.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Verify
- **Scope:** Only the indicated widget, stack, or CommonUI action binding. Out of scope: an Enhanced Input Mapping Context, GAS, ECN, a new widget.
- **Criterion:** The note ends with the line `CCGS_UI COMMONUI` or an explicit lack of data or of consent. No new binding is created without confirmation.
- **Large task:**
  1. Record the existing action bindings and the activation method of the indicated widget. **Point criterion:** The list comes from the widget.
     A failed point starts over. The next point waits.
  2. Verify them against the skill, without entering Enhanced Input or GAS. **Point criterion:** Every departure concerns CommonUI in this widget.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI COMMONUI` or the gap, without editing. **Point criterion:** The widget stays untouched.
     A failed point starts over. The next point waits.

## P-ue-umg-specialist-03 — Check of the MVVM binding of one UMG widget

- **Agent:** `ue-umg-specialist`
- **Skill:** `ue-ui-mvvm` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing UMG widget bound through the ModelViewViewModel plugin, indicated in the task, and an existing view-model if one exists.
- **Place:** An existing UMG widget indicated in the task, or an existing view-model class.
- **Context:** Do not use this for a Slate-only interface or for MVVMTools, which the skill marks as 5.8 only.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated widget and the official ModelViewViewModel plugin. If the task requires MVVMTools, mark that ONLY 5.8.4 and stop on pin 5.7.4. Out of scope: a new view-model, the whole HUD, a Slate-only interface.
- **Criterion:** The report ends with the line `CCGS_UI MVVM` or a list of missing bindings. MVVMTools are not used on 5.7.4.
- **Large task:**
  1. Record the existing bindings of the widget to the view-model. **Point criterion:** The list comes from the asset or the class.
     A failed point starts over. The next point waits.
  2. Check them against the skill. Mark MVVMTools as ONLY 5.8.4, if they appear at all. **Point criterion:** No types outside the official plugin and the skill.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI MVVM` or the gaps, without editing the widget. **Point criterion:** The widget and the view-model stay untouched.
     A failed point starts over. The next point waits.

## P-ue-umg-specialist-04 — Check of the invalidation of one widget

- **Agent:** `ue-umg-specialist`
- **Skill:** `ue-ui-widget-invalidation` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing widget with an `InvalidationBox`, a `RetainerBox`, or a changed tick frequency, indicated in the task.
- **Place:** An existing UMG widget indicated in the task.
- **Context:** Millisecond budgets belong to the performance skill, not to this prompt.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Assess
- **Scope:** Only the indicated widget: `InvalidationBox`, `RetainerBox`, or tick frequency. Out of scope: a new ms budget, the whole HUD, new invalidation boxes without confirmation.
- **Criterion:** The note ends with the line `CCGS_UI INVALIDATION` or a statement that the indicated mechanism is not used. The widget is not rebuilt.
- **Large task:**
  1. Determine whether the indicated widget has an `InvalidationBox`, a `RetainerBox`, or a changed tick. **Point criterion:** The state comes from the widget. A missing mechanism is explicit.
     A failed point starts over. The next point waits.
  2. Assess the completeness of that setting against the skill, without entering an ms budget. **Point criterion:** No invented `stat UMG` and no new budget appear.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI INVALIDATION` or the gap, without editing. **Point criterion:** The widget stays untouched.
     A failed point starts over. The next point waits.

## P-ue-umg-specialist-05 — Check of the anchors and safe zone of one HUD

- **Agent:** `ue-umg-specialist`
- **Skill:** `disc-game-ui-ux` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing HUD or one existing menu screen, indicated in the task.
- **Place:** An existing HUD or screen indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated screen: anchors, containers, scaling, the safe zone, gamepad focus. Out of scope: a new style, accessibility of the whole product, C++ implementation. The skill is engine-independent; the pins remain 5.7.4 and 5.8.4.
- **Criterion:** The report marks each of these minima as met, undocumented, or contradictory, with a place on the screen. The screen is not edited.
- **Large task:**
  1. Record the anchors, scale, safe zone, and focus from the indicated screen. **Point criterion:** The list comes from the screen or from the specification.
     A failed point starts over. The next point waits.
  2. Check them against the skill minima. **Point criterion:** Every minimum has a state and a source, or a missing source.
     A failed point starts over. The next point waits.
  3. Record the state table, without changing the widget. **Point criterion:** The asset stays untouched.
     A failed point starts over. The next point waits.
