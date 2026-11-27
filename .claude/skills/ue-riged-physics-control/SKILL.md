---
name: ue-riged-physics-control
description: "MUST use when the Physics Control component or asset is set up or proven with a CCGS_RIGED PHYSCTRL line (UPhysicsControlComponent, UPhysicsControlAsset). Not Control Rig Physics. Beta on 5.7.4, not Experimental."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, engine-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay / physics (official PhysicsControl plugin component API). Complements `ue-control-rig-physics` (Control Rig physics / dynamics — a different plugin) and `ue-chaos-physics-assets`.

# Physics Control component

Physics Control is the official `PhysicsControl` plugin, not Control Rig Physics (`ControlRigPhysics`).

Plugin location and status (do not call the plugin absent on either pin):

- 5.7.4: `Engine/Plugins/Experimental/PhysicsControl/PhysicsControl.uplugin`. The descriptor has `IsBetaVersion: true` and `IsExperimentalVersion: false`. The folder name is Experimental, but the plugin is **Beta**, not Experimental.
- 5.8.4: `Engine/Plugins/Animation/PhysicsControl/PhysicsControl.uplugin` with `IsBetaVersion: false` and `IsExperimentalVersion: false`.

Owning types (both pins):

- `UPhysicsControlComponent` is declared in `PhysicsControlComponent.h` as `class UPhysicsControlComponent : public USceneComponent` (not `UActorComponent`, not `UPrimitiveComponent`).
- `UPhysicsControlInitializerComponent` is declared in `PhysicsControlActor.h` as `class UPhysicsControlInitializerComponent : public USceneComponent`.
- `UPhysicsControlAsset` is declared in `PhysicsControlAsset.h` as `class UPhysicsControlAsset : public UObject, public IInterface_PreviewMeshProvider`.

Official component API on both pins (owner `UPhysicsControlComponent`): `CreateControl`, `CreateControlsFromSkeletalMesh`, `CreateControlsFromSkeletalMeshBelow`, `CreateControlsFromSkeletalMeshAndConstraintProfile`, `CreateControlsFromLimbBones`, `DestroyControl` / `DestroyControls` / `DestroyAllControlsAndBodyModifiers`, `SetControlParent`, `SetControlData`. Do not invent a `UPhysicsControlComponent` method on `UControlRigComponent`.

Treat 5.7.4 as Beta (enabled by project opt-in). On 5.7.4 use `-RenderOffScreen` for an editor host, never `-nullrhi`.

Proof line:

`CCGS_RIGED PHYSCTRL pin=<5.7.4|5.8.4> plugin=PhysicsControl beta=<0|1> component=UPhysicsControlComponent controls=<int>`

FAIL if the line is missing, if the plugin was called Experimental on 5.7.4 or absent on either pin, if `UPhysicsControlComponent` was quoted as a `UActorComponent`/`UPrimitiveComponent`, if Control Rig Physics APIs were used as this proof, or if `controls` is 0 when controls were required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable the official PhysicsControl plugin (Beta on 5.7.4, not Experimental) and add a UPhysicsControlComponent (USceneComponent) to <ACTOR>. Create named controls with UPhysicsControlComponent::CreateControl or CreateControlsFromSkeletalMesh. Do not use Control Rig Physics. Emit CCGS_RIGED PHYSCTRL and FAIL if the 5.7 plugin is called Experimental.`
2. `Leave Control Rig Physics and Dynamics to ue-control-rig-physics. Leave Chaos cloth/ragdoll assets to the Chaos skills.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the official Physics Control component or asset must be set up or proven with `CCGS_RIGED PHYSCTRL`. Do NOT use it for: Control Rig Physics (`ue-control-rig-physics`), or Chaos physical assets (`ue-chaos-physics-assets`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the skeletal or static mesh to control, whether an initializer component or `UPhysicsControlAsset` is required, and how many named controls are planned.
3. Confirm the plugin path and `IsBetaVersion` / `IsExperimentalVersion` on this pin. Confirm `UPhysicsControlComponent` is a `USceneComponent` and that `CreateControl` lives on it.
4. After a lock and "May I write this to [paths]?", enable the plugin and place components only on approved assets. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RIGED PHYSCTRL`. FAIL if the 5.7 plugin was labelled Experimental, or Control Rig Physics was used as this proof.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER describe the 5.7.4 PhysicsControl plugin as Experimental; `IsExperimentalVersion` is false and `IsBetaVersion` is true.
- NEVER attach `CreateControl` to `UControlRigComponent`.
- NEVER quote `UPhysicsControlComponent` as a `UPrimitiveComponent` or `UActorComponent`; it is a `USceneComponent`.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin path and beta flag, the component class used, a control-name count, and a `CCGS_RIGED PHYSCTRL pin=... plugin=PhysicsControl beta=<0|1> component=UPhysicsControlComponent controls=<int>` line.
- FAIL if the line is missing, the 5.7.4 plugin was called Experimental or absent, a type was mis-owned, Control Rig Physics was used as this proof, or `controls` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] 5.7.4 status is Beta (`IsBetaVersion` true, `IsExperimentalVersion` false)
- [ ] 5.8.4 path is `Engine/Plugins/Animation/PhysicsControl`
- [ ] `UPhysicsControlComponent` quoted as `USceneComponent`
- [ ] Control Rig Physics was not used as this proof

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | The plugin is present under `Engine/Plugins/Experimental/PhysicsControl` as Beta (not Experimental). The component types and `CreateControl` family are present. A live Physics Control setup was not executed in this staging pass. |
| 5.8.4 | The same types are present under `Engine/Plugins/Animation/PhysicsControl`, with Beta and Experimental both false. Do not require 5.7 folder paths on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: this is not Control Rig Physics. The plugin folder moved between pins; both are official and present.
- 5.7.4: Experimental folder does not mean `IsExperimentalVersion`. Quote the descriptor flags.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Experimental/PhysicsControl/PhysicsControl.uplugin` (5.7.4)
- `Engine/Plugins/Animation/PhysicsControl/PhysicsControl.uplugin` (5.8.4)
- `PhysicsControlComponent.h`, `PhysicsControlActor.h`, `PhysicsControlAsset.h` under those plugin `Source/PhysicsControl/Public` trees
<!-- skill-contract:end -->
