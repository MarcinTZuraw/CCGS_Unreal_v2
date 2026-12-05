---
licence: wlasny_PP
agent: community-manager
zrodlo: wlasny_PP
---

# Prompts for agent `community-manager`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-community-manager-01 — Writing a patch note for the indicated release

- **Agent:** `community-manager`
- **Skill:** `patch-notes` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing internal changelog or a git history indicated in the task, and the name of an existing release or milestone.
- **Place:** An existing changelog indicated in the task, or `production/team/community-manager/notes.md`.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated release. The text is aimed at the player and translates developer language. Out of scope: new features outside the changelog, a crisis, the whole communication plan, inventing changes that are not in the input.
- **Criterion:** The note draft contains only changes present in the input, in player language. Every point has a source in the changelog or in the history. The draft waits for confirmation before publication.
- **Large task:**
  1. List the changes of the indicated release from the existing changelog or history. **Point criterion:** The list contains no items outside the input.
     A failed point starts over. The next point waits.
  2. Restate those changes in player language, without adding benefits that are not in the source. **Point criterion:** Every sentence can be traced back to a concrete source entry.
     A failed point starts over. The next point waits.
  3. Hand the draft to review. Do not publish and do not send a message. **Point criterion:** No external channel is used.
     A failed point starts over. The next point waits.

## P-community-manager-02 — Arrangement of the live-ops team handoff for one event

- **Agent:** `community-manager`
- **Skill:** `team-live-ops` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of one season or one live event, indicated in the task.
- **Place:** An existing event description indicated in the task, or `docs/TASK-CARD.md` as the card pattern; the result in `production/team/community-manager/notes.md`.
- **Context:** Every task handoff is a task card. A missing field or a broken rule rejects the card.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Arrange
- **Scope:** Only community communication for the indicated event: who writes the note, who collects player feedback, what is out of scope. Out of scope: economy balance, event implementation, the whole season calendar.
- **Criterion:** The card draft has one input, one output, one readiness criterion, and an explicit communication scope. The card is not written without confirmation and without consent for a script.
- **Large task:**
  1. Read the existing event description and list the facts that may be communicated. **Point criterion:** The list comes from the description. Nothing is announced beyond the source.
     A failed point starts over. The next point waits.
  2. Arrange a handoff-card draft: who, goal, input, output, done when, out of scope. **Point criterion:** The fields match the task-card pattern. No folders and no masks in paths.
     A failed point starts over. The next point waits.
  3. Stop before writing the card. The draft waits for confirmation. **Point criterion:** No card in `production/handoffs/` is created in this run without consent.
     A failed point starts over. The next point waits.

## P-community-manager-03 — Preparation of a player-facing changelog version

- **Agent:** `community-manager`
- **Skill:** `changelog` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** Existing commits, sprint histories, or an internal changelog indicated in the task, limited to one release.
- **Place:** An existing change record indicated in the task.
- **Context:** The result must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Separate
- **Scope:** Only the indicated release. The goal is to separate the internal version from the player version from the same source. Out of scope: publication, store notes, changes outside the source.
- **Criterion:** Two drafts come from the same source: internal and player-facing. Every item in the player version has a counterpart in the internal version. Nothing is added.
- **Large task:**
  1. Collect the items of the indicated release from the existing source. **Point criterion:** The set is closed on the input.
     A failed point starts over. The next point waits.
  2. Separate internal wording from player wording, without changing the facts. **Point criterion:** Both lists have the same number of facts, or an explicit decision that an item stays internal only, with a reason.
     A failed point starts over. The next point waits.
  3. Hand both drafts to review. Do not overwrite the existing changelog without confirmation. **Point criterion:** The source file stays untouched.
     A failed point starts over. The next point waits.

## P-community-manager-04 — Routing of feedback from existing notes to community, bug, or design

- **Agent:** `community-manager`
- **Skill:** `ue-designops-feedback-triage` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** Existing notes from player feedback, a mailbox, or one playtest, indicated in the task.
- **Place:** An existing feedback-notes file indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Extract
- **Scope:** Only the indicated notes. Every item gets exactly one route: `community`, `bug`, or `design`, with a quote. Out of scope: a new playtest, opening reports, a reply to the player, the `playtest-report` template, the `bug-triage` board, moderation of rule violations.
- **Criterion:** The report ends with the line `CCGS_DESIGNOPS FEEDBACK` or an explicit lack of data. Every item has a quote and one route. No topic is created without a quote. No ticket is opened.
- **Large task:**
  1. Extract from the notes the statements or observations already recorded, with their place in the file. **Point criterion:** Every item has a quote and a place in the source. Nothing is added.
     A failed point starts over. The next point waits.
  2. Assign each item exactly one route (`community`, `bug`, or `design`) and a short reason from the quote. **Point criterion:** The route is one of the three. Rule violations are only marked for moderation, not decided here.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_DESIGNOPS FEEDBACK` for review. Do not open reports and do not reply to players. **Point criterion:** No outgoing messages and no new tickets.
     A failed point starts over. The next point waits.
## P-community-manager-05 — Check of community and marketing items on the launch list

- **Agent:** `community-manager`
- **Skill:** `launch-checklist` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing launch list or an existing release-readiness document, indicated in the task.
- **Place:** An existing launch-list file indicated in the task, for example `docs/RELEASE-READINESS.md`, if that is the one indicated.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Mark
- **Scope:** Only the list items that concern community, marketing, and communication. Out of scope: certification, the build, the store beyond those items, the whole launch.
- **Criterion:** Every item in this slice has a state: met / undocumented / does not apply, with a source in an existing file. No item outside the slice is assessed.
- **Large task:**
  1. Cut from the list only the community, marketing, and communication items. **Point criterion:** The slice is explicit. The remaining items are out of scope.
     A failed point starts over. The next point waits.
  2. Mark the state of each slice item from existing evidence. **Point criterion:** A lack of evidence gives "undocumented", not "met".
     A failed point starts over. The next point waits.
  3. Record the slice with the marks for review, without changing the launch list. **Point criterion:** The list file stays untouched until confirmation.
     A failed point starts over. The next point waits.
