---
licence: wlasny_PP
agent: systems-designer
zrodlo: wlasny_PP
---

# Prompts for agent `systems-designer`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-systems-designer-01 — Specification of the formulas of one subsystem in a GDD

- **Agent:** `systems-designer`
- **Skill:** `design-system` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing section of one subsystem (for example combat, crafting, or statuses) in an existing GDD, indicated in the task.
- **Place:** An existing GDD file indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Specify
- **Scope:** Only the indicated subsystem and its formulas already present or missing in the document. Out of scope: other systems, code, a new mechanic without a source.
- **Criterion:** The section has the existing formulas listed and questions about missing fields. New numbers do not enter as a fact.
- **Large task:**
  1. List the existing formulas, variables, and dependencies of the indicated subsystem. **Point criterion:** The list comes from the GDD.
     A failed point starts over. The next point waits.
  2. Specify the missing fields as questions, following the skill layout. **Point criterion:** A question is not a new value.
     A failed point starts over. The next point waits.
  3. Hand the supplement to review before writing. **Point criterion:** The GDD stays untouched until confirmation.
     A failed point starts over. The next point waits.

## P-systems-designer-02 — Search for broken progressions in existing formulas

- **Agent:** `systems-designer`
- **Skill:** `balance-check` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** Existing formulas or tables of one system (combat, progression, or statuses), indicated in the task.
- **Place:** An existing formulas or tables file indicated in the task.
- **Context:** An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Indicate
- **Scope:** Only the indicated set of formulas: deviations, dead ends, dominated strategies. Out of scope: a new system, the economy of the whole title, implementation.
- **Criterion:** The report quotes concrete values and describes the problem. No number is changed.
- **Large task:**
  1. Record the existing formulas and values from the indicated file. **Point criterion:** Every value has a place in the file.
     A failed point starts over. The next point waits.
  2. Indicate broken progressions or dominated paths only on that basis. **Point criterion:** Every charge quotes a source value.
     A failed point starts over. The next point waits.
  3. Record the findings, without editing the tables. **Point criterion:** The data file stays untouched.
     A failed point starts over. The next point waits.

## P-systems-designer-03 — Mapping the dependencies of one systems slice

- **Agent:** `systems-designer`
- **Skill:** `map-systems` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing concept slice or an existing systems index, indicated in the task.
- **Place:** An existing concept or systems-index file indicated in the task.
- **Context:** One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Map
- **Scope:** Only the indicated systems slice and the dependencies already named in the input. Out of scope: a full product map, new systems, GDDs of every module.
- **Criterion:** The map quotes only names from the input and their dependencies. A system outside the slice is not added.
- **Large task:**
  1. List the system names from the indicated slice. **Point criterion:** The list comes from the file.
     A failed point starts over. The next point waits.
  2. Map the dependencies among those names. **Point criterion:** Every dependency joins two names from the list.
     A failed point starts over. The next point waits.
  3. Record the map for review, without creating new GDDs. **Point criterion:** No new system document is created as project truth.
     A failed point starts over. The next point waits.

## P-systems-designer-04 — Determination of what one system must save in a save game

- **Agent:** `systems-designer`
- **Skill:** `disc-save-systems` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of one system and, if it exists, an existing description of save and load.
- **Place:** An existing system description indicated in the task, or an existing save description.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Determine
- **Scope:** Only the indicated system: what is already supposed to be serialized, slots and autosave if they are in the input, versioning if it is described. Out of scope: implementation, the whole game state, inventing a format outside the skill and the document. The skill is engine-independent; the pins remain 5.7.4 and 5.8.4.
- **Criterion:** The list of fields to save comes from the system description. A field that is not in the description is not added as a fact. Gaps are questions.
- **Large task:**
  1. List from the system description the data already named as persistent state. **Point criterion:** The list comes from the document.
     A failed point starts over. The next point waits.
  2. Determine the gaps (slot, autosave, version, atomic save) as questions according to the skill. **Point criterion:** A gap is not a new save format.
     A failed point starts over. The next point waits.
  3. Hand the list to review, without writing save code. **Point criterion:** No save file is created or changed.
     A failed point starts over. The next point waits.

## P-systems-designer-05 — Check of rewards and episode completions in Learning Agents

- **Agent:** `systems-designer`
- **Skill:** `ue-learning-agents-rewards-completions` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of Learning Agents rewards or episode completions, or an existing training environment, indicated in the task.
- **Place:** An existing rewards description indicated in the task, or an existing environment class.
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Types outside the skill are not invented.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated set of rewards and completions described in the skill (`ULearningAgentsTrainingEnvironment`, `GatherAgentReward`, `GatherAgentCompletion`, `ULearningAgentsRewards`, `ELearningAgentsCompletion`). Out of scope: a new policy, live training, the whole interactor, inventing APIs.
- **Criterion:** The report collates the existing rewards and completions with the skill types and marks gaps. No new reward is added as an implementation fact.
- **Large task:**
  1. Record the existing rewards and completion conditions from the input. **Point criterion:** The list comes from the description or from the class.
     A failed point starts over. The next point waits.
  2. Check them against the types and methods of the skill, without adding new rewards. **Point criterion:** Type names come from the skill or from existing code.
     A failed point starts over. The next point waits.
  3. Record the result for review, without starting training. **Point criterion:** Training does not start. The files stay untouched until confirmation.
     A failed point starts over. The next point waits.
