---
name: ue-aiinp-anim-budget
description: "MUST use when Animation Budget Allocator registration is proven with a CCGS_AIINP ANIMBUDGET line: IAnimationBudgetAllocator::Get(UWorld*), USkeletalMeshComponentBudgeted; quote UpdateComponentTickPrerequsites as spelled in source."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance / animation runtime (official AnimationBudgetAllocator plugin). Complements `ue-aiinp-significance` (object significance, a different plugin) and `ue-aiinp-anim-sharing` (shared poses, not tick budgets).

# Animation Budget Allocator

Plugin `AnimationBudgetAllocator` (`Engine/Plugins/Runtime/AnimationBudgetAllocator/AnimationBudgetAllocator.uplugin`) is present on both pins: not Beta, not Experimental, `EnabledByDefault: false`. Production opt-in, not absent.

Owning types (both pins):

- `IAnimationBudgetAllocator` is declared in `IAnimationBudgetAllocator.h`. Access is `static IAnimationBudgetAllocator* Get(UWorld* InWorld)`. The concrete `FAnimationBudgetAllocator` lives under **Private** — quote the interface, not the private implementation class, as the public API.
- `USkeletalMeshComponentBudgeted` is declared in `SkeletalMeshComponentBudgeted.h` as `class USkeletalMeshComponentBudgeted : public USkeletalMeshComponent`. Registration takes this type, not a bare `USkeletalMeshComponent`.

Interface methods (exact names):

- `RegisterComponent(USkeletalMeshComponentBudgeted* InComponent)`
- `UnregisterComponent` / `UnregisterAllComponents`
- `SetComponentSignificance(USkeletalMeshComponentBudgeted* Component, float Significance, ...)`
- `SetComponentTickEnabled` / `IsComponentTickEnabled`
- `UpdateComponentTickPrerequsites(USkeletalMeshComponentBudgeted* InComponent)` — this is the **official spelling** (Prerequsites, not Prerequisites). Quote it as registered; do not "correct" the name and do not call the official token absent.

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP ANIMBUDGET pin=<5.7.4|5.8.4> iface=IAnimationBudgetAllocator component=<path|-> registered=<0|1>`

FAIL if the line is missing, if `RegisterComponent` was attached to `USkeletalMeshComponent` or to `FAnimationBudgetAllocator` as the required public type, if `UpdateComponentTickPrerequsites` was "fixed" or called absent, or if `registered` is 0 when registration was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable plugin AnimationBudgetAllocator (production, EnabledByDefault false) and register USkeletalMeshComponentBudgeted <COMPONENT> via IAnimationBudgetAllocator::Get(World)->RegisterComponent. Do not require Private FAnimationBudgetAllocator. Quote UpdateComponentTickPrerequsites with that official spelling. Emit CCGS_AIINP ANIMBUDGET and FAIL if a bare USkeletalMeshComponent is used.`
2. `Leave USignificanceManager::RegisterObject to ue-aiinp-significance. Leave UAnimationSharingManager to ue-aiinp-anim-sharing.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Animation Budget Allocator registration must be proven with `CCGS_AIINP ANIMBUDGET`. Do NOT use it for: Significance Manager (`ue-aiinp-significance`), or Animation Sharing (`ue-aiinp-anim-sharing`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the budgeted skeletal-mesh components and any significance values.
3. Confirm on this pin that `IAnimationBudgetAllocator::Get(UWorld*)` is the accessor, that components are `USkeletalMeshComponentBudgeted`, and that `UpdateComponentTickPrerequsites` is spelled as in the header.
4. After a lock and "May I write this to [paths]?", enable the plugin and register only approved components. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP ANIMBUDGET`. FAIL if a bare `USkeletalMeshComponent` was registered or the official typo was rewritten.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER require Private `FAnimationBudgetAllocator` as the public type; quote `IAnimationBudgetAllocator`.
- NEVER pass a bare `USkeletalMeshComponent` to `RegisterComponent`; the parameter is `USkeletalMeshComponentBudgeted`.
- NEVER rewrite `UpdateComponentTickPrerequsites`; that is the official spelling on both pins.

### 4. Definition of Done (evidence required)

- Required evidence: the interface access, the budgeted component class, and a `CCGS_AIINP ANIMBUDGET pin=... iface=IAnimationBudgetAllocator component=... registered=<0|1>` line.
- FAIL if the line is missing, the public type or component class was wrong, the official method spelling was rewritten, or `registered` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Accessor is `IAnimationBudgetAllocator::Get(UWorld*)`
- [ ] Component type is `USkeletalMeshComponentBudgeted`
- [ ] `UpdateComponentTickPrerequsites` quoted with official spelling
- [ ] Plugin treated as production, opt-in

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `AnimationBudgetAllocator` is present, not Beta/Experimental, off by default. The interface, budgeted component and `UpdateComponentTickPrerequsites` spelling are present. A live register was not executed in this staging pass. |
| 5.8.4 | The same plugin, types and official spelling are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `UpdateComponentTickPrerequsites` is spelled without the second 'i' in both trees; do not "correct" it.
- 5.7.4 and 5.8.4: `Get` takes `UWorld*`, not a world-context `UObject*` (that pattern belongs to Animation Sharing).

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Plugins/Runtime/AnimationBudgetAllocator/AnimationBudgetAllocator.uplugin`
- `Engine/Plugins/Runtime/AnimationBudgetAllocator/Source/AnimationBudgetAllocator/Public/IAnimationBudgetAllocator.h`
- `Engine/Plugins/Runtime/AnimationBudgetAllocator/Source/AnimationBudgetAllocator/Public/SkeletalMeshComponentBudgeted.h`
<!-- skill-contract:end -->
