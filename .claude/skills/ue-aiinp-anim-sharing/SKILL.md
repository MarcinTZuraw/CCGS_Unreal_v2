---
name: ue-aiinp-anim-sharing
description: "MUST use when Animation Sharing is created or retrieved and proven with a CCGS_AIINP ANIMSHARE line: static GetAnimationSharingManager / CreateAnimationSharingManager on UAnimationSharingManager (world context + setup)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, gameplay-programmer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance / animation runtime (official AnimationSharing plugin). Complements `ue-aiinp-anim-budget` (per-component tick budget) and crowd representation skills (`ue-mass-representation-lod`, `ue-metahuman-crowds`).

# Animation Sharing manager

Plugin `AnimationSharing` (`Engine/Plugins/Developer/AnimationSharing/AnimationSharing.uplugin`) is present on both pins: not Beta, not Experimental, `EnabledByDefault: true`.

Owning types (both pins, `AnimationSharingManager.h` / `AnimationSharingSetup.h`):

- `UAnimationSharingManager` is `class UAnimationSharingManager : public UObject` (not a subsystem).
- Static accessors on that class:
  - `static UAnimationSharingManager* GetAnimationSharingManager(UObject* WorldContextObject)`
  - `static bool CreateAnimationSharingManager(UObject* WorldContextObject, const UAnimationSharingSetup* Setup)`
- `UAnimationSharingSetup` is `class UAnimationSharingSetup : public UObject`.
- `UAnimSharingInstance` is `class UAnimSharingInstance : public UObject`.

Do not attach those static functions to `UAnimationSharingSetup`. Do not quote `IAnimationBudgetAllocator::Get(UWorld*)` as this API (different plugin, different signature). Do not invent `UAnimationSharingSubsystem`.

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP ANIMSHARE pin=<5.7.4|5.8.4> manager=UAnimationSharingManager setup=<path|-> created=<0|1>`

FAIL if the line is missing, if `GetAnimationSharingManager` / `CreateAnimationSharingManager` was attached to the setup asset or to a subsystem, if a budget-allocator `Get(UWorld*)` was used as this proof, or if `created` is 0 when creation was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, create or retrieve UAnimationSharingManager with UAnimationSharingManager::CreateAnimationSharingManager(WorldContext, Setup) or GetAnimationSharingManager(WorldContext). UAnimationSharingSetup is the setup asset, not the manager owner. Do not invent a subsystem. Do not use IAnimationBudgetAllocator::Get as this proof. Emit CCGS_AIINP ANIMSHARE and FAIL if the static methods are attached to the setup class.`
2. `Leave USkeletalMeshComponentBudgeted registration to ue-aiinp-anim-budget. Leave Mass crowd representation to ue-mass-representation-lod.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Animation Sharing must be created or retrieved and emit `CCGS_AIINP ANIMSHARE`. Do NOT use it for: Animation Budget Allocator (`ue-aiinp-anim-budget`), or Mass/MetaHuman crowd representation (`ue-mass-representation-lod`, `ue-metahuman-crowds`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the world context and the `UAnimationSharingSetup` asset.
3. Confirm on this pin that `GetAnimationSharingManager` / `CreateAnimationSharingManager` are static on `UAnimationSharingManager` and take a `UObject*` world context. Do not use the budget-allocator accessor as this proof.
4. After a lock and "May I write this to [paths]?", create or retrieve only an approved manager. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP ANIMSHARE`. FAIL if the static methods were mis-owned or `created` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER attach `GetAnimationSharingManager` or `CreateAnimationSharingManager` to `UAnimationSharingSetup`.
- NEVER invent `UAnimationSharingSubsystem`.
- NEVER use `IAnimationBudgetAllocator::Get(UWorld*)` as this proof.

### 4. Definition of Done (evidence required)

- Required evidence: the setup asset, the static call used, and a `CCGS_AIINP ANIMSHARE pin=... manager=UAnimationSharingManager setup=... created=<0|1>` line.
- FAIL if the line is missing, the static methods were mis-owned, a budget-allocator accessor was used as this proof, or `created` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Manager type is `UAnimationSharingManager` : `UObject`
- [ ] Static methods take `UObject* WorldContextObject`
- [ ] Setup type is `UAnimationSharingSetup`
- [ ] Budget-allocator APIs were not used as this proof

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `AnimationSharing` is present, enabled by default. The manager, setup and static accessors are present. A live manager was not created in this staging pass. |
| 5.8.4 | The same plugin, types and accessors are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: Animation Sharing `GetAnimationSharingManager` takes `UObject* WorldContextObject`; Animation Budget `Get` takes `UWorld*`. Do not mix the signatures.
- 5.7.4 and 5.8.4: the manager is a `UObject`, not a subsystem.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Plugins/Developer/AnimationSharing/AnimationSharing.uplugin`
- `Engine/Plugins/Developer/AnimationSharing/Source/AnimationSharing/Public/AnimationSharingManager.h`
- `Engine/Plugins/Developer/AnimationSharing/Source/AnimationSharing/Public/AnimationSharingSetup.h`
<!-- skill-contract:end -->
