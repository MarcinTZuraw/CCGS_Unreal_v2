---
name: plugin-gas-ability-task-registry
description: "Use GASAbilityTaskRegistry tasks in abilities: SetInputLockState (counted ignore-input), InstantMoveToLocation (sweep, OnFail), MoveInDirectionTask/MoveRandomlyTask (local AddMovementInput), OnTickEvent. Use when an ability needs these tasks."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-gas-specialist, gameplay-programmer, network-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin GASAbilityTaskRegistry (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [GASAbilityTaskRegistry]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [gameplay-programmer, network-programmer]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["AbilityTask", "UAbilityTask_InputLock", "InstantMoveToLocation", "MoveInDirection", "OnTickEvent", "GAS tasks"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `GASAbilityTaskRegistry`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/GASAbilityTaskRegistry`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# GASAbilityTaskRegistry: using its five ready AbilityTasks safely (input lock, teleport, scripted move, tick)

The plugin adds five AbilityTasks on top of GameplayAbilities. They save boilerplate, but each has a behaviour that matters in multiplayer or when several abilities overlap: the input lock uses the controller's counted ignore flags, the movement tasks only work where the pawn is locally controlled, and two tasks end without a completion event. Generic GAS setup lives in `ue-gas-setup`.

## What the plugin contains (read-only analysis)

- `Public/AbilityTask_InputLock.h`: `SetInputLockState(OwningAbility, bShouldLock, EInputLockType LockType = Timed|Permanent, Duration, bLockMove, bLockLook)`, event `OnInputLockStateChanged`; `Private/AbilityTask_InputLock.cpp` calls `PC->SetIgnoreMoveInput(bLockMove)` and `SetIgnoreLookInput(bLockLook)` - also with false, which decrements the engine counter; unlock calls them with false for the flags given; Duration <= 0 unlocks immediately.
- `AbilityTask_InstantMoveToLocation.h`: `InstantMoveToLocation(OwningAbility, TargetLocation, TargetRotation, bSweep, bStopAtCollision, bSetRotation)`, events `OnInstantMoveCompleted(NewLocation)`, `OnFail`; uses `SetActorLocation(..., ETeleportType::TeleportPhysics)`; `DestinationLocation`/`DestinationRotation` replicate.
- `AbilityTask_MoveInDirection.h`: `MoveInDirectionTask(OwningAbility, TaskInstanceName, Direction, Interval, Duration)` - timer calls `ACharacter::AddMovementInput`; ends via `OnDestroy` with no event.
- `AbilityTask_MoveRandomly.h`: `MoveRandomlyTask(OwningAbility, TaskInstanceName, DirectionChangeInterval, TotalDuration)`, fixed 0.015 s timer, `FMath::VRand()` 3D direction, event `OnMoveRandomlyEnd`.
- `AbilityTask_OnTickEvent.h`: `OnTickEvent(OwningAbility, TaskInstanceName)` with `TickEventReceived(DeltaTime)` (`bTickingTask`). No LICENSE file ships with the plugin despite the "open-source" description.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `GASAbilityTaskRegistry` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Depends on GameplayAbilities, GameplayTags, GameplayTasks. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- An ability needs an input lock, a short teleport, a scripted move or a per-tick callback.
- Overlapping abilities leave input locked or unlocked unexpectedly.

## When not to use

Engine tasks that already cover the need (`UAbilityTask_ApplyRootMotion*`, `WaitDelay`, `MoveToLocation`), GAS setup (`ue-gas-setup`).

## Workflow

1. Check the engine task list first; prefer engine root-motion tasks for predicted movement and keep these tasks for local or cosmetic moves.
2. Input lock: always pair a Permanent lock with an explicit unlock task using the same move/look flags; never pass `bLockMove=false` or `bLockLook=false` to a lock expecting "leave alone" - it decrements another ability's lock.
3. Movement tasks (`MoveInDirectionTask`, `MoveRandomlyTask`): run the ability with Local Predicted or Local Only net execution; `AddMovementInput` on a server-only ability does nothing for a remote client's pawn.
4. For `MoveInDirectionTask` end the ability yourself after Duration (the task has no completion event); for `MoveRandomlyTask` bind `OnMoveRandomlyEnd`.
5. Teleport: use `bSweep` with `bStopAtCollision` for player abilities and handle `OnFail`; on a server-authoritative character confirm the client correction log stays clean.
6. OnTickEvent: keep work small and end the task on ability end; it ticks every frame for every active instance.
7. Test two overlapping abilities that both lock input, ending in both orders, and a client-run movement ability on a dedicated server.

## Verify

- Overlapping-lock test: after both abilities end, `IsMoveInputIgnored()` and `IsLookInputIgnored()` are false in both end orders.
- Dedicated-server log shows client-run movement tasks moving the pawn without correction spam.

## Gotchas found in the plugin

- `SetIgnoreMoveInput(false)` is a decrement, not a "no change".
- MoveRandomly uses a 3D random vector, so walking speed varies with the Z part.
- MoveInDirection silently stops with no event.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Gameplay Ability Tasks (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-tasks-in-unreal-engine?application_version=5.7)
- [Gameplay Ability Tasks (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-tasks-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/GASAbilityTaskRegistry/` (read-only; never copied into the project)

## Related skills

- `ue-gas-setup`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an ability uses one of the GASAbilityTaskRegistry tasks. Do NOT use it for: Engine tasks that already cover the need (`UAbilityTask_ApplyRootMotion*`, `WaitDelay`, `MoveToLocation`), GAS setup (`ue-gas-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Prefer engine tasks where they exist.
3. Pair every lock with an unlock using the same flags.
4. Run movement tasks locally predicted and end MoveInDirection manually.
5. Handle teleport OnFail and check corrections.
6. Test overlapping locks and client movement on a dedicated server.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER use a Permanent input lock without a guaranteed unlock path (including ability cancel).
- NEVER run the movement tasks from server-only abilities for remote players.
- NEVER copy these tasks into a product without clearing the missing licence; write own tasks for P.P.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the overlapping-lock test log with both end orders, the dedicated-server movement log, and the teleport OnFail test.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Engine tasks considered first
- [ ] Locks paired with unlocks
- [ ] Movement abilities locally predicted
- [ ] MoveInDirection ended manually
- [ ] Overlapping-lock test passed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `GASAbilityTaskRegistry` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Depends on GameplayAbilities, GameplayTags, GameplayTasks. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the GameplayAbilities plugin must be enabled in the project before this module loads.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) GASAbilityTaskRegistry tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Gameplay Ability Tasks (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-tasks-in-unreal-engine?application_version=5.7)
- [Gameplay Ability Tasks (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-tasks-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
