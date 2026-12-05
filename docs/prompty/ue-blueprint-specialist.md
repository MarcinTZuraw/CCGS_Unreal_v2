# Prompts for agent `ue-blueprint-specialist`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## ue-blueprint-specialist-01

- **Skill:** `ue5-blueprint-specialist`
- **Verb:** Verify
- **Place:** `docs/BLUEPRINT-POLECENIA.md`
- **Context:** The Blueprint-plan catalog and the 10 structure commands are not installed. The editor rules on the 5.8 line stay: read the parent class, a widget as a variable before the bound event, compile and read the graph, the internal enum name, one initial struct member.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only those five rules from docs/BLUEPRINT-POLECENIA.md compared with the procedure in the skill ue5-blueprint-specialist, on pins 5.7.4 and 5.8.4. Out of scope is creating a plan, a spawner, a menu, and a loot struct, and installing the command catalog.
- **Input:** docs/BLUEPRINT-POLECENIA.md, .claude/skills/ue5-blueprint-specialist/SKILL.md, and tools/UE_BP_COMPILE_REPORT.md.
- **Success criterion:** Each of the five rules has a quote from the document and a note on whether the skill repeats it. No Blueprint was created or changed.

### Points

1. List the five rules from BLUEPRINT-POLECENIA.md. Criterion: the list is complete and quoted.
2. Compare them with the skill. Criterion: a missing rule is a skill gap, not a new project mechanic.

## ue-blueprint-specialist-02

- **Skill:** `ue5-blueprint-specialist`
- **Verb:** Mark
- **Place:** `docs/BLUEPRINT-POLECENIA.md`
- **Context:** Names from the Blueprint-plan catalog examples are not project content. The catalog does not create a plan, a spawner, a menu, a movement enum, or a loot struct.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking the example names from docs/BLUEPRINT-POLECENIA.md and from the skill ue5-blueprint-specialist that are not project content. Out of scope is creating those assets and moving the names into the game design.
- **Input:** docs/BLUEPRINT-POLECENIA.md and .claude/skills/ue5-blueprint-specialist/SKILL.md.
- **Success criterion:** The example-name list is finite and each name has the label "is not project content". No asset of such a name was created.

### Points

1. List the example names from the document and from the skill. Criterion: every name has a quote.
2. Mark them as outside project content. Criterion: none is used as a fact about the game.

## ue-blueprint-specialist-03

- **Skill:** `ue-bp-cpp-boundary`
- **Verb:** Split
- **Place:** `docs/PROMPTY.md`
- **Context:** When a plan moves to C++, the Blueprint stays untouched. What cannot be moved is marked. Compilation waits for the choice of engine line and for consent for a script.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the split from the skill ue-bp-cpp-boundary and from docs/PROMPTY.md: what stays in the Blueprint, what may go to C++, and what cannot be moved and must be marked. Out of scope is editing the graph, compilation, and deleting the Blueprint after the move.
- **Input:** docs/PROMPTY.md and .claude/skills/ue-bp-cpp-boundary/SKILL.md.
- **Success criterion:** The table has three columns: stays in BP, candidate for C++, not transferable. The Blueprint is not touched. Compilation does not start.

### Points

1. List the boundary criteria from the skill. Criterion: every criterion has a quote.
2. Add the rule from PROMPTY.md about the untouched Blueprint and about marking the rest. Criterion: both rules are in the table.

## ue-blueprint-specialist-04

- **Skill:** `ue-bp-cpp-boundary`
- **Verb:** List
- **Place:** `.claude/skills/ue-bp-cpp-boundary/SKILL.md`
- **Context:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Compilation waits for consent for a script. Consent stays off until it is given.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the UFUNCTION and UPROPERTY specifiers needed for C++ exposure according to the skill ue-bp-cpp-boundary, without moving the graph and without compilation. Out of scope is changing project headers and deleting Blueprint nodes.
- **Input:** .claude/skills/ue-bp-cpp-boundary/SKILL.md and .claude/skills/ue-cpp-conventions/SKILL.md as a read of the conventions, without an edit.
- **Success criterion:** The specifier list has a source or NOT SOURCEABLE on both pins. The Blueprint graph was not changed. UBT does not start.

### Points

1. List the specifiers and the typical traps from the skill. Criterion: every name has a quote or NOT SOURCEABLE.
2. Mark the ones the skill ties to a native event or to a data-only Blueprint. Criterion: the split is in the table.

## ue-blueprint-specialist-05

- **Skill:** `ue5-blueprint-specialist`
- **Verb:** Confirm
- **Place:** `docs/BLUEPRINT-POLECENIA.md`
- **Context:** The Blueprint-plan catalog and the 10 structure commands are not installed. That does not change the pin.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only confirmation that the command catalog is not installed and that the skill ue5-blueprint-specialist must not treat it as an available tool or create a spawner, a menu, or a loot struct from it. Out of scope is installing the catalog and building those assets.
- **Input:** docs/BLUEPRINT-POLECENIA.md, PROJECT_TRUTH.md, and .claude/skills/ue5-blueprint-specialist/SKILL.md.
- **Success criterion:** The verdict quotes that the catalog is not installed. In the skill, the places that would assume its presence are marked. Nothing was installed or created.

### Points

1. Quote the sentence about the lack of installation from the document and from the project truth. Criterion: both sources agree or the mismatch is named.
2. Mark in the skill the steps that would call the missing catalog. Criterion: those steps are blocked.
