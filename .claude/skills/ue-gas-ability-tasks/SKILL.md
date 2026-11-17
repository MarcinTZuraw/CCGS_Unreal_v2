---
name: ue-gas-ability-tasks
description: "MUST use when a Gameplay Ability waits asynchronously through UAbilityTask_* (PlayMontageAndWait, WaitGameplayEvent, WaitTargetData, WaitInputPress, WaitNetSync) or a custom UAbilityTask is written. GAS setup: ue-gas-setup."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-gas-specialist, gameplay-programmer, network-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
license: "wlasny_PP"
source: "CCGS original written from identifier checks in the GameplayAbilities plugin of the installed 5.7.4 and 5.8.4 engines (2026-11-17); no Epic code or documentation text copied"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in `Engine/Plugins/Runtime/GameplayAbilities` of the installed 5.7.4 and 5.8.4 engines. The plugin is Epic's and covered by the engine licence; no Epic code or documentation text is copied here.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** asynchronous steps inside a Gameplay Ability. ASC, attributes, effects, granting and cues stay in `ue-gas-setup`.

# Ability Tasks (asynchronous steps inside a Gameplay Ability)

An Ability Task is a small object owned by a running ability that waits for something (a montage, an event, a target, input, a timer, a network sync) and then fires a Blueprint-assignable delegate. All engine tasks are `UAbilityTask_*` classes in `GameplayAbilities/Public/Abilities/Tasks/` and derive from `UAbilityTask` (which itself derives from the GameplayTasks module's `UGameplayTask`). The GameplayTasks module has its own four `UGameplayTask_*` classes (`ClaimResource`, `SpawnActor`, `TimeLimitedExecution`, `WaitDelay`); they are not ability tasks and are not used from an ability graph. Names such as `UGameplayTask_WaitGameplayEvent`, `UGameplayTask_ApplyGEToActor`, `UGameplayTask_Parallel` do not exist on either pin.

The 40 task headers are identical on 5.7.4 and 5.8.4 except `AbilityTask_PlayMontageAndWait.h`: 5.8.4 removed the deprecated `OnMontageInterrupted()` callback (deprecated since 5.3; use `OnGameplayAbilityCancelled`).

## Task catalogue (checked on both pins)

| Need | Task class | Factory (Blueprint node) | Output delegates |
|---|---|---|---|
| Play a montage and react to its end | `UAbilityTask_PlayMontageAndWait` | `CreatePlayMontageAndWaitProxy` ("PlayMontageAndWait"): montage, rate, start section, `bStopWhenAbilityEnds`, root-motion scale, start time, `bAllowInterruptAfterBlendOut` | `OnCompleted`, `OnBlendedIn`, `OnBlendOut`, `OnInterrupted`, `OnCancelled` |
| Wait for a gameplay event tag | `UAbilityTask_WaitGameplayEvent` | `WaitGameplayEvent`: event tag, optional external target, only-once, exact match | `EventReceived(FGameplayEventData)` |
| Get targets from a targeting actor | `UAbilityTask_WaitTargetData` | `WaitTargetData` / `WaitTargetDataUsingActor` with `EGameplayTargetingConfirmation` | `ValidData`, `Cancelled` |
| Wait a fixed time | `UAbilityTask_WaitDelay` | `WaitDelay(Time)` | `OnFinish` |
| Wait for the bound input | `UAbilityTask_WaitInputPress` / `UAbilityTask_WaitInputRelease` | `WaitInputPress(bTestAlreadyPressed)` | `OnPress(TimeWaited)` |
| Tag added or removed | `UAbilityTask_WaitGameplayTagAdded` / `...Removed` (header `AbilityTask_WaitGameplayTag.h`) | `WaitGameplayTagAdd` / `WaitGameplayTagRemove` | `Added` / `Removed` |
| Effect applied to self or target | `UAbilityTask_WaitGameplayEffectApplied_Self` / `_Target` | `WaitGameplayEffectAppliedToSelf` (+ `_Query` variant) | `OnApplied` |
| Client and server meet before continuing | `UAbilityTask_NetworkSyncPoint` | `WaitNetSync(EAbilityTaskNetSyncType)` | `OnSync` |
| Others | `WaitAttributeChange*`, `WaitGameplayEffectRemoved`, `WaitGameplayEffectStackChange`, `WaitGameplayTagCountChanged`, `WaitGameplayTagQuery`, `WaitConfirmCancel`, `WaitOverlap`, `WaitMovementModeChange`, `WaitVelocityChange`, `Repeat`, `SpawnActor`, `MoveToLocation`, `ApplyRootMotion*` | see the header of the same name | see the header |

## Rules that decide whether a task works

- Create tasks only through their static factory (C++: `UAbilityTask::NewAbilityTask<T>(Ability, InstanceName)` inside your own factory; `NewTask` is blocked by a `static_assert`), bind the delegates, then call `ReadyForActivation()`. A task that is never activated never fires.
- A task lives only while its ability is active. `EndAbility` (or cancel) ends every task it owns; a delegate that arrives later is dropped. Always end the ability from every task outcome, including `OnCancelled`/`OnInterrupted`/`Cancelled`.
- Before broadcasting from a custom task call `ShouldBroadcastAbilityTaskDelegates()`; it is false once the ability has ended. In `OnDestroy` unregister every callback and call `Super::OnDestroy`.
- Montages inside an ability go through `PlayMontageAndWait`, not `UAnimInstance::Montage_Play` from `ActivateAbility`: the task ties the montage to the ability's prediction key and stops it with the ability.
- `WaitInputPress` / `WaitInputRelease` listen for the ASC's replicated `InputPressed`/`InputReleased` event of the ability spec. With Enhanced Input the handler must forward the press to the ASC (`AbilityLocalInputPressed(InputID)` / `AbilityLocalInputReleased(InputID)`, see `ue-enhanced-input`), otherwise these tasks never fire.
- `WaitTargetData` and `WaitNetSync` involve a client-to-server round trip; under `LocalPredicted` the server waits for the client's data. Test them with packet lag (`ue-replication-audit`).
- There is a global cap on live tasks: CVar `AbilitySystem.AbilityTask.MaxCount` (default 1000, `AbilityTask.cpp`, both pins). Hitting it means tasks leak (abilities that never end); diagnose with `AbilitySystem.AbilityTask.Debug.RecordingEnabled` and `AbilitySystem.AbilityTask.Debug.PrintCounts` before raising the cap.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| 40 `AbilityTask_*.h` headers, `UAbilityTask`, `NewAbilityTask`, `ReadyForActivation`, `ShouldBroadcastAbilityTaskDelegates` | available | available |
| `CreatePlayMontageAndWaitProxy` and its five delegates | available | available |
| `UAbilityTask_PlayMontageAndWait::OnMontageInterrupted()` | deprecated (5.3) | removed |
| CVar `AbilitySystem.AbilityTask.MaxCount` | available | available |
| `UGameplayTask_WaitGameplayEvent`, `UGameplayTask_ApplyGEToActor`, `UGameplayTask_Parallel` | absent | absent |

## Related skills

- `ue-gas-setup`
- `ue-enhanced-input`
- `ue-replication-audit`
- `plugin-gas-ability-task-registry` (third-party tasks from the GASAbilityTaskRegistry plugin)

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Gameplay Ability needs an asynchronous step (montage, gameplay event, targeting, input, delay, network sync, tag or effect wait) through an engine `UAbilityTask_*`, or when a custom `UAbilityTask` subclass is written or reviewed. Do NOT use it for: ASC placement, attributes, effects, granting or cues (`ue-gas-setup`); input asset setup (`ue-enhanced-input`); the third-party GASAbilityTaskRegistry tasks (`plugin-gas-ability-task-registry`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the task plan for the ability: each asynchronous step, the `UAbilityTask_*` class chosen from the catalogue (open its header on the active pin), and which delegate leads to `EndAbility` or `CancelAbility`.
3. Check the ability's `NetExecutionPolicy` and `InstancingPolicy`; for `WaitTargetData`, `WaitNetSync` and input tasks write down which side waits for which.
4. For a custom task: factory with `NewAbilityTask<T>`, delegates as `BlueprintAssignable`, `Activate()` override, `ShouldBroadcastAbilityTaskDelegates()` before each broadcast, cleanup in `OnDestroy` with `Super::OnDestroy`.
5. For input tasks with Enhanced Input, confirm the handler forwards press and release to the ASC (`AbilityLocalInputPressed` / `AbilityLocalInputReleased`).
6. Build and run the ability on a listen server with one client and on a dedicated server with two clients (packet lag on); confirm that every outcome ends the ability and that `AbilitySystem.AbilityTask.Debug.PrintCounts` does not grow across repeated activations.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the header under `Engine/Plugins/Runtime/GameplayAbilities` of the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use a `UGameplayTask_*` name as an ability task or invent task classes (`UGameplayTask_WaitGameplayEvent`, `UGameplayTask_ApplyGEToActor`, `UGameplayTask_Parallel` do not exist).
- NEVER play an ability montage with `Montage_Play` from `ActivateAbility`; use `PlayMontageAndWait`.
- NEVER bind or override `OnMontageInterrupted()` of the montage task: it is deprecated on 5.7.4 and removed on 5.8.4.
- NEVER leave a task outcome without `EndAbility` or `CancelAbility`, and NEVER raise `AbilitySystem.AbilityTask.MaxCount` to hide leaking tasks.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the task plan (step, class, delegate to end), the UBT build log with exit code 0 on the active pin, a PIE or `-game` log of the multiplayer run showing each outcome reached and the ability ending, and the `AbilitySystem.AbilityTask.Debug.PrintCounts` output before and after ten activations.
- FAIL if any outcome leaves the ability active, if the live task count grows across activations, if an invented `UGameplayTask_*` name or `OnMontageInterrupted()` is used, or if an input task never fires because input is not forwarded to the ASC.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every asynchronous step uses a task class whose header exists on the active pin
- [ ] Every delegate path ends or cancels the ability
- [ ] Montages run through `PlayMontageAndWait` and stop with the ability
- [ ] Input tasks receive input forwarded to the ASC
- [ ] Custom tasks check `ShouldBroadcastAbilityTaskDelegates()` and clean up in `OnDestroy`
- [ ] Live task count is stable across repeated activations on client and server

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `GameplayAbilities` (Epic plugin, off by default) ships the 40 `UAbilityTask_*` headers listed above; `OnMontageInterrupted()` still exists but is deprecated. Identifier check only; no live ability was run in this pass. |
| 5.8.4 | Same 40 headers and factories; `OnMontageInterrupted()` is removed from the montage task. Identifier check only; no live ability was run in this pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: code that still binds `OnMontageInterrupted()` compiles with a deprecation warning and then breaks on the 5.8.4 upgrade; move to `OnGameplayAbilityCancelled` now.
- 5.8.4: `OnMontageInterrupted()` is gone, so older custom subclasses of the montage task fail to compile; effect handles created with `FActiveGameplayEffectHandle(int32)` inside custom tasks warn (deprecated in 5.8, see `ue-gas-setup`).
- Both pins: broadcasting after the ability ended without `ShouldBroadcastAbilityTaskDelegates()` triggers the `AbilitySystem.AbilityTaskWarnIfBroadcastSuppress` warning path and the delegate is ignored.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the installed 5.7.4 and 5.8.4 engines on 2026-11-17.
- `Engine/Plugins/Runtime/GameplayAbilities/Source/GameplayAbilities/Public/Abilities/Tasks/AbilityTask.h` and the `AbilityTask_*.h` headers; `Private/Abilities/Tasks/AbilityTask.cpp` (task CVars).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-tasks-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-tasks-in-unreal-engine?application_version=5.8
<!-- skill-contract:end -->
