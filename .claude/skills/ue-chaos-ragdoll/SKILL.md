---
name: ue-chaos-ragdoll
description: "MUST use when official ragdoll or physical animation is set up on a skeletal mesh (UPhysicalAnimationComponent, ApplyPhysicalAnimationProfileBelow, SetAllBodiesBelowPhysicsBlendWeight, FAnimNode_RigidBody). PhysicsControl is Beta on 5.7.4."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, gameplay-programmer, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Chaos, Geometry Collection, Field System, Chaos Vehicles, Chaos Cloth, Chaos Flesh, Chaos Caching, PhysicsControl and engine PhysicsAsset trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** AI / gameplay (ragdoll and physical animation). Complements `ue-chaos-physics-assets` and `ue-control-rig-physics`.

# Ragdoll and physical animation

On both pins ragdoll starts from a Physics Asset (`ue-chaos-physics-assets`) plus skeletal simulation: `USkeletalMeshComponent::SetAllBodiesSimulatePhysics`, `SetAllBodiesBelowSimulatePhysics`, and `SetAllBodiesBelowPhysicsBlendWeight`. Motor profiles use `UPhysicalAnimationComponent` (`PhysicalAnimationComponent.h`) and `FPhysicalAnimationData`. Official methods on both pins include `SetSkeletalMeshComponent`, `ApplyPhysicalAnimationProfileBelow`, `ApplyPhysicalAnimationSettings`, `ApplyPhysicalAnimationSettingsBelow`, and `SetStrengthMultiplyer` (this is the official spelling; there is no `SetStrengthMultiplier` on these headers).

The animation-graph rigid-body node `FAnimNode_RigidBody` is in `AnimGraphRuntime` on both pins and does not require the PhysicsControl plugin.

The PhysicsControl plugin provides `UPhysicsControlComponent` and `FAnimNode_RigidBodyWithControl`. On 5.7.4 the plugin lives under `Engine/Plugins/Experimental/PhysicsControl`, is Beta, and has no `EnabledByDefault` field (treat as not default). On 5.8.4 it lives under `Engine/Plugins/Animation/PhysicsControl` and the Beta field is absent (still treat as not default). Enable it only after sign-off, a lock, and "May I write this to [path]?". Official component APIs include `CreateControl` and `DestroyAllControlsAndBodyModifiers`. The 5.8-only cvar `p.RigidBodyNode.EnablePoseScalePropagation` is forbidden on 5.7.4.

Control Rig world collisions and Control Rig Dynamics stay in `ue-control-rig-physics`. Do not treat them as `UPhysicalAnimationComponent`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UPhysicalAnimationComponent`, `FPhysicalAnimationData`, `ApplyPhysicalAnimationProfileBelow`, `SetStrengthMultiplyer` | available | available |
| `SetAllBodiesSimulatePhysics`, `SetAllBodiesBelowPhysicsBlendWeight`, `FAnimNode_RigidBody` | available | available |
| Plugin PhysicsControl; `UPhysicsControlComponent`, `FAnimNode_RigidBodyWithControl` | available (Beta, Experimental folder) | available (Animation folder; Beta field absent) |
| `SetStrengthMultiplier` (corrected spelling) | not found | not found |
| `p.RigidBodyNode.EnablePoseScalePropagation` | not available | available (5.8-only) |

## Proof

Enable ragdoll or physical animation on a written bone set, run headless, and log `CCGS_CHAOS pin=<5.7.4|5.8.4> bodies=<int> time_ms=<float>`. `bodies` is the official simulated-bone or body count from the written source. FAIL if the written bodies never simulate or never receive a physical-animation profile (official component state), if counts or `time_ms` miss the thresholds, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official ragdoll, physics blend, physical animation, or PhysicsControl rigid-body-with-control is set up on a skeletal mesh. Do NOT use it for: authoring the Physics Asset itself (`ue-chaos-physics-assets`); Control Rig physics or dynamics (`ue-control-rig-physics`); calling `SetStrengthMultiplier` (wrong spelling).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the skeletal mesh, the Physics Asset, the bone set or profile, whether PhysicsControl is in scope, and the `bodies` / `time_ms` thresholds.
3. Bind `UPhysicalAnimationComponent` with `SetSkeletalMeshComponent` when physical animation is in scope, or enable skeletal simulation with official `SetAllBodies*` methods. Use the official `SetStrengthMultiplyer` spelling.
4. If PhysicsControl is required, confirm the plugin path for this pin and enable it only after sign-off, a lock, and "May I write this to [path]?". On 5.7.4 do not pass `p.RigidBodyNode.EnablePoseScalePropagation`.
5. Run the headless `CCGS_CHAOS` proof and record official simulated-body evidence.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call `SetStrengthMultiplier`; the official name is `SetStrengthMultiplyer`.
- NEVER pass `p.RigidBodyNode.EnablePoseScalePropagation` on 5.7.4.
- NEVER treat Control Rig Dynamics as `UPhysicalAnimationComponent`.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when written bodies never simulate or when the `CCGS_CHAOS` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the mesh, Physics Asset, official simulate or profile call, and a `CCGS_CHAOS` line with `bodies` and `time_ms` against pre-written thresholds.
- FAIL if official simulate/profile evidence is missing, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Physics Asset exists and is referenced (see `ue-chaos-physics-assets`)
- [ ] Official `SetAllBodies*` or `ApplyPhysicalAnimation*` calls were used
- [ ] Strength API uses `SetStrengthMultiplyer`
- [ ] PhysicsControl was enabled only when in scope and only after sign-off
- [ ] 5.8-only rigid-body cvars were not used on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official physical animation, skeletal simulate/blend, and `FAnimNode_RigidBody` are present. PhysicsControl is Beta under the Experimental plugin folder. A live ragdoll run was not executed in this staging pass. |
| 5.8.4 | The same official types. PhysicsControl lives under the Animation plugin folder. `p.RigidBodyNode.EnablePoseScalePropagation` exists on this pin only. A live ragdoll run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can skip animation evaluation so a ragdoll pose never appears in a capture. `SetStrengthMultiplier` will not compile.
- 5.8.4: enabling `p.RigidBodyNode.EnablePoseScalePropagation` mid-proof without writing it down makes blend weights incomparable to a 5.7 run.
- Both pins: `ApplyPhysicalAnimationProfileBelow` needs the component already bound with `SetSkeletalMeshComponent`. Calling it first leaves the profile unused and looks like a missing motor. Physics blend weight 0 means the animation fully wins, so a "ragdoll" proof at weight 0 is not a ragdoll.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 Engine PhysicsEngine, AnimGraphRuntime, and PhysicsControl trees on 2026-11-17.
- `PhysicalAnimationComponent.h`, `SkeletalMeshComponent.h`, `AnimNode_RigidBody.h`, `PhysicsControlComponent.h`
<!-- skill-contract:end -->
