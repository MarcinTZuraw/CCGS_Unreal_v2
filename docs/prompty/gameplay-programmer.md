# Prompts for agent `gameplay-programmer`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## gameplay-programmer-01

- **Skill:** `ue-enhanced-input`
- **Verb:** Verify
- **Place:** `docs/engine-reference/unreal/modules/input.md`
- **Context:** The world-and-data catalog is not installed and does not create input actions or tables. Names from its examples are not project content.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the Enhanced Input type names from the skill ue-enhanced-input, including UInputAction and UInputMappingContext, compared with docs/engine-reference/unreal/modules/input.md on both pins. Out of scope is creating input assets, tying in CommonUI, and changing the game project.
- **Input:** docs/engine-reference/unreal/modules/input.md, .claude/skills/ue-enhanced-input/SKILL.md, and docs/SWIAT-DANE.md as the boundary of what the catalog does not install.
- **Success criterion:** Every identifier has a verdict CONFIRMED or NOT SOURCEABLE on 5.7.4 and 5.8.4. The report does not create an Input Action and does not name catalog examples as project content.

### Points

1. List the types and APIs from the skill (actions, mapping contexts, triggers, modifiers, C++ binding). Criterion: the list comes from the skill.
2. Compare them with modules/input.md. Criterion: a name outside the documentation ends as NOT SOURCEABLE, not as a guess.

## gameplay-programmer-02

- **Skill:** `ue-cpp-gameplay-tags-messaging`
- **Verb:** Confirm
- **Place:** `docs/GAS-POLECENIA.md`
- **Context:** GameplayTags is an engine module on the 5.8 line and does not require a plugin. The GameplayAbilities plugin is on the allowed list (engine_plugins) and the AAA template enables it; mechanics come into being only from the game-project document.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only confirmation that tag queries use a real API, including HasMatchingGameplayTag, FGameplayTag, FGameplayTagContainer, and FGameplayTagQuery, and not the invented name HasTag, and that the GameplayTags module does not require a plugin. Out of scope is enabling GameplayAbilities, creating a project tag tree, and using examples from the cfa catalog.
- **Input:** docs/GAS-POLECENIA.md, .claude/skills/ue-cpp-gameplay-tags-messaging/SKILL.md, and docs/engine-reference/unreal/plugins/gameplay-ability-system.md.
- **Success criterion:** The report quotes that GameplayTags does not require a plugin, rejects HasTag as an invented name, and does not enable GameplayAbilities. No tag from the catalog examples becomes project content.

### Points

1. Collate the tag API names from the skill with the record in GAS-POLECENIA.md. Criterion: HasMatchingGameplayTag is distinguished from HasTag.
2. Confirm the state of the GameplayAbilities plugin and the independence of the GameplayTags module. Criterion: a quote from an existing document, without changing project.yaml.

## gameplay-programmer-03

- **Skill:** `ue-subsystems`
- **Verb:** List
- **Place:** `.claude/skills/ue-subsystems/SKILL.md`
- **Context:** The project chooses one line in project.yaml. The engine_plugins list in project.yaml has, for each engine line, 39 plugins approved by the owner (37 engine plugins and 2 editor tools: PythonScriptPlugin, EditorScriptingUtilities); a plugin outside the list waits for a user decision.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the lifetimes of the Engine, Editor, GameInstance, and LocalPlayer subsystems, and the access rules from C++ and Blueprint recorded in the skill. Out of scope is adding a subsystem to the project and access from Python in the editor, because Python in the editor stays off.
- **Input:** .claude/skills/ue-subsystems/SKILL.md, docs/NARZEDZIA-EDYTORA.md, and PROJECT_TRUTH.md (remote Python in the editor stays off; scripts from the repository go through tools/ue_run.py python).
- **Success criterion:** The lifetime table has four subsystem types with a source. The Python path is marked as blocked by the project state. No subsystem was added.

### Points

1. List the four subsystem owners and their life cycle from the skill. Criterion: every row has a quote.
2. Mark access from Python as out of scope against Python being off in the editor. Criterion: the report does not propose running -run=pythonscript.

## gameplay-programmer-04

- **Skill:** `ue-debugging-techniques`
- **Verb:** Collate
- **Place:** `.claude/skills/ue-debugging-techniques/SKILL.md`
- **Context:** Frame cost comes from a .utrace file. A prompt about a profile does not set a budget.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only the diagnosis tools from the skill: Gameplay Debugger categories, Visual Logger and UE_VLOG, the debug camera, and stat commands, without setting a frame budget. Out of scope is starting PIE or the editor without consent, and using a trace to invent a budget.
- **Input:** The ue-debugging-techniques skill, docs/PROMPTY.md, and docs/NARZEDZIA-EDYTORA.md (the frame budget comes from a trace).
- **Success criterion:** The tool list contains no invented commands. Every command that starts the editor is marked as waiting for consent and for the flag `-RenderOffScreen`. A budget of 60 frames does not appear as the project budget.

### Points

1. List from the skill the diagnostic categories and the UE_VLOG macros. Criterion: every name has a quote or NOT SOURCEABLE.
2. Separate reading the documentation from a run. Criterion: a run stays unexecuted without consent.

## gameplay-programmer-05

- **Skill:** `ue-cpp-savegames`
- **Verb:** Mark
- **Place:** `.claude/skills/ue-cpp-savegames/SKILL.md`
- **Context:** The world-and-data catalog is not installed. Names from its examples are not project content. There is no approved crafting recipe.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking the real save API USaveGame, including SaveGameToSlot, AsyncSaveGameToSlot, LoadGameFromSlot, DoesSaveGameExist, and DeleteGameInSlot, against invented names, and stressing that a progress-save system is not described as built. Out of scope is implementing slots and deleting the user's saves.
- **Input:** .claude/skills/ue-cpp-savegames/SKILL.md and PROJECT_TRUTH.md as a filter of approved mechanics.
- **Success criterion:** The API list has only names from the skill with a source verdict. The report does not claim that a game save exists in the project. No save file was created or deleted.

### Points

1. List the identifiers from the skill and reject names outside it. Criterion: every accepted name has a quote.
2. Record that the save mechanic does not stand in PROJECT_TRUTH.md as built. Criterion: that conclusion has a quote from the project truth or from the catalog document, not from a guess.
