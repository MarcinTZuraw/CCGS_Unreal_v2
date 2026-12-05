# Gameplay ability catalog

Checked on 15 November 2026. The catalog of 25 `cfa` commands is not installed.

This is a fragment of CodeFizz Editor Agent (Gameplay Ability System). CodeFizz and UnrealMCP stay outside the kit. The description of that refusal: [UNREALMCP.md](UNREALMCP.md).

## What stays

Engine facts on the 5.8 line (UE 5.8.4) stay. No asset is created from them.

- `GameplayTags` is a runtime module in 5.6, 5.7, and 5.8. It does not require a plugin. An implicit tag exists only because a deeper tag sits under it. It has no ini entry of its own, and it is not renamed or deleted the way an explicit tag is.
- Renaming a tag together with its children is in the API from 5.7. Pin 5.8 is in that range. On 5.6 the same request must be rejected, not silently ignored.
- The `GameplayAbilities` plugin is off by default in 5.6, 5.7, and 5.8. This catalog does not enable it.
- `CancelAbilityTagsGameplayEffectComponent` is in 5.7 and 5.8, and it is not in 5.6.
- In 5.8 the gameplay-effect fields marked deprecated in 5.0 and 5.3 were removed. The modifier field set depends on the engine version.
- A gameplay effect is a data asset. It does not get a graph.
- An attribute set in Blueprint will not call `SetBaseAttributeValueFromReplication`: in 5.6, 5.7, and 5.8 that function has no `UFUNCTION`. Predicted client attributes require a C++ set.
- A cue notify writes both fields, `GameplayCueTag` and `GameplayCueName`. The first field alone looks fine in the panel and never fires cues.

These sentences add to [engine-reference/unreal/plugins/gameplay-ability-system.md](engine-reference/unreal/plugins/gameplay-ability-system.md). The pattern owner is `ue-gas-specialist`.

## What is left out

The rest of the catalog does not enter the kit and is not game mechanics.

- All 25 `cfa` commands, including creating tags, attribute sets, effects, abilities, and cues.
- A request to build a health, stamina, buff, and ability system. That system is not in `PROJECT_TRUTH.md`.
- Names from the examples: `Character.State.Dead`, `Ability.Dash`, `AS_Character`, `Health`, `MaxHealth`, `Stamina`, `GE_Damage`, `GE_Regen`, `GA_Dash`, `GC_Buff_ExtraSpeed`, `BP_Enemy`.
- `search_gas` searches and `get_ability_system_info` reads as agent tools.

This does not change the pin.
