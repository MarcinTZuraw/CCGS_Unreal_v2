# Prompts for agent `analytics-engineer`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## analytics-engineer-01

- **Skill:** `playtest-report`
- **Verb:** Arrange
- **Place:** `.claude/skills/playtest-report/SKILL.md`
- **Context:** Notes about prompts leave a short instruction with a place, a context, a rule, a verb, a scope, and a split of the large task.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the playtest report template: measurable fields, the engine pin, the input, and the criterion, without entering session results as project facts. Out of scope is adding KPIs to PROJECT_TRUTH.md and inventing metrics that are not in the skill or in an existing file.
- **Input:** The playtest-report skill, and PROJECT_TRUTH is not a source of numbers. The input is not P.P. game data, because that game is not in this repository.
- **Success criterion:** The template has named fields (date, pin 5.7.4 or 5.8.4, participant count, observation, measurement, or a mark that there is no measurement). No field is filled with a fictional result. The template does not change PROJECT_TRUTH.md.

### Points

1. Read the required sections of the playtest-report skill. Criterion: every template section has a counterpart in the skill or is marked as a proposal, not as a fact.
2. Add an engine-pin field and a "no measurement / NOT ASSESSED" field. Criterion: the template does not allow an empty measurement to count as success.

## analytics-engineer-02

- **Skill:** `playtest-report`
- **Verb:** Mark
- **Place:** `PROJECT_TRUTH.md`
- **Context:** The only approved version of the project state is in PROJECT_TRUTH.md, until the directorate writes a change here and approves the summary.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking sentences that, in the notes or in the playtest template, sound like project state and do not stand in PROJECT_TRUTH.md. Out of scope is correcting the project truth and adding test results.
- **Input:** PROJECT_TRUTH.md, .claude/skills/playtest-report/SKILL.md, and production/team/analytics-engineer/notes.md, if anything is in it. Empty notes stay empty notes.
- **Success criterion:** The list of sentences has a verdict on each: it is in PROJECT_TRUTH.md, it is not, or NOT ASSESSED because there is no source. No sentence was written into the project truth.

### Points

1. List sentences from the notes and from the examples in the skill that look like a fact about the game or about a number. Criterion: the list is finite and quoted.
2. Compare them with PROJECT_TRUTH.md. Criterion: every sentence has a verdict and none becomes "approved" by this prompt.

## analytics-engineer-03

- **Skill:** `team-live-ops`
- **Verb:** List
- **Place:** `.claude/skills/team-live-ops/SKILL.md`
- **Context:** There is no approved list of eight sectors and there is no approved crafting recipe.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the data that analytics-engineer must supply during coordination of a season or event described in the team-live-ops skill. Out of scope is inventing a season, an economy, KPIs, and live content, and changing the design.
- **Input:** The team-live-ops skill, the department map in production/team/departments.json, and PROJECT_TRUTH.md as a fact filter.
- **Success criterion:** The list of questions and data types is assigned to the analytics-engineer role. Every item that cannot rest on an approved fact is marked as a gap. No season plan was created.

### Points

1. List from the skill the analytics-engineer duties in the live-ops team. Criterion: every item comes from the skill or from departments.json.
2. For each item, record whether PROJECT_TRUTH.md gives a basis or whether a gap remains. Criterion: the lack of an approved economy or season is not replaced by a guess.

## analytics-engineer-04

- **Skill:** `team-live-ops`
- **Verb:** Split
- **Place:** `production/team/departments.json`
- **Context:** A department says who is responsible for what. Not every department is someone's new boss.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the split of analytics-engineer telemetry questions from the tasks of live-ops-designer, economy-designer, community-manager, and writer for one live event described in the skill. Out of scope is commissioning content, changing the economy, and writing announcements.
- **Input:** production/team/departments.json, .claude/skills/team-live-ops/SKILL.md, and the hierarchy in production/team/hierarchy.json, if the file exists.
- **Success criterion:** The role table does not duplicate duties. Analytics-engineer stays with data and measurement, not with content or with price. A missing hierarchy file gives NOT ASSESSED on that row, not a guess.

### Points

1. Collate the five roles from the team-live-ops skill. Criterion: every role has one scope in the table.
2. Assign measurement questions only to analytics-engineer. Criterion: no question about text, price, or an announcement stays with this role.

## analytics-engineer-05

- **Skill:** `playtest-report`
- **Verb:** Collate
- **Place:** `.claude/skills/playtest-report/SKILL.md`
- **Context:** The result must agree with PROJECT_TRUTH.md. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a comparison of the fields of the existing template in the playtest-report skill with the measurability requirement: input, a number or a condition, a success criterion. Out of scope is rewriting the skill in the Desktop repository and filling the template with fictional numbers.
- **Input:** The playtest-report skill text and docs/PROMPTY.md as the pattern of a measurable criterion.
- **Success criterion:** The report names the skill fields that have a criterion and the fields that lack one. A proposal to fill a gap stays in the report, not in the skill of this repository.

### Points

1. List the fields and sections of the skill. Criterion: the list is complete relative to the skill file.
2. For each field, record whether it can be measured or whether it ends as NOT ASSESSED. Criterion: a field without a unit, a source, or a condition is not treated as measurable.
