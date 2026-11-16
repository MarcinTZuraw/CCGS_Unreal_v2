---
name: ue-gas-setup
description: "Set up or audit the Gameplay Ability System - ASC placement, replication mode, attribute sets, tags, effects, ability granting, cues, prediction, debugging."
owners: [ue-gas-specialist, gameplay-programmer]
argument-hint: "[setup|audit] [system]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *)
model: sonnet
---

# ue-gas-setup

**Responsible agents:** `ue-gas-specialist`, `gameplay-programmer`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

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

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-replication-audit`.

## UE 5.7.4 vs 5.8.4 (from Epic release notes; not verified against a 5.8 install)

- 5.8 deprecates the `FActiveGameplayEffectHandle(int32)` constructor; use `FActiveGameplayEffectHandle::GetInstantExecutedHandle`. Both forms compile on 5.7.
- Details and sources: docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md
