---
name: ue-aiinp-gameplay-tasks
description: "MUST use when a Gameplay Task is created or run and proven with a CCGS_AIINP GPTASK line. K2_RunGameplayTask / RunGameplayTask live on UGameplayTasksComponent; UGameplayTask is a UObject. Not a GAS skill."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay / AI (official GameplayTasks engine module). Complements `ue-cpp-module-build-system` (may mention the module) and must not be used as a Gameplay Ability skill.

# Gameplay Tasks component and task owner

Gameplay Tasks is an engine module (`Engine/Source/Runtime/GameplayTasks`), present on both pins. It is not a plugin you enable, and it is not the Gameplay Ability System.

Owning types (both pins):

- `UGameplayTask` is declared in `GameplayTask.h` as `class UGameplayTask : public UObject, public IGameplayTaskOwnerInterface`. `InitTask(IGameplayTaskOwnerInterface& InTaskOwner, uint8 InPriority)` and `ReadyForActivation()` live on the task.
- `IGameplayTaskOwnerInterface` is declared in `GameplayTaskOwnerInterface.h`.
- `UGameplayTasksComponent` is declared in `GameplayTasksComponent.h` as `class UGameplayTasksComponent : public UActorComponent, public IGameplayTaskOwnerInterface, public IVisualLoggerDebugSnapshotInterface`.

Running a task — owners and names (do not swap them):

- `UGameplayTasksComponent::K2_RunGameplayTask` (UFUNCTION DisplayName "Run Gameplay Task", ScriptName `RunGameplayTask`) — `static EGameplayTaskRunResult K2_RunGameplayTask(TScriptInterface<IGameplayTaskOwnerInterface> TaskOwner, UGameplayTask* Task, uint8 Priority, ...)`.
- `UGameplayTasksComponent::RunGameplayTask(IGameplayTaskOwnerInterface& TaskOwner, UGameplayTask& Task, uint8 Priority, FGameplayResourceSet AdditionalRequiredResources, FGameplayResourceSet AdditionalClaimedResources)` is the C++ entry.
- `AddTaskReadyForActivation(UGameplayTask& NewTask)` also lives on the component.

Built-in task subclasses (both pins, still `UGameplayTask`): `UGameplayTask_ClaimResource`, `UGameplayTask_SpawnActor`, `UGameplayTask_TimeLimitedExecution`, `UGameplayTask_WaitDelay`. Do not invent a `UGameplayAbility` owner for these.

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP GPTASK pin=<5.7.4|5.8.4> owner=<UGameplayTasksComponent|IGameplayTaskOwnerInterface> task=<class> ran=<0|1>`

FAIL if the line is missing, if `K2_RunGameplayTask` / `RunGameplayTask` was attached to `UGameplayTask` or to a GAS class, if `ReadyForActivation` was attached to the component, or if `ran` is 0 when a run was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run gameplay task <TASK_CLASS> via UGameplayTasksComponent::RunGameplayTask or K2_RunGameplayTask (owner is IGameplayTaskOwnerInterface). Call InitTask / ReadyForActivation on UGameplayTask, not on the component. Built-in subclasses include UGameplayTask_WaitDelay and UGameplayTask_ClaimResource. This is not a GAS ability. Emit CCGS_AIINP GPTASK and FAIL if RunGameplayTask is attached to UGameplayTask.`
2. `Leave Gameplay Ability activation to GAS specialists (do not use them as this skill's owner). Leave module-build notes to ue-cpp-module-build-system.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an official Gameplay Task must be created or run and emit `CCGS_AIINP GPTASK`. Do NOT use it for: Gameplay Abilities (GAS specialists), or generic module-build notes (`ue-cpp-module-build-system`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the task class, the owner, and the priority or resources if required.
3. Confirm on this pin that `RunGameplayTask` / `K2_RunGameplayTask` live on `UGameplayTasksComponent`, that `InitTask` / `ReadyForActivation` live on `UGameplayTask`, and that this is not a GAS ability.
4. After a lock and "May I write this to [paths]?", add or run only approved tasks. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP GPTASK`. FAIL if a run API was mis-owned or `ran` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER attach `K2_RunGameplayTask` or `RunGameplayTask` to `UGameplayTask`; those static/C++ entry points are on `UGameplayTasksComponent`.
- NEVER attach `ReadyForActivation` or `InitTask` to `UGameplayTasksComponent`; they are on `UGameplayTask`.
- NEVER use this skill as a Gameplay Ability / GAS procedure.

### 4. Definition of Done (evidence required)

- Required evidence: the task class, the owner, the run API used, and a `CCGS_AIINP GPTASK pin=... owner=... task=... ran=<0|1>` line.
- FAIL if the line is missing, a run or activation API was mis-owned, a GAS class was used as this proof, or `ran` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `UGameplayTask` parent includes `IGameplayTaskOwnerInterface`
- [ ] Run APIs cited on `UGameplayTasksComponent`
- [ ] `InitTask` / `ReadyForActivation` cited on `UGameplayTask`
- [ ] GAS ability types were not used as this proof

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Module `GameplayTasks` and the types/methods above are present. A live task was not run in this staging pass. |
| 5.8.4 | The same module, types and methods are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: Blueprint DisplayName "Run Gameplay Task" maps to `K2_RunGameplayTask` on `UGameplayTasksComponent`, not to a function on `UGameplayTask`.
- 5.7.4 and 5.8.4: `UGameplayTasksComponent` is an `UActorComponent`, not an `AActor`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Source/Runtime/GameplayTasks/Classes/GameplayTask.h`
- `Engine/Source/Runtime/GameplayTasks/Classes/GameplayTasksComponent.h`
- `Engine/Source/Runtime/GameplayTasks/Classes/GameplayTaskOwnerInterface.h`
<!-- skill-contract:end -->
