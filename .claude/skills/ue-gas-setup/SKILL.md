---
name: ue-gas-setup
description: "Set up or audit the Gameplay Ability System - ASC placement, replication mode, attribute sets, tags, effects, ability granting, cues, prediction, debugging. MUST use when the Gameplay Ability System is set up or extended."
owners: [ue-gas-specialist, gameplay-programmer]
argument-hint: "[setup|audit] [system]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *), Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *)
model: sonnet
---

# ue-gas-setup

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

**Responsible agents:** `ue-gas-specialist`, `gameplay-programmer`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Gameplay Ability System" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-for-unreal-engine?application_version=5.7)). `GameplayAbilities` plugin present, off by default (not Beta/Experimental). 10 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| UE 5.8.4 | Epic page "Gameplay Ability System" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-for-unreal-engine?application_version=5.8)). `GameplayAbilities` present, off by default; `FActiveGameplayEffectHandle(int32)` is deprecated on 5.8 (see body). 10 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Pre-flight.** Read `docs/engine-reference/unreal/plugins/gameplay-ability-system.md`. Confirm plugin `GameplayAbilities` is enabled in the allowed plugin list (no plugin outside the project allowlist) and `GameplayAbilities`, `GameplayTags`, `GameplayTasks` are in `Build.cs`. `UAbilitySystemGlobals::InitGlobalData()` is called automatically on first use in 5.7 (verified in `AbilitySystemGlobals.h`/engine source); do NOT add a manual call or `AbilitySystemGlobalsClassName` boilerplate unless the project subclasses the globals. For any other engine version: `NOT SOURCEABLE - InitGlobalData` unless the engine reference says so.
2. **ASC placement and replication mode.**
   - Player characters: ASC and attribute sets on `APlayerState` (survives respawn), replication mode `Mixed`; AI: ASC on the pawn, `Minimal`; single-player prototypes: `Full`.
   - The owner implements `IAbilitySystemInterface`; `InitAbilityActorInfo(Owner, Avatar)` is called in `PossessedBy` (server) and `OnRep_PlayerState` (client) - or `BeginPlay` for pawn-owned ASCs.
3. **Attribute sets.** One set per theme; `ATTRIBUTE_ACCESSORS` macros; `ReplicatedUsing=OnRep_X` with `GAMEPLAYATTRIBUTE_REPNOTIFY`; `DOREPLIFETIME_CONDITION_NOTIFY(..., REPNOTIFY_Always)`; clamp in `PreAttributeChange`/`PostGameplayEffectExecute`; use a meta attribute (e.g. `IncomingDamage`) for damage pipelines; initialise from a default Gameplay Effect or Data Table, not constructor literals.
4. **Tags.** Native tags declared once (`UE_DECLARE_GAMEPLAY_TAG_EXTERN` / `UE_DEFINE_GAMEPLAY_TAG`) or in `Config/Tags/*.ini`; hierarchy `State.*`, `Ability.*`, `Effect.*`, `GameplayCue.*` (cues must live under `GameplayCue.`); no string literals for tags in gameplay code.
5. **Abilities and effects.** Project base ability class; `InstancingPolicy = InstancedPerActor` unless justified; `NetExecutionPolicy = LocalPredicted` for player-feel abilities; cost and cooldown only as Gameplay Effects; `CommitAbility` then `EndAbility` on every path (also on cancel); async flow through Ability Tasks; effects data-driven as Blueprint data-only subclasses with stacking, duration and removal documented.
6. **Granting and input.** Abilities granted server-side with `FGameplayAbilitySpec` (level, input id or Enhanced Input tag binding - see `/ue-enhanced-input`); never grant on the client.
7. **Cues.** Static (`GameplayCueNotify_Static`) for instant, Actor-based for looping; cue asset paths registered in the Asset Manager / cue scan settings; Niagara/audio inside cues reuses existing assets.
8. **Debug and test.** `showdebug abilitysystem`, `AbilitySystem.Debug.NextCategory`, gameplay debugger; add an automation test per ability using `/ue-automation-tests`; multiplayer behaviour reviewed with `/ue-replication-audit`.

## Output
`setup`: proposed file list and class skeleton, then ask "May I write this to [paths]?". `audit`: checklist table (step, status, `file:line`) and verdict.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- `InitGlobalData` is automatic in 5.7 (see Pre-flight). Console `showdebug abilitysystem` exists (AbilitySystemComponent.cpp).
- Plugin `GameplayAbilities` ships as a stock engine plugin; confirm it against the project allowlist.

## GAS API names checked on both pins (2026-11-17)
Checked in `Engine/Plugins/Runtime/GameplayAbilities` and `Runtime/GameplayTags` of the installed 5.7.4 and 5.8.4 engines; the same on both pins unless marked.
- Granting (server only): `UAbilitySystemComponent::GiveAbility(FGameplayAbilitySpec)`, `GiveAbilityAndActivateOnce`, Blueprint `K2_GiveAbility` (node "Give Ability", `BlueprintAuthorityOnly`, takes class, level and `InputID`); removal `ClearAbility(Handle)`. Abilities can also be granted by an effect through the effect component `UAbilitiesGameplayEffectComponent` (display name "Grant Gameplay Abilities", list `GrantAbilityConfigs`); the old effect field `GrantedAbilities` is `UE_DEPRECATED(5.3)` on both pins. `GiveGameplayAbility` / `RemoveGameplayAbility` do not exist.
- Tag checks on an actor's ASC: `HasMatchingGameplayTag` and `GetOwnedGameplayTags`. `HasTag` belongs to `FGameplayTagContainer`, not to the ASC. The Blueprint tag library is `UBlueprintGameplayTagLibrary`; there is no `UGameplayTagsLibrary`.
- Attribute sets derive from `UAttributeSet` (there is no `UGameplayAttributeSet`); `InitAbilityActorInfo(Owner, Avatar)` is the init call, not `InitComponent`.
- Cost and cooldown are effects: `CommitAbility` runs `CheckCost`/`CheckCooldown` and `ApplyCost`/`ApplyCooldown`; the remaining time comes from `UGameplayAbility::GetCooldownTimeRemaining`. Never model a cooldown as a timer that removes the ability.
- Effect duration is `EGameplayEffectDurationType` (`Instant`, `Infinite`, `HasDuration`); modifiers are `FGameplayModifierInfo` with `EGameplayModOp`.
- Cues are cosmetic only: `ExecuteGameplayCue` on the ASC, notifies `GameplayCueNotify_Static` / `GameplayCueNotify_Actor`, tags under `GameplayCue.`. There is no `UCueHandlerComponent`; cues never grant abilities.
- Asynchronous steps and montages inside abilities: `ue-gas-ability-tasks`.
- 5.8.4 only: `FActiveGameplayEffectHandle(int32)` is `UE_DEPRECATED(5.8)` (`ActiveGameplayEffectHandle.h`); use `FActiveGameplayEffectHandle::GenerateNewHandle(OwningASC)` for a real handle or `GetInstantExecutedHandle()` for an instant effect. `ResetGlobalHandleMap` and `RemoveFromGlobalMap` are deprecated empty functions on 5.8.4; delete calls to them.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-replication-audit`.

## UE 5.7.4 vs 5.8.4 (Epic release notes; the handle change is confirmed in the installed 5.8.4 header)

- 5.8 deprecates the `FActiveGameplayEffectHandle(int32)` constructor; use `FActiveGameplayEffectHandle::GetInstantExecutedHandle`. Both forms compile on 5.7. Confirmed in the installed 5.8.4 header on 2026-11-17; see "GAS API names checked on both pins".
- Details and sources: docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md

## Execution pack: effect components, Python, engine tests, genres (checked 2026-11-28)

Effect components (both pins, `GameplayAbilities/Public/GameplayEffectComponents/`): since 5.3 an effect's optional behaviour lives in `UGameplayEffect::GEComponents` (display name "Components"), not in the old effect fields. Components present on 5.7.4 and 5.8.4: `UAbilitiesGameplayEffectComponent`, `UAdditionalEffectsGameplayEffectComponent`, `UAssetTagsGameplayEffectComponent`, `UBlockAbilityTagsGameplayEffectComponent`, `UCancelAbilityTagsGameplayEffectComponent`, `UChanceToApplyGameplayEffectComponent`, `UCustomCanApplyGameplayEffectComponent`, `UImmunityGameplayEffectComponent`, `URemoveOtherGameplayEffectComponent`, `UTargetTagRequirementsGameplayEffectComponent`, `UTargetTagsGameplayEffectComponent`. C++ reads one with `FindComponent<T>()`; an effect built in code adds one with `FindOrAddComponent<T>()`. Fields marked `UE_DEPRECATED(5.3)` that a review flags include `GrantedAbilities`, `ConditionalGameplayEffects`, `PrematureExpirationEffectClasses`, `RoutineExpirationEffectClasses`, `UIData`, `InheritableGameplayEffectTags`, `InheritableOwnedTagsContainer`, `InheritableBlockedAbilityTagsContainer`, `OngoingTagRequirements`, `ApplicationTagRequirements`, `RemovalTagRequirements`, `RemoveGameplayEffectsWithTags`, `GrantedApplicationImmunityTags`, `GrantedApplicationImmunityQuery` and `RemoveGameplayEffectQuery`; the chance field is already renamed `ChanceToApplyToTarget_DEPRECATED`. The `bFactorInStackCount` overloads are deprecated since 5.6.

Python audit (read-only). This needs `PythonScriptPlugin`, which is on the `engine_plugins` allowlist for both pins (`Q-ARCHITECTURE-002`) but must be enabled in the project `.uproject`; without it the step is "not applicable" and the same fields are read in the Blueprint class defaults. Run through `python tools/ue_run.py python --script <file>`, never through a remote console; confirm every property name with `dir()` on the pin.

```python
import unreal
pin = unreal.SystemLibrary.get_engine_version()
for path in ["<ability Blueprint path>", "<effect Blueprint path>"]:
    cdo = unreal.get_default_object(unreal.load_object(None, path + "_C"))
    if isinstance(cdo, unreal.GameplayAbility):
        unreal.log("CCGS_GAS_AUDIT pin={} ability={} instancing={} net={} cost={} cooldown={}".format(
            pin, path, cdo.get_editor_property("instancing_policy"), cdo.get_editor_property("net_execution_policy"),
            cdo.get_editor_property("cost_gameplay_effect_class"), cdo.get_editor_property("cooldown_gameplay_effect_class")))
    elif isinstance(cdo, unreal.GameplayEffect):
        unreal.log("CCGS_GAS_AUDIT pin={} effect={} duration={} components={}".format(
            pin, path, cdo.get_editor_property("duration_policy"), len(cdo.get_editor_property("ge_components"))))
```

Engine tests on the pin (same set on 5.7.4 and 5.8.4): `python tools/ue_run.py test --filter System.AbilitySystem` runs four simple tests (`System.AbilitySystem.PredictionKey.UnitTest`, `.PredictionKey.ScopedPredictions`, `.GameplayTagRequirements.ConvertTagFieldsToTagQuery`, `.GameplayTagCountContainer`), the complex `System.AbilitySystem.GameplayEffects` test with eight cases (among them instant damage, damage remap, mana buff, attribute aggregators and periodic damage) and `System.AbilitySystem.AbilitySystemComponent`. They prove the engine module on this machine; the project proof stays the project's own `<Project>.GAS` tests in section 4.

Genre profiles (systems in `.claude/docs/genres/genres.json` that list this skill):

| Genre | System | Emphasis for this skill |
|---|---|---|
| `fps` | Weapons: hitscan/projectile, fire rate, recoil, ammo | ammo and fire rate as attributes and cost effects; `LocalPredicted` fire |
| `tpp_action` | Melee combo, dodge, block/parry | state tags block and cancel abilities; i-frames as a timed effect |
| `rpg` | Abilities and combat | ability levels from `FGameplayAbilitySpec`; attribute sets per theme |
| `action_adventure` | Combat (lighter than tpp_action) | few abilities, same ASC rules |
| `stealth` | Takedowns | takedown ability gated by tags; animation side in `ue-motion-contextual-anim` |
| `roguelike` | Items and relics with synergies | relics as infinite effects with stacking rules |
| `metroidvania` | Ability gating by tags | unlocks as granted abilities or owned tags; save the grant, not the tag |
| `moba` | Hero kit: 4 abilities with cooldowns, mana and levels | cooldown and cost effects only; server-side granting |

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the Gameplay Ability System is set up or extended.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Pre-flight. Read `docs/engine-reference/unreal/plugins/gameplay-ability-system.md`. Confirm plugin `GameplayAbilities` is enabled in the allowed ...
3. ASC placement and replication mode.
4. Attribute sets. One set per theme; `ATTRIBUTE_ACCESSORS` macros; `ReplicatedUsing=OnRep_X` with `GAMEPLAYATTRIBUTE_REPNOTIFY`; ...
5. Tags. Native tags declared once (`UE_DECLARE_GAMEPLAY_TAG_EXTERN` / `UE_DEFINE_GAMEPLAY_TAG`) or in `Config/Tags/*.ini`; hierarchy `State.*`, ...
6. Abilities and effects. Project base ability class; `InstancingPolicy = InstancedPerActor` unless justified; `NetExecutionPolicy = LocalPredicted` for ...
7. Granting and input. Abilities granted server-side with `FGameplayAbilitySpec` (level, input id or Enhanced Input tag binding - see ...
8. Cues. Static (`GameplayCueNotify_Static`) for instant, Actor-based for looping; cue asset paths registered in the Asset Manager / cue scan settings; ...
9. Debug and test. `showdebug abilitysystem`, `AbilitySystem.Debug.NextCategory`, gameplay debugger; add an automation test per ability using ...
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER apply gameplay effects on clients that the server does not predict or own.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT log of `Build.bat <Target> Win64 Development -Project=<Project>.uproject` ending with exit code 0 and `UnrealEditor-Cmd <Project>.uproject -ExecCmds="Automation RunTests <Project>.GAS;Quit" -unattended -ReportExportPath=<dir>` with the report showing those tests passed for ability activation and attribute changes, plus `showdebug abilitysystem` in PIE.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Attributes are clamped
- [ ] Abilities are tested with network latency
- [ ] Tags block and cancel correctly
- [ ] Effects use effect components (`GEComponents`), not the fields deprecated since 5.3
- [ ] Engine tests `System.AbilitySystem` were run on the active pin before the project GAS tests

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Gameplay Ability System" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-for-unreal-engine?application_version=5.7)). `GameplayAbilities` plugin present, off by default (not Beta/Experimental). 10 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| 5.8.4 | Epic page "Gameplay Ability System" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-for-unreal-engine?application_version=5.8)). `GameplayAbilities` present, off by default; `FActiveGameplayEffectHandle(int32)` is deprecated on 5.8 (see body). 10 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.8.4: `GameplayAbilities` present, off by default; `FActiveGameplayEffectHandle(int32)` is deprecated on 5.8 (see body).
- 5.7.4: no 5.7.4-only pitfall was found in the pin check; anything described only for 5.8 is NOT available on 5.7.4.
- Both pins: granting abilities through the effect field `GrantedAbilities`, or setting tag, immunity, conditional-effect or chance fields directly on the effect; these are deprecated since 5.3, use the matching effect components (`UAbilitiesGameplayEffectComponent`, `UTargetTagsGameplayEffectComponent`, `UImmunityGameplayEffectComponent`, `UAdditionalEffectsGameplayEffectComponent`, `UChanceToApplyGameplayEffectComponent`).

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-for-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-for-unreal-engine?application_version=5.8
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `docs/engine-reference/unreal/plugins/gameplay-ability-system.md`
- Repository: `tools/team.py`
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Runtime/GameplayAbilities/Source/GameplayAbilities/Public/GameplayEffect.h`, `Public/GameplayEffectComponents/`, `Public/Abilities/GameplayAbility.h`, `Private/Tests/`; repository `.claude/docs/genres/genres.json`.
<!-- skill-contract:end -->
