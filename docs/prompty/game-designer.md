---
licence: wlasny_PP
agent: game-designer
zrodlo: wlasny_PP
---

# Prompts for agent `game-designer`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-game-designer-01 — Specification of one system in a GDD, section by section

- **Agent:** `game-designer`
- **Skill:** `design-system` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing GDD or one existing system section, indicated in the task.
- **Place:** An existing GDD file indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Specify
- **Scope:** Only one indicated system in this document. Out of scope: a map of every system, code, economy outside this system, the whole title.
- **Criterion:** The sections required by the skill are either filled with a quote from the document or marked as missing. The document is not overwritten without confirmation.
- **Large task:**
  1. List the existing sections of the indicated system. **Point criterion:** The list comes from the file.
     A failed point starts over. The next point waits.
  2. Specify the missing sections as questions and as dependencies already named in the document. **Point criterion:** No new mechanic appears without a source.
     A failed point starts over. The next point waits.
  3. Hand the supplement to review before writing. **Point criterion:** The GDD file stays untouched until confirmation.
     A failed point starts over. The next point waits.

## P-game-designer-02 — Comparison of documents with the entity registry

- **Agent:** `game-designer`
- **Skill:** `consistency-check` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One or two existing GDDs and an existing entity registry, indicated in the task. If the registry is `design/registry/entities.yaml`, use that file.
- **Place:** The indicated existing GDDs and the existing entity registry.
- **Context:** The result must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Compare
- **Scope:** Only the indicated documents against the registry: contradictory statistics, different names for the same entity, an entity missing from the registry. Out of scope: a new entity, the whole document set, story outside the data.
- **Criterion:** The report is a list of conflicts with quotes from the GDD and from the registry. A lack of conflict is a result too. The registry is not changed.
- **Large task:**
  1. List from the indicated GDDs the entity names and numbers that should be in the registry. **Point criterion:** Every item has a place in the GDD.
     A failed point starts over. The next point waits.
  2. Compare them with the entity registry. **Point criterion:** A conflict requires both sides. Absence from the registry is marked as a gap, not as a new entry.
     A failed point starts over. The next point waits.
  3. Record the report, without editing the registry and the GDD. **Point criterion:** The source files stay untouched.
     A failed point starts over. The next point waits.

## P-game-designer-03 — Drafting a report from one playtest

- **Agent:** `game-designer`
- **Skill:** `playtest-report` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** Existing notes from one playtest, indicated in the task.
- **Place:** An existing playtest-notes file indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated playtest and the `playtest-report` skill template. Out of scope: changing the GDD, a new playtest, public communication.
- **Criterion:** The report fills the template fields only with data from the notes. An empty field stays empty, not a default.
- **Large task:**
  1. Read the notes and place the facts into the report template fields. **Point criterion:** Every fact has a source in the notes.
     A failed point starts over. The next point waits.
  2. Mark observations that are opinion, separately from facts. **Point criterion:** An opinion does not become a design change.
     A failed point starts over. The next point waits.
  3. Hand the report to review, without editing the GDD. **Point criterion:** No design document is changed.
     A failed point starts over. The next point waits.

## P-game-designer-04 — Breakdown of one concept into systems and dependencies

- **Agent:** `game-designer`
- **Skill:** `map-systems` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** One existing concept, brief, or pillar record, indicated in the task. Not the whole project, if the input does not limit it — then only the indicated slice.
- **Place:** An existing concept or brief file indicated in the task.
- **Context:** One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Map
- **Scope:** Only the systems and dependencies that already follow from the indicated concept. Out of scope: writing full GDDs, code architecture, adding systems that the concept does not name.
- **Criterion:** The system map quotes sources in the concept. A system that is not in the concept is not added.
- **Large task:**
  1. List the system names and concepts present in the concept. **Point criterion:** The list comes from the concept file.
     A failed point starts over. The next point waits.
  2. Map dependencies only among those names and propose a design order. **Point criterion:** Every dependency joins two names from the list.
     A failed point starts over. The next point waits.
  3. Record the map for review, without creating new GDDs. **Point criterion:** No new system document is created as project truth.
     A failed point starts over. The next point waits.

## P-game-designer-05 — Light specification of one small mechanic change

- **Agent:** `game-designer`
- **Skill:** `quick-design` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of one small change, or of one existing mechanic to tune, indicated in the task.
- **Place:** An existing mechanic record indicated in the task, or an existing story / card.
- **Context:** The result must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Describe
- **Scope:** Only the indicated small change. The skill skips a full GDD. Out of scope: a new system, changing many mechanics, implementation.
- **Criterion:** The light specification stays inside the scope of one change, has an input, an expected effect, and a criterion, and can be inserted into an existing story. It does not replace the GDD of the whole system.
- **Large task:**
  1. Read the existing change description and limit it to one verb and one scope. **Point criterion:** The scope does not expand beyond the indicated change.
     A failed point starts over. The next point waits.
  2. Describe a checkable effect and criterion, without new mechanics. **Point criterion:** The criterion can be confirmed or refuted.
     A failed point starts over. The next point waits.
  3. Hand the specification to review, without editing the system GDD. **Point criterion:** The full GDD stays untouched.
     A failed point starts over. The next point waits.
