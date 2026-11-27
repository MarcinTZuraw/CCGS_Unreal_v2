---
name: ue-riged-control-rig-runtime
description: "MUST use when a Control Rig is driven at runtime on a component and proven with a CCGS_RIGED CRRUNTIME line (UControlRigComponent, UControlRig). Complements ue-control-rig-physics and ue-control-rig-authoring."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, engine-programmer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay / animation (official Control Rig runtime component API). Complements `ue-control-rig-physics` (physics, dynamics, direct mesh controls) and staging `ue-control-rig-authoring` (Python / Modular Control Rig asset authoring).

# Control Rig runtime component

This skill proves a Control Rig running on a placed component. It does not author a rig graph in Python and does not enable Control Rig Physics.

Owning types (both pins, plugin `ControlRig`, EnabledByDefault true):

- `UControlRig` is declared in `ControlRig.h` as `class UControlRig : public URigVMHost` (plus mapping/hierarchy interfaces). Do not treat a forward-declare in an AnimNode or Sequencer header as the owner.
- `UControlRigComponent` is declared in `ControlRigComponent.h` as `class UControlRigComponent : public UPrimitiveComponent`. It is not a `USkeletalMeshComponent` and not `UActorComponent`.

Official component API on both pins (owner `UControlRigComponent`): `ControlRigClass`, `GetControlRig()`, `SetControlRig(UControlRig*)`, `SetControlRigClass(TSubclassOf<UControlRig>)`, `SetObjectBinding(UObject*)`, `Initialize()`, `AddMappedSkeletalMesh(USkeletalMeshComponent*, ...)`, `AddMappedCompleteSkeletalMesh(USkeletalMeshComponent*, ...)`, and the typed setters `SetControlBool` / `SetControlFloat` / `SetControlInt` / `SetControlVector2D` / `SetControlPosition` / `SetControlRotator` / `SetControlScale` / `SetControlTransform` / `SetControlOffset` / `SetBoneTransform`. Space enums use `EControlRigComponentSpace`.

Do not invent `UControlRigComponent::SetIKRig`. Do not require 5.8-only Control Rig Dynamics or Direct Mesh Controls here (`ue-control-rig-physics`). On 5.7.4, if the editor host is launched, use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RIGED CRRUNTIME pin=<5.7.4|5.8.4> component=UControlRigComponent rig_class=<path> initialized=<0|1> mapped_mesh=<0|1>`

FAIL if the line is missing, if a function was attached to `UControlRig` or `USkeletalMeshComponent` instead of `UControlRigComponent`, if `initialized` is 0 when an initialized runtime rig was required, or if physics/authoring APIs were used as this proof.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, put a UControlRigComponent on <ACTOR>, set ControlRigClass to <RIG_CLASS>, call Initialize and map a USkeletalMeshComponent if required, then set a named control with UControlRigComponent::SetControlFloat or SetControlTransform. Do not use Control Rig Physics APIs. Launch any editor host on 5.7.4 with -RenderOffScreen. Emit CCGS_RIGED CRRUNTIME and FAIL if a setter is attached to the wrong class.`
2. `Leave Control Rig Physics and Dynamics to ue-control-rig-physics. Leave Python asset authoring to ue-control-rig-authoring.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Control Rig must be driven at runtime on a component and emit `CCGS_RIGED CRRUNTIME`. Do NOT use it for: Control Rig Physics or Dynamics (`ue-control-rig-physics`), or Python / Modular Control Rig authoring (`ue-control-rig-authoring`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `UControlRig` class or asset, the actor or skeletal mesh to bind, and which `UControlRigComponent` setters are required.
3. Confirm owning types on this pin: `UControlRig` in `ControlRig.h`, `UControlRigComponent` in `ControlRigComponent.h` (a `UPrimitiveComponent`). Do not attach `SetControlFloat` to `UControlRig`.
4. After a lock and "May I write this to [paths]?", apply approved component setup only. On 5.7.4 pass `-RenderOffScreen` to an editor host and never `-nullrhi`.
5. Capture `CCGS_RIGED CRRUNTIME`. FAIL if a method was attached to the wrong class or `initialized` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER attach `SetControlRigClass`, `Initialize` or `SetControlFloat` to `UControlRig` or `USkeletalMeshComponent`; they are on `UControlRigComponent`.
- NEVER treat this skill as a substitute for `ue-control-rig-physics` or `ue-control-rig-authoring`.
- NEVER invent a `UIKRetargeterComponent`.

### 4. Definition of Done (evidence required)

- Required evidence: the component class and `ControlRigClass` used, confirmation of `Initialize` / mapping, and a `CCGS_RIGED CRRUNTIME pin=... component=UControlRigComponent rig_class=... initialized=<0|1> mapped_mesh=<0|1>` line.
- FAIL if the line is missing, a method was attached to the wrong class, `initialized` is 0 when required, or physics/authoring APIs were used as this proof.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Owner of runtime setters is `UControlRigComponent`
- [ ] `UControlRig` was quoted from `ControlRig.h` (`URigVMHost`)
- [ ] Physics and Python authoring were left to their skills
- [ ] 5.7.4 editor host used `-RenderOffScreen`, never `-nullrhi`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UControlRig` and `UControlRigComponent` with the methods named above are present. A live Control Rig runtime bind was not executed in this staging pass. |
| 5.8.4 | The same runtime types and methods are present. Do not require 5.8-only Dynamics / Direct Mesh Controls here. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `UControlRigComponent` derives from `UPrimitiveComponent`, not `USkeletalMeshComponent`.
- Forward-declares in AnimNode or Sequencer headers are not the owning class definition.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Animation/ControlRig/Source/ControlRig/Public/ControlRig.h`
- `Engine/Plugins/Animation/ControlRig/Source/ControlRig/Public/ControlRigComponent.h`
- `Engine/Plugins/Animation/ControlRig/ControlRig.uplugin`
<!-- skill-contract:end -->
