---
name: ue-riged-ik-runtime
description: "MUST use when an IK Rig is driven at runtime through UIKRigComponent and proven with a CCGS_RIGED IKRUNTIME line (SetIKRigGoal). Complements ue-ik-rig-setup and ue-ik-retargeting; no UIKRetargeterComponent exists."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay / animation (official UIKRigComponent runtime goals). Complements `ue-ik-rig-setup` (asset authoring), `ue-ik-retargeting` (retargeter op stack) and staging `ue-ik-batch-retarget-python` (`UIKRetargetBatchOperation`).

# IK Rig runtime component

This skill proves runtime goal updates on `UIKRigComponent`. It does not author `UIKRigDefinition` chains and does not batch-retarget animations.

Owning types (both pins, plugin `IKRig`, EnabledByDefault true, `IsBetaVersion: false`):

- `UIKRigDefinition` is declared in `Rig/IKRigDefinition.h` as `class UIKRigDefinition : public UObject, public IInterface_PreviewMeshProvider`. Do not treat a forward-declare in `AnimNode_IKRig.h` as the owner.
- `UIKRigComponent` is declared in `ActorComponents/IKRigComponent.h` as `class UIKRigComponent : public UActorComponent, public IIKGoalCreatorInterface`.
- `UIKRetargeter` is a `UObject` asset (`Retargeter/IKRetargeter.h`). **There is no `UIKRetargeterComponent`** in these official trees. Do not invent one.

Official runtime API on `UIKRigComponent` (both pins): `SetIKRigGoalPositionAndRotation`, `SetIKRigGoalTransform`, `SetIKRigGoal(const FIKRigGoal& Goal)`, `ClearAllGoals()`. Goal names must exist on the `UIKRigDefinition` used by the animation graph.

On 5.7.4 use `-RenderOffScreen` for an editor host, never `-nullrhi`.

Proof line:

`CCGS_RIGED IKRUNTIME pin=<5.7.4|5.8.4> component=UIKRigComponent definition=<path> goal=<name> set=<0|1>`

FAIL if the line is missing, if `UIKRetargeterComponent` was invented, if goal setters were attached to `UIKRigDefinition`, if `set` is 0 when a goal update was required, or if this proof is used as a batch retarget or asset-authoring result.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, drive runtime IK on <ACTOR> with UIKRigComponent: call SetIKRigGoalTransform or SetIKRigGoal for goal <GOAL> from UIKRigDefinition <DEF>. Do not invent UIKRetargeterComponent. Emit CCGS_RIGED IKRUNTIME and FAIL if the setter is attached to UIKRigDefinition.`
2. `Leave IK Rig chain authoring to ue-ik-rig-setup. Leave batch DuplicateAndRetarget to ue-ik-batch-retarget-python. Leave retargeter ops to ue-ik-retargeting.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an IK Rig must be driven at runtime through `UIKRigComponent` and emit `CCGS_RIGED IKRUNTIME`. Do NOT use it for: IK Rig asset authoring (`ue-ik-rig-setup`), retargeter operator stacks (`ue-ik-retargeting`), or batch Python retarget (`ue-ik-batch-retarget-python`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `UIKRigDefinition`, the `UIKRigComponent` host actor, and the goal name plus desired transform.
3. Confirm owning types on this pin. There is no `UIKRetargeterComponent`. Goal setters live on `UIKRigComponent`, not on `UIKRigDefinition`.
4. After a lock and "May I write this to [paths]?", apply approved component and goal updates only. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RIGED IKRUNTIME`. FAIL if a retargeter component was invented or `set` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UIKRetargeterComponent`; the retargeter type is the `UIKRetargeter` asset.
- NEVER attach `SetIKRigGoalTransform` to `UIKRigDefinition`.
- NEVER use this skill as a substitute for batch retarget or IK asset setup.

### 4. Definition of Done (evidence required)

- Required evidence: the `UIKRigComponent` and `UIKRigDefinition` used, the goal name, and a `CCGS_RIGED IKRUNTIME pin=... component=UIKRigComponent definition=... goal=... set=<0|1>` line.
- FAIL if the line is missing, `UIKRetargeterComponent` was invented, a setter was mis-owned, `set` is 0 when required, or asset-authoring/batch retarget was used as this proof.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Runtime API used `UIKRigComponent`
- [ ] `UIKRigDefinition` owner is `IKRigDefinition.h`
- [ ] No invented `UIKRetargeterComponent`
- [ ] Setup and batch-retarget skills were not used as a substitute

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UIKRigComponent` and the goal setters named above are present. `UIKRetargeterComponent` is not present. A live runtime goal update was not executed in this staging pass. |
| 5.8.4 | The same runtime types are present. `UIKRetargeterComponent` remains absent. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `UIKRigComponent` is a `UActorComponent`, not a scene or primitive component.
- Forward-declares of `UIKRigDefinition` in AnimNode headers are not the owning definition.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Animation/IKRig/Source/IKRig/Public/ActorComponents/IKRigComponent.h`
- `Engine/Plugins/Animation/IKRig/Source/IKRig/Public/Rig/IKRigDefinition.h`
- `Engine/Plugins/Animation/IKRig/Source/IKRig/Public/Retargeter/IKRetargeter.h`
- `Engine/Plugins/Animation/IKRig/IKRig.uplugin`
<!-- skill-contract:end -->
