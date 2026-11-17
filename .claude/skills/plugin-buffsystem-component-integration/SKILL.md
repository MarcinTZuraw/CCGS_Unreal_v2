---
name: plugin-buffsystem-component-integration
description: "UAC_BuffSystem and ABuffActorBase integration: activation API, native events, RPC flow, who ticks durations, AI/server pitfalls. Use when a pawn gets the component, an effect actor is written, or buffs fail in multiplayer or on AI."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, network-programmer, ue-replication-specialist, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin BuffSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [BuffSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [gameplay-programmer, network-programmer]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["UAC_BuffSystem", "ABuffActorBase", "buff replication", "ActivateBuff", "status effect component"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `BuffSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/BuffSystem`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# BuffSystem: integrating UAC_BuffSystem and buff effect actors (C++/Blueprint, authority, network)

The plugin puts the whole runtime in one actor component, `UAC_BuffSystem`, plus one spawned actor per active effect (`ABuffActorBase`). Reading the source shows design decisions a programmer must know before trusting it: durations tick only where a local player controller owns the pawn, state is held in raw `new`/`delete` structs, and replication is done with reliable Server/Multicast/Client RPC pairs instead of replicated properties.

## What the plugin contains (read-only analysis)

- `Source/BuffSystem/Public/AC_BuffSystem.h`: Blueprint API `ActivateBuff(BuffName, Instigator)`, `RemoveBuffByBuffName`, `RemoveBuffByBuffType`, `CheckBuffExistByBuffName`, `CheckBuffExistByBuffType`; delegates `BuffCreated`, `BuffRemoved`, `BuffDurationChanged`, `BuffStackNumberChanged`; properties `BuffDataTable`, `bDebug`.
- RPC pairs (all Reliable): `SR_`/`MCR_` for `SetBuffStackNetwork`, `RemoveBuffNetWork`, `AddNewBuffNetWork`; `CR_ActivateBuff` and `CR_RemoveBuffByIndex` are Client RPCs.
- `InitComponent` re-arms a 0.2 s timer until the owner is a pawn with a `APlayerController`; the component tick (which counts durations) is enabled only when that controller `IsLocalController()`.
- Active effects are `TArray<FS_Buff_TickInformation*>` filled with `new` and freed with `delete`; `FS_Buff_TickInformation::BuffActorRef` is a raw pointer inside a non-UPROPERTY container.
- `Source/BuffSystem/Public/BuffActorBase.h`: BlueprintNativeEvents `BuffEffectActivate`, `BeforeDestroy`, `CheckCustomCondition`, `CalculateStack`, `OnBuffRemoved`, `OnBuffStackNumberChanged`; spawned with `SpawnActorDeferred` (owner = buff owner, instigator = caller).
- Example pawn and mode: `Content/Example/BP_BS_DefaultPawn`, `BP_BS_GameMode`, map `BuffExampleMap`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `BuffSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only (`BuffSystem.uplugin` PlatformAllowList). |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A player pawn or character receives buffs in a prototype built on this plugin.
- A new effect actor (heal tick, spawn projectile, speed change) is implemented.
- Buffs work in standalone but not on a listen/dedicated server, or never expire on AI.

## When not to use

Designing row data (`plugin-buffsystem-buff-table-design`) or shipping code in P.P. (write an own component from scratch instead).

## Workflow

1. Add `UAC_BuffSystem` to the pawn class and assign `BuffDataTable`; keep `bDebug` on in test maps only.
2. Call `ActivateBuff` on the server for gameplay effects; the client RPC `CR_ActivateBuff` then runs the stacking logic on the owning client.
3. Implement effects by subclassing `ABuffActorBase`: put the payload in `BuffEffectActivate`, cleanup in `BeforeDestroy`, custom stacking in `CalculateStack`; never rely on `Tick` for periodic work - the plugin already sets a timer from `TriggerConfig`.
4. Decide where authority lives: duration countdown runs in the local player's component tick, so on a dedicated server the server never counts time; for competitive play move the countdown to the server (see the own recipe) or accept client-authoritative durations in writing.
5. For AI pawns (no PlayerController) the component never enables its tick: give AI an own duration driver or do not use the stock component on AI.
6. Check names: every API takes the buff as `FString` and converts to `FName` for the DataTable; pass row names, not display text.
7. Profile spawn cost: one actor is spawned per active effect; for many units prefer a data-only effect in an own implementation.

## Own recipe (`wlasny_PP`, written from scratch)

Own server-side countdown sketch (illustrative, not plugin code; place it in our own component):

```cpp
// Server-only duration bookkeeping for our own effect component (wlasny_PP).
void UOurEffectClock::TickComponent(float Dt, ELevelTick, FActorComponentTickFunction*)
{
    if (!GetOwner()->HasAuthority()) { return; }
    for (int32 i = Active.Num() - 1; i >= 0; --i)
    {
        FOurActiveEffect& E = Active[i];            // USTRUCT held in a UPROPERTY TArray
        E.Remaining -= Dt;
        if (E.Remaining <= 0.f) { OnExpired.Broadcast(E.RowName); Active.RemoveAtSwap(i); }
    }
}
```

## Verify

- Two-client PIE (listen server): activate a ByDuration buff on client 2 from the server and confirm both machines remove it at the same time (or record the drift).
- Spawn an AI pawn with the component and confirm whether its buff expires; expected with the stock plugin: it does not.

## Gotchas found in the plugin

- Durations tick only on the locally controlled player's machine; on a dedicated server nothing ticks there.
- AI pawns never pass `InitComponent` (no PlayerController), so the timer re-arms every 0.2 s forever and buffs never expire.
- Raw `new`/`delete` bookkeeping and a raw `BuffActorRef` outside UPROPERTY: a destroyed effect actor is not nulled for GC.
- All network calls are Reliable RPCs; many short buffs on many players can saturate the reliable buffer.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
- [Gameplay Timers (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-timers-in-unreal-engine?application_version=5.7)
- [Gameplay Timers (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-timers-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/BuffSystem/` (read-only; never copied into the project)

## Related skills

- `plugin-buffsystem-buff-table-design`
- `plugin-buffsystem-ui-widgets`
- `ue-replication-audit`
- `ue5-cpp-programmer`
- `ue-subsystems`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a pawn uses the BuffSystem plugin component, a BuffActorBase effect is written, or buffs fail in multiplayer or on AI. Do NOT use it for: Designing row data (`plugin-buffsystem-buff-table-design`) or shipping code in P.P. (write an own component from scratch instead).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Confirm the target pawn class, its controller type (player, AI) and the net mode (standalone, listen, dedicated) and write them down.
3. Add `UAC_BuffSystem`, assign `BuffDataTable`, and implement each effect as an `ABuffActorBase` subclass with payload in `BuffEffectActivate` and cleanup in `BeforeDestroy`.
4. Decide and document the duration authority (local client tick in the plugin vs an own server countdown) and the AI strategy (no PlayerController = no countdown).
5. Run the effect on standalone, listen server with 2 clients and, if used, a dedicated server; record activation, stacking and expiry on every machine.
6. Check the log for `Accessed None`/crash risks around `BuffActorRef` after level travel or pawn destruction.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER call `ActivateBuff` only on a client for gameplay-relevant effects; route it through the server.
- NEVER use the stock component on AI pawns without an own duration driver; their buffs never expire.
- NEVER keep pointers to effect actors outside UPROPERTY containers in our own code that wraps this plugin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: UBT build log (exit 0) of the test project on 5.7.4, and PIE logs from standalone plus listen-server 2-client runs showing activation, stack change and expiry per machine, plus the written authority/AI decision.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Net mode matrix (standalone, listen, dedicated) was run and logged
- [ ] Duration authority is a written decision
- [ ] AI pawns have an own countdown or do not use the component
- [ ] Effect payload lives in BuffEffectActivate, cleanup in BeforeDestroy
- [ ] Reliable RPC volume was checked with many short buffs

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `BuffSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only (`BuffSystem.uplugin` PlatformAllowList). |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `UAC_BuffSystem` waits for a PlayerController; the 0.2 s retry loop never ends on AI or spectator pawns.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) BuffSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
- [Gameplay Timers (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-timers-in-unreal-engine?application_version=5.7)
- [Gameplay Timers (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-timers-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
