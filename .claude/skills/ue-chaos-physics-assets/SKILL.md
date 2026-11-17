---
name: ue-chaos-physics-assets
description: "MUST use when official Physics Assets, rigid bodies or constraints are authored or proven on a skeletal mesh (UPhysicsAsset, USkeletalBodySetup, FBodyInstance, FConstraintInstance, SetAllBodiesSimulatePhysics). Not Geometry Collections."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, gameplay-programmer, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Chaos, Geometry Collection, Field System, Chaos Vehicles, Chaos Cloth, Chaos Flesh, Chaos Caching, PhysicsControl and engine PhysicsAsset trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine Programmer (Physics Asset and rigid bodies). Complements `ue-physics-chaos`.

# Physics Assets and rigid bodies

On both pins a Physics Asset is `UPhysicsAsset` (`Engine/Source/Runtime/Engine/Classes/PhysicsEngine/PhysicsAsset.h`). Body setups are `USkeletalBodySetup`. Runtime body and joint state use `FBodyInstance` and `FConstraintInstance`. Constraint templates on the asset are `UPhysicsConstraintTemplate`. Official queries on the asset include `GetConstraintByName`, `GetConstraintByBoneNames`, and `GetConstraints`.

To start simulation on a primitive, use `UPrimitiveComponent::SetSimulatePhysics`. For a skeletal mesh, use `USkeletalMeshComponent::SetAllBodiesSimulatePhysics` or `SetAllBodiesBelowSimulatePhysics` (both declared on `SkeletalMeshComponent.h` on both pins). Count bodies from the Physics Asset body array or from a written official query, not from a guessed `GetNumBodies` helper.

The Experimental plugin `ChaosRigidAsset` is present on both pins (`EnabledByDefault` false). No official type named `UChaosRigidAsset`, `AChaosRigid`, or `UChaosRigidComponent` was found in these trees. Do not invent those names. If a rigid-asset type is required, cite the header under the installed engine or report `NOT SOURCEABLE`.

Collision channels, traces, overlaps, substepping and async physics ticking belong to `ue-physics-chaos`. Destruction geometry belongs to `ue-chaos-destruction`. Ragdoll blend and `UPhysicalAnimationComponent` belong to `ue-chaos-ragdoll`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UPhysicsAsset`, `USkeletalBodySetup`, `FBodyInstance`, `FConstraintInstance` | available | available |
| `SetSimulatePhysics`, `SetAllBodiesSimulatePhysics`, `SetAllBodiesBelowSimulatePhysics` | available | available |
| Plugin `ChaosRigidAsset` (Experimental, `EnabledByDefault` false) | present | present |
| `UChaosRigidAsset` / `AChaosRigid` / `UChaosRigidComponent` | not found | not found |

## Proof

Place a mesh with a Physics Asset, run headless, and log `CCGS_CHAOS pin=<5.7.4|5.8.4> bodies=<int> time_ms=<float>`. `bodies` is the official body count from the written source. `time_ms` is `STATGROUP_Chaos` / `STATGROUP_ChaosSolver` or a named wall-clock. FAIL if the line is missing, if `bodies` is outside the pre-written min/max, or if `time_ms` exceeds the cap. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Physics Assets, rigid bodies or constraints are authored or proven on a skeletal or static mesh. Do NOT use it for: collision channels and traces (`ue-physics-chaos`); Geometry Collection fracture (`ue-chaos-destruction`); ragdoll blend or physical animation (`ue-chaos-ragdoll`); inventing `UChaosRigidAsset`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the skeletal or static mesh, the Physics Asset, the intended simulated bones or primitives, and the min/max `bodies` and `time_ms` cap.
3. Author or inspect only official types (`UPhysicsAsset`, `USkeletalBodySetup`, `FBodyInstance`, `FConstraintInstance`). Do not invent ChaosRigidAsset class names.
4. Enable simulation through `SetSimulatePhysics` or the skeletal `SetAllBodies*` methods confirmed on this pin. Record the official body count source.
5. Run the headless `CCGS_CHAOS` proof. On 5.7.4 use `-RenderOffScreen`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent `UChaosRigidAsset`, `AChaosRigid`, or `UChaosRigidComponent`.
- NEVER treat NVIDIA `ApexDestruction` as the Chaos rigid-body path.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_CHAOS` line is missing or when `bodies` / `time_ms` miss the written budget.

### 4. Definition of Done (evidence required)

- Required evidence: the Physics Asset and mesh, the official body-count source, and a `CCGS_CHAOS pin=... bodies=... time_ms=...` line against pre-written thresholds.
- FAIL if the line is missing, if `bodies` is outside min/max, or if `time_ms` exceeds the cap.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Physics Asset is an official `UPhysicsAsset`, not a guessed Chaos rigid class
- [ ] Constraints were inspected with official `GetConstraint*` methods when relevant
- [ ] Simulation was started with a confirmed `SetSimulatePhysics` or `SetAllBodies*` call
- [ ] Body count came from a written official source
- [ ] Apex Destruction was not used as a substitute
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official `UPhysicsAsset`, body/constraint types, and skeletal `SetAllBodies*` methods are present. `ChaosRigidAsset` plugin exists but the invented class names above were not found. A live budgeted run was not executed in this staging pass. |
| 5.8.4 | The same official types are present. The same ChaosRigidAsset class names were not found. A live run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort before bodies simulate, so `bodies` looks like zero. That is a host failure, not an empty asset.
- 5.8.4: do not take a 5.9 rigid-asset API as present on this pin. The `ChaosRigidPhysicsAsync` plugin is 5.8-only and is not this skill's default path. 5.9 features are not available on the pinned engines.
- Both pins: `FBodyInstance` is runtime state, not the asset. Editing instance damping in PIE without saving the Physics Asset makes the next proof incomparable.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 Engine PhysicsAsset and PhysicsCore trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Classes/PhysicsEngine/PhysicsAsset.h`
- `Engine/Source/Runtime/Engine/Classes/Components/SkeletalMeshComponent.h`
<!-- skill-contract:end -->
