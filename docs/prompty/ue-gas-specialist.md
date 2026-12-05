# Prompts for agent `ue-gas-specialist`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## ue-gas-specialist-01

- **Skill:** `ue-gas-setup`
- **Verb:** Verify
- **Place:** `docs/GAS-POLECENIA.md`
- **Context:** The GameplayAbilities plugin is on the allowed list (engine_plugins) and the AAA template enables it; mechanics come into being only from the game-project document. The 25-command cfa catalog is not installed and does not create a health, stamina, buff, or ability system.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only confirmation that the GameplayAbilities plugin is on the allowed list and that mechanics wait for the game-project document, and a record of the real grant and query API: GiveAbility, K2_GiveAbility, ClearAbility, HasMatchingGameplayTag, and UAbilityTask_*. Out of scope is enabling the plugin, building a health system, and using the cfa catalog.
- **Input:** docs/GAS-POLECENIA.md, docs/engine-reference/unreal/plugins/gameplay-ability-system.md, .claude/skills/ue-gas-setup/SKILL.md, and project.yaml.
- **Success criterion:** The report quotes the plugin as staying disabled, lists only confirmed API names or NOT SOURCEABLE, and does not enable GameplayAbilities. No ability was granted.

### Points

1. Quote the plugin state from GAS-POLECENIA.md and from project.yaml. Criterion: the conclusion is "stays disabled", not "enable".
2. List GiveAbility, K2_GiveAbility, ClearAbility, HasMatchingGameplayTag, and the prefix UAbilityTask_*. Criterion: every entry has a source in the pin documentation or NOT SOURCEABLE.

## ue-gas-specialist-02

- **Skill:** `ue-gas-setup`
- **Verb:** Mark
- **Place:** `.claude/skills/ue-gas-setup/SKILL.md`
- **Context:** Names from the cfa catalog examples are not project content. Invented API names do not come from memory as an engine fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking names banned as invented or as coming from examples that must not be used: GiveGameplayAbility, HasTag, UGameplayAttributeSet, UGameplayTagsLibrary, UGameplayTask_* as ability tasks, and UCueHandlerComponent, and also the examples Character.State.Dead, Ability.Dash, and AS_Character. Out of scope is fixing those names by enabling GAS and creating project tags.
- **Input:** docs/GAS-POLECENIA.md, .claude/skills/ue-gas-setup/SKILL.md, and tools/ue_api_anchor_check.py as a description of the anchors, without starting the engine.
- **Success criterion:** The banned-name list is complete relative to this scope and none of them is recommended for use. The report does not create tags or attribute sets.

### Points

1. Search the skill and the documentation for these names. Criterion: each has the status "do not use" or "does not occur, stays banned".
2. Separate the real API (GiveAbility, HasMatchingGameplayTag, UAbilityTask_*) from the banned list. Criterion: the two lists do not contain the same names.

## ue-gas-specialist-03

- **Skill:** `ue-gas-setup`
- **Verb:** Compare
- **Place:** `docs/engine-reference/unreal/plugins/gameplay-ability-system.md`
- **Context:** In 5.8, gameplay-effect fields marked as obsolete in 5.0 and 5.3 were removed. CancelAbilityTagsGameplayEffectComponent is in 5.7 and 5.8, and it is absent in 5.6.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the GAS differences between pin 5.7.4 and pin 5.8.4 in the set documentation: the obsolete constructor FActiveGameplayEffectHandle(int32) on 5.8, the removed effect fields, and the presence of CancelAbilityTagsGameplayEffectComponent from 5.7. Out of scope is enabling the plugin and building effects in Content/.
- **Input:** docs/GAS-POLECENIA.md, docs/engine-reference/unreal/plugins/gameplay-ability-system.md, docs/engine-reference/unreal/deprecated-apis.md, and .claude/skills/ue-gas-setup/SKILL.md.
- **Success criterion:** The difference table has a pin, a quote, and a verdict. FActiveGameplayEffectHandle(int32) is marked as obsolete on 5.8. No effect was created.

### Points

1. Collate the claims about 5.7.4 and about 5.8.4 from the named files. Criterion: every claim has a quote.
2. Mark the constructors and fields that must not be recommended on 5.8.4. Criterion: the list is finite and does not come from memory outside the sources.

## ue-gas-specialist-04

- **Skill:** `ue-behavior-trees`
- **Verb:** Split
- **Place:** `.claude/skills/ue-behavior-trees/SKILL.md`
- **Context:** The GameplayAbilities plugin is on the allowed list (engine_plugins) and the AAA template enables it; mechanics come into being only from the game-project document. AI mechanics are not described as built.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the boundary of Behavior Tree, Blackboard, and EQS versus GAS: the skill ue-behavior-trees does not grant abilities through invented APIs and does not assume GameplayAbilities is enabled. Out of scope is building a tree, enabling both systems, and joining them in Content/.
- **Input:** .claude/skills/ue-behavior-trees/SKILL.md, .claude/skills/ue-gas-setup/SKILL.md, and docs/GAS-POLECENIA.md.
- **Success criterion:** The boundary table separates BT tasks from granting abilities. On the GAS side only real API names remain, without enabling them. No asset was created.

### Points

1. List what the BT skill describes as its own (tree, Blackboard, EQS, AIController). Criterion: the list has quotes.
2. Mark every place that would call GiveGameplayAbility or would assume GAS is enabled. Criterion: such a place is blocked, and the corrected name, if one is needed, is GiveAbility or K2_GiveAbility, still without enabling the plugin.

## ue-gas-specialist-05

- **Skill:** `ue-gas-setup`
- **Verb:** Confirm
- **Place:** `docs/GAS-POLECENIA.md`
- **Context:** An attribute set in Blueprint will not call SetBaseAttributeValueFromReplication: in 5.6, 5.7, and 5.8 that function has no UFUNCTION. A cue notification writes both fields, GameplayCueTag and GameplayCueName.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only confirmation of these two engine facts and of the conclusion that predicted client attributes need a set in C++, and that the cfa catalog is not installed. Out of scope is creating an attribute set and cues, and enabling the plugin.
- **Input:** docs/GAS-POLECENIA.md, docs/engine-reference/unreal/plugins/gameplay-ability-system.md, and .claude/skills/ue-gas-setup/SKILL.md.
- **Success criterion:** The report quotes the lack of a UFUNCTION on SetBaseAttributeValueFromReplication, the requirement of both cue fields, and the lack of a cfa catalog installation. Nothing was created in Content/.

### Points

1. Quote both facts about attribute replication and about the cue. Criterion: the quotes come from an existing document.
2. Confirm that the skill does not tell anyone to bypass these limits in Blueprint. Criterion: a skill mismatch, if there is one, is marked, not silently fixed in the Desktop copy.
