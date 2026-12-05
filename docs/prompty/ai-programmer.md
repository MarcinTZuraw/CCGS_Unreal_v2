# Prompts for agent `ai-programmer`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## ai-programmer-01

- **Skill:** `ue-behavior-trees`
- **Verb:** Verify
- **Place:** `.claude/skills/ue-behavior-trees/SKILL.md`
- **Context:** The gameplay department recorded that crafting, NPCs, AI, and the economy are not described as built mechanics.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the Behavior Tree, Blackboard, and EQS type and node names, and starting a tree from AIController, as recorded in this skill, compared with the documentation of pins 5.7.4 and 5.8.4. Out of scope is building a BT_ or BB_ asset in Content/, enabling plugins, and changing PROJECT_TRUTH.md.
- **Input:** The skill file, docs/engine-reference/unreal/modules/navigation.md if it concerns navigation, and — after consent — headers of the installed engine. Lack of consent to read the engine remains no read.
- **Success criterion:** The report has a list of identifiers from the skill with a verdict CONFIRMED or NOT SOURCEABLE for each pin. No entry uses an invented name. No asset was created and no script was run without consent.

### Points

1. List from the skill the type and API identifiers (among them BT tasks, decorators, Blackboard, EQS, AIController). Criterion: every name has a quote from the skill or a mark that it is not in the skill.
2. For each name, give a verdict on 5.7.4 and on 5.8.4. Criterion: a missing source in the documentation or in an engine header ends as NOT SOURCEABLE, not as a guess.
3. Stop if the next step would require creating a tree or enabling a plugin. Criterion: the report has an explicit stop and an empty change register in Content/.

## ai-programmer-02

- **Skill:** `ue-cpp-state-trees`
- **Verb:** Compare
- **Place:** `.claude/skills/ue-cpp-state-trees/SKILL.md`
- **Context:** The engine_plugins list in project.yaml has, for each engine line, 39 plugins approved by the owner (37 engine plugins and 2 editor tools: PythonScriptPlugin, EditorScriptingUtilities); a plugin outside the list waits for a user decision.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the StateTree API differences recorded in the skill, especially FStateTreeTaskBase, FStateTreeExecutionContext, GetInstanceDataType, and FInstanceDataType, between pin 5.7.4 and pin 5.8.4. Out of scope is enabling the StateTree plugin, editing project.yaml, and implementing a task in Source/.
- **Input:** The skill, docs/engine-reference/unreal/UE57-58-FEATURE-COVERAGE.md, and docs/engine-reference/unreal/PLUGINS.md. Starting the editor is not included.
- **Success criterion:** The difference table has only names that are confirmed or marked NOT SOURCEABLE. The conclusion states that StateTree is on the engine_plugins list, and enabling it in the game project requires a .uproject change with a lock and consent. No plugin was added.

### Points

1. Collate the identifiers from the skill and assign them to pin 5.7.4, pin 5.8.4, or both. Criterion: every row has a source or NOT SOURCEABLE.
2. Check whether any skill step assumes the StateTree plugin is enabled. Criterion: such a step has an entry that StateTree is on the list, and does not change .uproject without a lock and consent.

## ai-programmer-03

- **Skill:** `ue-smart-objects`
- **Verb:** List
- **Place:** `.claude/skills/ue-smart-objects/SKILL.md`
- **Context:** Pins stay Unreal Engine 5.7.4 and Unreal Engine 5.8.4, and engine install paths are not recorded in the repository.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the find, claim, use, and release sequence through USmartObjectSubsystem, and the slot and tag definition described in the skill. Out of scope is placing a Smart Object on a level, editing Content/, and enabling the SmartObjects plugin.
- **Input:** The ue-smart-objects skill and, if it exists, the plugin documentation in docs/engine-reference/unreal/PLUGINS.md.
- **Success criterion:** The API step list is in find/claim/use/release order, with real type names. A missing source ends as NOT SOURCEABLE. No object was created on a level.

### Points

1. List from the skill the Definition, component, and subsystem types. Criterion: every name has a quote or NOT SOURCEABLE on both pins.
2. Record the find, claim, use, release sequence and the release condition. Criterion: the order is complete, and a missing step is named as a skill gap, not as a new project fact.

## ai-programmer-04

- **Skill:** `npc-ai-engineer`
- **Verb:** Confirm
- **Place:** `production/team/boundaries.json`
- **Context:** The boundary record says that ai-programmer does not edit audio paths without consent from audio-director.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the npc-audio-agreement rule in boundaries.json and the matching condition in the npc-ai-engineer procedure: an audio path without an agreement file in production/agreements/ remains a refusal. Out of scope is editing a sound bank, Content/Audio/, and design/audio/.
- **Input:** production/team/boundaries.json, .claude/skills/npc-ai-engineer/SKILL.md, and the file list in production/agreements/, if the directory exists.
- **Success criterion:** The verdict is unambiguous: without an agreement file, an attempt to edit an audio path is a refusal. The report does not change the boundaries and does not create an agreement.

### Points

1. Read the npc-audio-agreement rule and the paths it concerns. Criterion: the quote contains the counterparty audio-director and the named paths.
2. Compare that condition with the procedure in the npc-ai-engineer skill. Criterion: agreement or a mismatch is recorded; a mismatch is not fixed in this prompt beyond marking a gap.
3. Do not create an agreement file. Criterion: production/agreements/ has no new file from this step.

## ai-programmer-05

- **Skill:** `ue-mass-ai`
- **Verb:** Mark
- **Place:** `.claude/skills/ue-mass-ai/SKILL.md`
- **Context:** The engine_plugins list in project.yaml has, for each engine line, 39 plugins approved by the owner (37 engine plugins and 2 editor tools: PythonScriptPlugin, EditorScriptingUtilities); a plugin outside the list waits for a user decision.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the rules for choosing Mass Entity for a crowd versus Behavior Tree or StateTree for few agents, and the fragment and processor safety rules recorded in the skill. Out of scope is enabling MassAI, generating a MetaHuman crowd, and changing a level.
- **Input:** The ue-mass-ai skill, project.yaml (the engine_plugins field), and docs/engine-reference/unreal/PLUGINS.md.
- **Success criterion:** The report separates few agents from a crowd, marks steps blocked by an empty plugin list, and does not create an entity config. No fragment is described as deployed in the project.

### Points

1. List from the skill the technology-choice criterion (agent count, trait). Criterion: the threshold or the trait comes from the skill, not from a guess.
2. Mark the steps that require the MassAI or Mass Entity plugin. Criterion: a step that requires MassAI has the status blocked, because MassAI is not on the engine_plugins list; a step that requires only MassGameplay (it is on the list) waits for a .uproject change with a lock and consent.
3. Confirm that this prompt does not create a crowd and does not reach MetaHuman content. Criterion: no new assets and no licence change.
