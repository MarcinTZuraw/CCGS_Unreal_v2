# Prompts for agent `prototyper`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## prototyper-01

- **Skill:** `prototype`
- **Verb:** Arrange
- **Place:** `.claude/skills/prototype/SKILL.md`
- **Context:** One prompt does not cover the whole project. The record about prompts leaves a short instruction, an iteration, and a precise scope.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only a brief of one question for a throwaway prototype, with a result PROCEED, PIVOT, KILL, or NOT ASSESSED, without a GDD, without the whole project, and without P.P. game assets. Out of scope is building Content/, the pack from the notes (a character, collisions, a sky from one scene), and adding a fact to PROJECT_TRUTH.md.
- **Input:** .claude/skills/prototype/SKILL.md, docs/PROMPTY.md, and PROJECT_TRUTH.md as a filter of what must not be pretended to be approved.
- **Success criterion:** The brief has one question, one place, a verdict criterion, and a ban on expanding the scope. No GDD and no asset was created. The prototype verdict does not enter the project truth.

### Points

1. Record one question and the criterion PROCEED, PIVOT, KILL, or NOT ASSESSED. Criterion: there is only one question and a measurable output.
2. List what the brief does not do, according to docs/PROMPTY.md. Criterion: the brief contains a stop outside the scope.

## prototyper-02

- **Skill:** `wf-prototype-fast`
- **Verb:** List
- **Place:** `.claude/skills/wf-prototype-fast/SKILL.md`
- **Context:** The image stays in Blender 5.2. OpenRouter stays outside the set. Generating meshes, textures, and effects on a GPU or in the cloud does not enter from the notes about prompts.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the grey-box scope, the debug HUD, and the keep, kill, or retune criterion described in the skill wf-prototype-fast, without creating Content/ and without generating assets. Out of scope is an hour of actual building without consent, the cloud, and a store pack.
- **Input:** .claude/skills/wf-prototype-fast/SKILL.md, docs/PROMPTY.md, and PROJECT_TRUTH.md (OpenRouter outside the set).
- **Success criterion:** The step list fits in one question and a grey box. Lack of consent for a build remains no build. OpenRouter does not appear as a tool.

### Points

1. List the skill steps from the brief to the decision keep, kill, or retune. Criterion: every step has a result.
2. Mark the steps that would create an asset or call the cloud. Criterion: those steps are out of scope and unexecuted.

## prototyper-03

- **Skill:** `vertical-slice`
- **Verb:** Mark
- **Place:** `.claude/skills/vertical-slice/SKILL.md`
- **Context:** There is no approved list of eight sectors and there is no approved crafting recipe. A GDD is not commissioned at this moment.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking, in the skill vertical-slice, the inputs the project does not have yet (approved sectors, crafting, a full loop as a fact), and the conclusion NOT ASSESSED instead of a production plan. Out of scope is building the slice, writing a GDD, and adding sectors.
- **Input:** .claude/skills/vertical-slice/SKILL.md and PROJECT_TRUTH.md.
- **Success criterion:** Every required skill input has a status present in the project truth / missing / not approved. The final planning verdict is NOT ASSESSED. No production plan and no GDD was created.

### Points

1. List from the skill the entry conditions for a vertical slice. Criterion: the list comes from the skill.
2. Compare them with PROJECT_TRUTH.md. Criterion: a missing sector or crafting is not replaced by a proposal pretending to be a fact.

## prototyper-04

- **Skill:** `wf-game-jam`
- **Verb:** Compare
- **Place:** `.claude/skills/wf-game-jam/SKILL.md`
- **Context:** One prompt does not cover the whole project. An iteration changes one verb or one scope.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the difference between the jam procedure in the skill wf-game-jam and the concept prototype in the skill prototype: goal, time, artifact, verdict. Out of scope is starting a jam, publication, and building a game.
- **Input:** .claude/skills/wf-game-jam/SKILL.md and .claude/skills/prototype/SKILL.md.
- **Success criterion:** The difference table has four axes and quotes from both skills. This prompt does not start a jam and does not create a game repository.

### Points

1. List the goal, the time limit, the artifact, and the verdict from both skills. Criterion: every cell has a source.
2. Indicate which skill fits one concept question, and which fits the limited time of an event. Criterion: the conclusion does not start either mode.

## prototyper-05

- **Skill:** `prototype`
- **Verb:** Confirm
- **Place:** `PROJECT_TRUTH.md`
- **Context:** P.P. is this game. It lies only on the user's computer. This project is not in this repository. The prompt does not add sectors, text, or assets of that game.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only confirmation of the boundary: a prototype from the skill prototype does not add facts to PROJECT_TRUTH.md and does not use assets of the P.P. game that lies outside this repository. Out of scope is copying content from outside the set and a live test in this repository pretending to be the P.P. state.
- **Input:** PROJECT_TRUTH.md, docs/PROMPTY.md, and .claude/skills/prototype/SKILL.md.
- **Success criterion:** The verdict quotes the ban on adding a fact and the ban on pulling in P.P. assets. This run does not copy files from outside the set repository.

### Points

1. Collate the boundary sentences from PROJECT_TRUTH.md and from PROMPTY.md. Criterion: both bans are quoted.
2. Mark in the skill prototype the places that could record a result as a project fact. Criterion: those places have a note that a prototype result does not enter the project truth.
