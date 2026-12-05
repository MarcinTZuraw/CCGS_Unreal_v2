---
licence: wlasny_PP
agent: ui-programmer
zrodlo: wlasny_PP
---

# Prompts for agent `ui-programmer`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-ui-programmer-01 — Check of Enhanced Input interaction with one UI screen

- **Agent:** `ui-programmer`
- **Skill:** `ue-enhanced-input` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing Mapping Context and an existing UI screen or CommonUI widget, indicated in the task.
- **Place:** An existing Mapping Context indicated in the task, and an existing widget.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated pair: Enhanced Input actions and their interaction with this screen (focus, routing). Out of scope: new actions, the whole input system, GAS, a new screen.
- **Criterion:** The report describes the existing actions and how the indicated screen receives them. Conflicts have a source in the context or in the widget. Nothing is added to the mapping.
- **Large task:**
  1. Record the actions and triggers from the indicated Mapping Context that concern this screen. **Point criterion:** The list comes from the context. A lack of UI actions is explicit.
     A failed point starts over. The next point waits.
  2. Check the interaction with the indicated widget (focus, taking input). **Point criterion:** Every conflict points to an existing place.
     A failed point starts over. The next point waits.
  3. Record the result, without editing the context and the widget. **Point criterion:** Both assets stay untouched.
     A failed point starts over. The next point waits.

## P-ui-programmer-02 — Check of the view-model in C++ or Blueprint of one screen

- **Agent:** `ui-programmer`
- **Skill:** `ue-ui-mvvm` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing view-model class and the existing UMG widget of the indicated screen.
- **Place:** An existing view-model class indicated in the task, or an existing widget.
- **Context:** The official ModelViewViewModel plugin. MVVMTools stay marked ONLY 5.8.4 and do not enter on pin 5.7.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Verify
- **Scope:** Only the indicated screen: view-model fields and command fields, and their bindings. Out of scope: visual style, the whole UI framework, a Slate-only interface.
- **Criterion:** The report ends with the line `CCGS_UI MVVM` or a list of fields without a binding. The class is not rewritten in this run.
- **Large task:**
  1. Record the fields and commands of the existing view-model. **Point criterion:** The list comes from the class.
     A failed point starts over. The next point waits.
  2. Verify the bindings with the indicated widget. Mark MVVMTools as ONLY 5.8.4 if they appear. **Point criterion:** No types outside the official plugin and the skill.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI MVVM` or the gaps, without editing code. **Point criterion:** The code and the widget stay untouched until confirmation.
     A failed point starts over. The next point waits.

## P-ui-programmer-03 — Extraction of hardcoded strings from one screen into FText

- **Agent:** `ui-programmer`
- **Skill:** `ue-ui-string-tables` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing widget or screen source file with player-facing text.
- **Place:** An existing widget or source file indicated in the task.
- **Context:** An iteration does not add a fact. The skill is not for running GatherText.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Extract
- **Scope:** Only the indicated screen: hardcoded strings versus `FText` and `UStringTable`. Out of scope: translations, a gather commandlet, the whole UI.
- **Criterion:** The list of hardcoded strings has places in the file and is suitable for a later move into a table after confirmation. No text is translated or moved in this run.
- **Large task:**
  1. Extract the player-facing texts from the indicated screen and mark the type. **Point criterion:** Every text has a place in the file or in the widget.
     A failed point starts over. The next point waits.
  2. Indicate which should be in `FText` or in `UStringTable`, without creating new keys beyond the list. **Point criterion:** The proposal waits for confirmation. No translations.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI STRINGS` or the list of hardcoded strings, without editing. **Point criterion:** The files stay untouched.
     A failed point starts over. The next point waits.

## P-ui-programmer-04 — Comparison of one screen with the recorded UI budget

- **Agent:** `ui-programmer`
- **Skill:** `ue-ui-perf-budgets` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing recorded frame budget or UMG/Slate widget counts, and an indicated existing screen or an existing measurement, if one exists.
- **Place:** An existing budget record indicated in the task, or an existing measurement; the result in `production/team/ui-programmer/notes.md`.
- **Context:** A budget is not set by the phrase "make a profile". The default 60 frames is not the project budget.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Compare
- **Scope:** Only the indicated screen against the budget already recorded. The line `CCGS_UI PERF`. Out of scope: inventing `stat UMG`, a new budget, invalidation (another skill), the whole project.
- **Criterion:** The comparison uses only the recorded budget and an existing measurement, or states a lack of a measurement or of consent. No new budget is invented.
- **Large task:**
  1. Read the recorded budget. If there is none, stop with the verdict "budget missing". **Point criterion:** The budget has a source in a file or it does not exist. 60 frames is not adopted as the budget.
     A failed point starts over. The next point waits.
  2. Compare the existing measurement of the indicated screen with that budget, or mark the lack of a measurement. **Point criterion:** Lack of consent for a script stops a new measurement.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_UI PERF` or an explicit gap, without changing widgets. **Point criterion:** The UI stays untouched.
     A failed point starts over. The next point waits.

## P-ui-programmer-05 — Check of the choice of FText, FString, and FName in one UI file

- **Agent:** `ui-programmer`
- **Skill:** `ue-core-types-and-containers` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing C++ file or header related to UI, indicated in the task.
- **Place:** An existing source file indicated in the task.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Mark
- **Scope:** Only the indicated file: use of `FText`, `FString`, `FName`, and, if they occur, containers from the skill. Out of scope: a refactor of the whole UI, new types, changing screen logic.
- **Criterion:** The report marks every place where the string type disagrees with the skill rules (for example a hardcoded `FString` for player text). The file is not edited in this run.
- **Large task:**
  1. Record the uses of `FText`, `FString`, and `FName` in the file. **Point criterion:** The list has place numbers in the file. The path is relative.
     A failed point starts over. The next point waits.
  2. Mark departures from the skill rules, especially player text outside `FText`. **Point criterion:** Every departure quotes an existing use. No invented types.
     A failed point starts over. The next point waits.
  3. Hand the list to review, without editing the file. **Point criterion:** The source file stays untouched until confirmation.
     A failed point starts over. The next point waits.
