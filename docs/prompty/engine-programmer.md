# Prompts for agent `engine-programmer`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## engine-programmer-01

- **Skill:** `ue-cpp-module-build-system`
- **Verb:** Verify
- **Place:** `.claude/skills/ue-cpp-module-build-system/SKILL.md`
- **Context:** The project chooses one line in project.yaml in the field engine.version, the value 5.7 or 5.8.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the module conventions, Build.cs files, and loading phases recorded in the skill, checked separately for pin 5.7.4 and 5.8.4. Out of scope is compilation, changing Target.cs, and adding modules to the game project.
- **Input:** The skill, project.yaml, and docs/engine-reference/unreal/VERSION.md. UBT does not start.
- **Success criterion:** The Build.cs rule list has a source in the skill or NOT SOURCEABLE. No build process was started. The report does not change module files.

### Points

1. List from the skill the required module elements (Build.cs, dependencies, module type). Criterion: every item has a quote.
2. Mark elements that cannot be confirmed without engine sources or without consent for a script. Criterion: those elements are NOT ASSESSED or NOT SOURCEABLE.

## engine-programmer-02

- **Skill:** `ue-logging-and-assertions`
- **Verb:** Collate
- **Place:** `.claude/skills/ue-logging-and-assertions/SKILL.md`
- **Context:** The two fully supported engines are Unreal Engine 5.7.4 and Unreal Engine 5.8.4.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the allowed logging and assertion macros described in the skill, including UE_LOG and check and ensure, together with the places where the skill forbids them. Out of scope is adding log categories to the project and starting the editor.
- **Input:** The ue-logging-and-assertions skill and docs/engine-reference/unreal/deprecated-apis.md, if it concerns macros.
- **Success criterion:** The macro table distinguishes a log, an assertion, and a ban. An invented name does not enter the table, or it is marked as banned. Nothing was compiled.

### Points

1. List the macros and categories from the skill. Criterion: every name has a quote.
2. Mark macros that are obsolete or absent on one of the pins. Criterion: such an entry has a pin and a source, or NOT SOURCEABLE.

## engine-programmer-03

- **Skill:** `ue-physics-chaos`
- **Verb:** Compare
- **Place:** `docs/engine-reference/unreal/modules/physics.md`
- **Context:** In project.yaml the field engine.physics has the value Chaos. A full collision system and destruction of buildings and cars does not enter the set from the notes about prompts.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the Chaos differences between the documentation of pin 5.7.4 and of pin 5.8.4 in physics.md and in the skill ue-physics-chaos: channels, traces, overlaps, substep, and asynchronous physics. Out of scope is enabling destruction, vehicle, and cloth as project mechanics, and editing levels.
- **Input:** docs/engine-reference/unreal/modules/physics.md, .claude/skills/ue-physics-chaos/SKILL.md, and docs/engine-reference/unreal/breaking-changes.md.
- **Success criterion:** The difference table does not present destruction or vehicles as an approved mechanic. Every API difference has a source or NOT SOURCEABLE. The project was not changed.

### Points

1. Collate the claims about Chaos from both files. Criterion: every claim has a pin and a quote.
2. Separate engine facts from game mechanics. Criterion: no entry claims that destruction or vehicles are built in the project.

## engine-programmer-04

- **Skill:** `ue-navigating-engine-source`
- **Verb:** List
- **Place:** `.claude/skills/ue-navigating-engine-source/SKILL.md`
- **Context:** Engine install paths are not recorded in the repository.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the procedure for reading the official documentation and the headers of the installed engine, when an API name is not in docs/engine-reference. Out of scope is guessing an API from memory, copying engine sources into the repository, and starting UBT.
- **Input:** The skill, docs/engine-reference/unreal/VERSION.md, docs/engine-reference/unreal/deprecated-apis.md, and tools/ue_engine_path.py as the way to point at the engine root without writing the path into the repository.
- **Success criterion:** The procedure ends as CONFIRMED, NOT SOURCEABLE, or NOT ASSESSED, when the engine root is not available. No name is invented. An install path does not land in a repository file.

### Points

1. List the order: first docs/engine-reference, then engine headers after consent, never memory. Criterion: that order is in the report.
2. Describe how tools/ue_engine_path.py points at the root without writing it into project.yaml. Criterion: the report does not contain a new path written in the repository.

## engine-programmer-05

- **Skill:** `ue-cpp-async-threading`
- **Verb:** Mark
- **Place:** `.claude/skills/ue-cpp-async-threading/SKILL.md`
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the game-thread rules versus asynchronous tasks, and the bans recorded in the skill ue-cpp-async-threading. Out of scope is adding workers, changing project code, and measuring performance without a trace file.
- **Input:** The ue-cpp-async-threading skill and docs/engine-reference/unreal/deprecated-apis.md, if it concerns task APIs.
- **Success criterion:** Every skill rule is marked as in force on both pins, only on one, or NOT SOURCEABLE. The report does not add a thread to the project.

### Points

1. List from the skill the rules for access to UObject and the game thread. Criterion: every rule has a quote.
2. Mark APIs that are not in the pin documentation. Criterion: such a name is not recommended for use.
