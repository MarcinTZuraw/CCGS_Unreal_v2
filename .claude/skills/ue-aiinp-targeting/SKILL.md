---
name: ue-aiinp-targeting
description: "MUST use when the Gameplay Targeting System is run and proven with a CCGS_AIINP TARGET line. Requests run on UTargetingSubsystem, not UTargetingPreset; inside a GAS ability use the plugin's UAbilityTask_PerformTargeting. Beta."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay / AI (official TargetingSystem plugin, Beta). Complements `ue-behavior-trees` / `ue-cpp-ai-navigation` (perception, EQS and pathfinding — different APIs) and must not be used as a Gameplay Ability skill.

# Gameplay Targeting System (Beta)

Plugin `TargetingSystem` lives at `Engine/Plugins/Experimental/GameplayTargetingSystem/TargetingSystem.uplugin` on both pins: `IsBetaVersion: true`, `EnabledByDefault: false`. The folder name is Experimental but the descriptor is Beta, not `IsExperimentalVersion: true`. Describe it as Beta (present-but-limited, opt-in), not as Experimental and not as absent.

Owning types (both pins):

- `UTargetingSubsystem` is declared in `TargetingSubsystem.h` as `class UTargetingSubsystem : public UGameInstanceSubsystem, public FTickableGameObject, public FSelfRegisteringExec`. Access is `UTargetingSubsystem::Get(const UWorld* World)`.
- `UTargetingPreset` is declared in `TargetingPreset.h` as `class UTargetingPreset : public UDataAsset`.
- `UTargetingTask` is declared in `Tasks/TargetingTask.h` as `class UTargetingTask : public UObject` (Abstract).

Request execution lives on the **subsystem**, not on the preset:

- `UTargetingSubsystem::ExecuteTargetingRequest(const UTargetingPreset* TargetingPreset, const FTargetingSourceContext& InSourceContext, FTargetingRequestDynamicDelegate CompletionDynamicDelegate)`

Do not invent `UTargetingPreset::ExecuteTargetingRequest`. Do not attach this API to `UAbilitySystemComponent`.

The plugin depends on `GameplayAbilities` (descriptor `Plugins` list and `Source/GameplayTargetingSystem/TargetingSystem.Build.cs`, both pins), so enabling it also enables GAS. Inside a GAS ability the plugin's own bridge is `UAbilityTask_PerformTargeting` (`AbilityTasks/AbilityTask_PerformTargeting.h`). GAS also has its own, separate target-actor path (`AGameplayAbilityTargetActor`, `Abilities/GameplayAbilityTargetActor.h`); pick one path per ability and do not mix them in one request.

## Execution pack (re-checked 2026-11-28, identical on both pins)

**C++** (Build.cs: `"TargetingSystem"` is the module name in the descriptor; add `"GameplayAbilities"` only for the ability task):

- Immediate: `UTargetingSubsystem::Get(World)`, then `MakeTargetRequestHandle(Preset, SourceContext)` and `ExecuteTargetingRequestWithHandle(Handle, CompletionDelegate)`; read results with `GetTargetingResultsActors(Handle, OutActors)`.
- Async (time-sliced, `ts.UseAsyncTargetingTimeSlicing`, `ts.MaxAsyncTickTime`): `StartAsyncTargetingRequestWithHandle`; cancel with `RemoveAsyncTargetingRequestWithHandle`. Results arrive on the completion delegate, never in the same frame.
- Custom stages: subclass `UTargetingTask` or the simple Blueprint-friendly bases `USimpleTargetingSelectionTask` (`SelectTargets`, `AddTargetActor`, `AddHitResult`), `USimpleTargetingFilterTask` (`BP_ShouldFilterTarget`), `USimpleTargetingSortTask` (`BP_GetScoreForTarget`).

**Built-in tasks** (data, no code): selection `UTargetingSelectionTask_AOE`, `UTargetingSelectionTask_Trace`, `UTargetingSelectionTask_SourceActor`; filter `UTargetingFilterTask_ActorClass`, `UTargetingFilterTask_BasicFilterTemplate`; sort `UTargetingFilterTask_SortByDistance`, `UTargetingSortTask_Base`. A `UTargetingPreset` (`UDataAsset`) holds the ordered task set; one preset per targeting rule (melee cone, lock-on, AOE, interaction pick).

**Blueprint:** `UAsyncAction_PerformTargeting::PerformTargetingRequest(SourceActor, Preset, bUseAsyncTargeting)` with the `Targeted` event; `PerformFilteringRequest` re-filters a given actor list. Subsystem calls `ExecuteTargetingRequest`, `StartAsyncTargetingRequest`, `GetTargetingResultsActors` are `BlueprintCallable`.

**GAS bridge:** `UAbilityTask_PerformTargeting::PerformTargetingRequest(OwningAbility, Preset, bAllowAsync)` / `PerformFilteringRequest`, event `OnTargetReady(FTargetingRequestHandle)`. Where the request runs (server only or also on the predicting client) follows the ability's net execution policy; decide it with `ue-gas-ability-tasks` and `ue-replication-specialist`, and record it in the proof.

**Debug:** `ts.debug.EnableTargetingDebugging`, `ts.debug.PrintTargetingDebugToLog`, `ts.debug.TotalDebugRecentRequestsTracked`, `ts.AOE.EnableComplexTracingAOE`. Development builds only.

**Python:** not applicable as a runtime path. With `PythonScriptPlugin` enabled in the project (allowlisted, `Q-ARCHITECTURE-002`), an editor script may list `unreal.TargetingPreset` assets and their task classes for review through `python tools/ue_run.py python --script <file>`.

**Test:** the plugin ships no automation tests (none in either tree). The project functional test spawns a source and known targets, runs each preset immediate and async, and prints the `CCGS_AIINP TARGET` line with the result count compared against the written expectation.

**Genre profiles:** `fps` (aim assist candidates: trace + sort by distance), `tpp_action` and `fighting` (melee cone, lock-on), `moba` and `rpg` (AOE ability targets through the GAS bridge), `stealth` (takedown candidate pick feeding `ue-motion-contextual-anim`), `strategy` (selection box filter by actor class).

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP TARGET pin=<5.7.4|5.8.4> preset=<path> subsystem=UTargetingSubsystem beta=1 ran=<0|1>`

FAIL if the line is missing, if `ExecuteTargetingRequest` was attached to `UTargetingPreset` or to a GAS class, if the plugin was called absent or Experimental (it is Beta), if `beta` is not 1, or if `ran` is 0 when a request was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run targeting preset <PRESET> via UTargetingSubsystem::Get(World) and ExecuteTargetingRequest (source context + completion delegate). UTargetingPreset is a UDataAsset, not the request owner. The plugin TargetingSystem is Beta (Experimental folder, but IsBetaVersion true), EnabledByDefault false. This is not a GAS ability skill. Emit CCGS_AIINP TARGET with beta=1 and FAIL if ExecuteTargetingRequest is attached to the preset.`
2. `Leave AI Perception, EQS and navmesh to ue-cpp-ai-navigation / ue-behavior-trees. Inside a GAS ability use UAbilityTask_PerformTargeting from this plugin; do not mix it with AGameplayAbilityTargetActor in one ability.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the official Gameplay Targeting System must be run and emit `CCGS_AIINP TARGET`. Do NOT use it for: AI Perception or EQS (`ue-cpp-ai-navigation` / `ue-behavior-trees`), or the separate GAS target-actor path `AGameplayAbilityTargetActor` (`ue-gas-ability-tasks`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `UTargetingPreset` asset and the source context.
3. Confirm on this pin that the plugin is Beta (Experimental folder does not override the descriptor), that `UTargetingSubsystem` is a `UGameInstanceSubsystem`, and that `ExecuteTargetingRequest` lives on the subsystem.
4. After a lock and "May I write this to [paths]?", enable the plugin only with sign-off. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP TARGET`. FAIL if the request was attached to the preset or to a GAS class, or if `ran` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER attach `ExecuteTargetingRequest` to `UTargetingPreset`; the owner is `UTargetingSubsystem`.
- NEVER describe this plugin as Experimental or absent; the descriptor is Beta and the plugin is present.
- NEVER mix `UAbilityTask_PerformTargeting` and `AGameplayAbilityTargetActor` in one ability, and NEVER read async results in the frame the request started.

### 4. Definition of Done (evidence required)

- Required evidence: the preset path, the subsystem `Get`/`ExecuteTargetingRequest` call, and a `CCGS_AIINP TARGET pin=... preset=... subsystem=UTargetingSubsystem beta=1 ran=<0|1>` line.
- FAIL if the line is missing, the request was mis-owned, the plugin was called Experimental or absent, `beta` is not 1, or `ran` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin described as Beta, not Experimental and not absent
- [ ] Subsystem parent is `UGameInstanceSubsystem`
- [ ] `ExecuteTargetingRequest` owner is `UTargetingSubsystem`
- [ ] Inside GAS abilities the request runs through `UAbilityTask_PerformTargeting`
- [ ] One preset per targeting rule, built from the shipped selection/filter/sort tasks
- [ ] Async requests consume results only in the completion delegate

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `TargetingSystem` is present and Beta, off by default. `UTargetingSubsystem`, `UTargetingPreset` and `UTargetingTask` are present. A live request was not executed in this staging pass. |
| 5.8.4 | The same plugin status and types are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the plugin folder is `Experimental/GameplayTargetingSystem` but `IsBetaVersion` is true; do not call it Experimental.
- 5.7.4 and 5.8.4: `Get(const UWorld*)` is on `UTargetingSubsystem`, not on `UTargetingPreset`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Plugins/Experimental/GameplayTargetingSystem/TargetingSystem.uplugin`
- `Engine/Plugins/Experimental/GameplayTargetingSystem/Source/GameplayTargetingSystem/Public/TargetingSystem/TargetingSubsystem.h`
- `Engine/Plugins/Experimental/GameplayTargetingSystem/Source/GameplayTargetingSystem/Public/TargetingSystem/TargetingPreset.h`
- `Engine/Plugins/Experimental/GameplayTargetingSystem/Source/GameplayTargetingSystem/Public/Tasks/TargetingTask.h`
- `Engine/Plugins/Experimental/GameplayTargetingSystem/Source/GameplayTargetingSystem/Public/AbilityTasks/AbilityTask_PerformTargeting.h`, `Public/Async/AsyncAction_PerformTargeting.h`, `Public/Tasks/TargetingSelectionTask_*.h`, `TargetingFilterTask_*.h`, `TargetingSortTask_Base.h` (re-checked 2026-11-28)
<!-- skill-contract:end -->
