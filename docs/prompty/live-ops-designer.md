---
licence: wlasny_PP
agent: live-ops-designer
zrodlo: wlasny_PP
---

# Prompts for agent `live-ops-designer`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-live-ops-designer-01 — Arrangement of team coordination for one season or event

- **Agent:** `live-ops-designer`
- **Skill:** `team-live-ops` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of one season or one live event, indicated in the task.
- **Place:** An existing season or event description indicated in the task.
- **Context:** Every task handoff is a task card. One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Arrange
- **Scope:** Only the indicated event or season: who on the live-ops team (economy designer, analyst, community, writer) is responsible for what. Out of scope: implementation, the whole calendar for a year, a new battle pass that is not in the input.
- **Criterion:** The role-split draft quotes facts from the event description and has a clear out of scope. No new season is created.
- **Large task:**
  1. List from the description the goals and content of the indicated event. **Point criterion:** The list comes from the description. Nothing is announced beyond the source.
     A failed point starts over. The next point waits.
  2. Arrange the role split and the handoff cards only for this event. **Point criterion:** Every role has one input and one readiness criterion.
     A failed point starts over. The next point waits.
  3. Hand the draft over for confirmation, without writing cards and without publication. **Point criterion:** No handoff is created without consent.
     A failed point starts over. The next point waits.

## P-live-ops-designer-02 — Drafting a patch note for the indicated live change

- **Agent:** `live-ops-designer`
- **Skill:** `patch-notes` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing changelog or change list of one event or one live fix, indicated in the task.
- **Place:** An existing changelog or change list indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated live change, in player language. Out of scope: the whole season, crisis communication, changes outside the source.
- **Criterion:** The note draft has a source for every point and waits for confirmation. Nothing is published.
- **Large task:**
  1. List the changes from the existing source for the indicated fix or event. **Point criterion:** The list is closed on the input.
     A failed point starts over. The next point waits.
  2. Record them in player language, without adding rewards or event end times that are not in the source. **Point criterion:** Every sentence traces back to a source entry.
     A failed point starts over. The next point waits.
  3. Hand the draft to review, without publication. **Point criterion:** No external channel is used.
     A failed point starts over. The next point waits.

## P-live-ops-designer-03 — Assessment of an urgent live fix against a normal sprint

- **Agent:** `live-ops-designer`
- **Skill:** `hotfix` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of one critical live defect and, if it exists, an existing record of the branch and approvals.
- **Place:** An existing defect description indicated in the task, or an existing incident card.
- **Context:** A change waits for confirmation. The review step is before the write, not after it.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Assess
- **Scope:** Only the indicated defect: whether it requires bypassing the normal sprint, which approvals already exist, what must be confirmed before the fix. Out of scope: the deployment itself, a new feature, the whole season.
- **Criterion:** The note states whether the hotfix path from the skill is justified, and lists the missing approvals. No branch is created in this run.
- **Large task:**
  1. Read the defect description and list the effect on players and the existing approvals. **Point criterion:** Facts come from the description. A missing approval is explicit.
     A failed point starts over. The next point waits.
  2. Assess whether the skill hotfix track (branch, approval trail, backport, audit) is needed. **Point criterion:** The verdict is: yes / no / data missing, with a reason from the description.
     A failed point starts over. The next point waits.
  3. Record the list of steps for confirmation, without creating a branch and without deployment. **Point criterion:** The repository and the live environment stay untouched.
     A failed point starts over. The next point waits.

## P-live-ops-designer-04 — Check of rewards in the GDD of one live event

- **Agent:** `live-ops-designer`
- **Skill:** `ue-designops-live-event-gdd` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing GDD of one live event and, if they exist, existing tables or reward rows already cited in that GDD.
- **Place:** An existing event GDD file indicated in the task.
- **Context:** An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Indicate
- **Scope:** Only the indicated event: the seven sections required by the skill (goal, name, start, end, entitlements, rewards, exit) and the source of every reward already named. Out of scope: a new event, a new loot row, the whole season, communication.
- **Criterion:** The report ends with the line `CCGS_DESIGNOPS EVENTGDD`. Every named reward has an existing source. No number and no reward is added.
- **Large task:**
  1. Record from the GDD the seven required sections and the list of rewards already named. **Point criterion:** The list comes from the file. A missing section is a gap, not new content.
     A failed point starts over. The next point waits.
  2. Indicate which rewards have an existing source (a row, a curve, or a document) and which do not. **Point criterion:** Every charge quotes a name from the GDD. No new row is added.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_DESIGNOPS EVENTGDD`, without editing the GDD and without new tables. **Point criterion:** The files stay untouched.
     A failed point starts over. The next point waits.
## P-live-ops-designer-05 — Recording the calendar and drop cadence of one season

- **Agent:** `live-ops-designer`
- **Skill:** `ue-designops-season-cadence` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing calendar or content plan of one season or window, indicated in the task.
- **Place:** An existing season calendar or drop plan indicated in the task.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated season or window: slots already named, their dates, content type, owner, and cadence (`cadence_days`). Out of scope: the whole product, a new slot, an event GDD, a community-post calendar, an assessment of art quality.
- **Criterion:** The report ends with the line `CCGS_DESIGNOPS SEASON`. Every listed slot has a date. No slot is added to the calendar.
- **Large task:**
  1. Record from the calendar the slots of the indicated window: date, type, and owner. **Point criterion:** The list has a source in an existing file. No new item.
     A failed point starts over. The next point waits.
  2. Record `cadence_days` from a written rule or from the gaps between dates, and count the slots without a date. **Point criterion:** The cadence is not guessed beyond the document and the calculation from dates already recorded.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_DESIGNOPS SEASON` for review, without changing the calendar. **Point criterion:** The content plan stays untouched.
     A failed point starts over. The next point waits.
