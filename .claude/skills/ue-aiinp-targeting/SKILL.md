---
name: ue-aiinp-targeting
description: "MUST use when the Gameplay Targeting System is run and proven with a CCGS_AIINP TARGET line. ExecuteTargetingRequest lives on UTargetingSubsystem (game instance subsystem), not UTargetingPreset. Beta. Not GAS."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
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

Do not invent `UTargetingPreset::ExecuteTargetingRequest`. Do not attach this API to `UAbilitySystemComponent` or treat this skill as a GAS/Gameplay Ability procedure.

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP TARGET pin=<5.7.4|5.8.4> preset=<path> subsystem=UTargetingSubsystem beta=1 ran=<0|1>`

FAIL if the line is missing, if `ExecuteTargetingRequest` was attached to `UTargetingPreset` or to a GAS class, if the plugin was called absent or Experimental (it is Beta), if `beta` is not 1, or if `ran` is 0 when a request was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run targeting preset <PRESET> via UTargetingSubsystem::Get(World) and ExecuteTargetingRequest (source context + completion delegate). UTargetingPreset is a UDataAsset, not the request owner. The plugin TargetingSystem is Beta (Experimental folder, but IsBetaVersion true), EnabledByDefault false. This is not a GAS ability skill. Emit CCGS_AIINP TARGET with beta=1 and FAIL if ExecuteTargetingRequest is attached to the preset.`
2. `Leave AI Perception, EQS and navmesh to ue-cpp-ai-navigation / ue-behavior-trees. Do not use ue-gas-specialist as owner or as this proof.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the official Gameplay Targeting System must be run and emit `CCGS_AIINP TARGET`. Do NOT use it for: AI Perception or EQS (`ue-cpp-ai-navigation` / `ue-behavior-trees`), or Gameplay Ability targeting (GAS specialists).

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
- NEVER use this skill as a Gameplay Ability / GAS targeting procedure.

### 4. Definition of Done (evidence required)

- Required evidence: the preset path, the subsystem `Get`/`ExecuteTargetingRequest` call, and a `CCGS_AIINP TARGET pin=... preset=... subsystem=UTargetingSubsystem beta=1 ran=<0|1>` line.
- FAIL if the line is missing, the request was mis-owned, the plugin was called Experimental or absent, `beta` is not 1, or `ran` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin described as Beta, not Experimental and not absent
- [ ] Subsystem parent is `UGameInstanceSubsystem`
- [ ] `ExecuteTargetingRequest` owner is `UTargetingSubsystem`
- [ ] GAS ability APIs were not used as this proof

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
<!-- skill-contract:end -->
