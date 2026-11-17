---
name: ue-chaos-flesh
description: "MUST use when official Chaos Flesh deformable assets are set up or proven (ChaosFlesh plugin, UFleshAsset, UFleshComponent, UDeformableTetrahedralComponent, SetRestCollection). 5.8-only UFleshAsset Dataflow setters are forbidden on 5.7.4."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [unreal-specialist, engine-programmer, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Chaos, Geometry Collection, Field System, Chaos Vehicles, Chaos Cloth, Chaos Flesh, Chaos Caching, PhysicsControl and engine PhysicsAsset trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine / character specialist (Chaos Flesh runtime). Complements `ue-dataflow`.

# Chaos Flesh (deformable tetrahedral)

`ChaosFlesh` is Experimental and `EnabledByDefault` false on both pins. Enable it only after technical-director sign-off, a lock, and "May I write this to [path]?". Flesh is a sparse feature; do not make it a default character path without that sign-off.

Official types on both pins include `UFleshAsset`, `UFleshComponent`, `UFleshDynamicAsset`, and `UDeformableTetrahedralComponent` (`ChaosDeformableTetrahedralComponent.h`; the official class name is `UDeformableTetrahedralComponent`, not `UChaosDeformableTetrahedralComponent`). Tetrahedral rest collections use `SetRestCollection` / `GetRestCollection`. Headers on both pins also declare `ADeformableSolverActor` and `UDeformableSolverComponent`. There is no official `UChaosFleshComponent` or `AChaosDeformableSolverActor` name in these trees.

Dataflow graph authoring for Flesh nodes stays in `ue-dataflow`. On 5.8.4, `UFleshAsset` declares `SetDataflowAsset`, `GetDataflowAsset`, `SetDataflowTerminal`, and `GetDataflowTerminal`. Those setters were not found on the 5.7.4 `FleshAsset.h` and are forbidden on 5.7.4. `UGeometryCollection` dataflow setters are a different type and do not apply here.

USD flesh cache support via `ChaosCachingUSD` is Experimental on both pins and is optional, not a default proof path.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `ChaosFlesh` (Experimental, `EnabledByDefault` false) | available | available |
| `UFleshAsset`, `UFleshComponent`, `UFleshDynamicAsset`, `UDeformableTetrahedralComponent`, `SetRestCollection` | available | available |
| `UChaosFleshComponent`, `AChaosDeformableSolverActor`, `UChaosDeformableSolverComponent` | not found | not found |
| `UFleshAsset::SetDataflowAsset` / `SetDataflowTerminal` | not available on this header | available (5.8-only on `UFleshAsset`) |

## Proof

Place a Flesh asset on an official deformable component, run headless, and log `CCGS_CHAOS pin=<5.7.4|5.8.4> bodies=<int> time_ms=<float>`. `bodies` is the official component or rest-collection count from the written source. `time_ms` is `STATGROUP_ChaosFlesh` or a named wall-clock. FAIL if the deformable component never receives a rest collection or never ticks, if counts or time miss the thresholds, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Chaos Flesh assets or deformable tetrahedral components are configured or proven at runtime. Do NOT use it for: Dataflow Flesh node authoring (`ue-dataflow`); cloth runtime (`ue-chaos-cloth-runtime`); inventing `UChaosFleshComponent`; calling 5.8-only `UFleshAsset` Dataflow setters on 5.7.4.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the Flesh asset, the deformable component, the rest collection, the sign-off record, and the `bodies` / `time_ms` thresholds.
3. Confirm `ChaosFlesh` on this pin. Enable it only after technical-director sign-off, a lock, and "May I write this to [path]?".
4. Use official type names (`UDeformableTetrahedralComponent`, `UFleshAsset`). On 5.7.4 do not call `UFleshAsset` Dataflow setters that exist only on 5.8.4. Leave graph edits to `ue-dataflow`.
5. Run the headless `CCGS_CHAOS` proof and record `STATGROUP_ChaosFlesh` or a named wall-clock.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent `UChaosFleshComponent` or `AChaosDeformableSolverActor`.
- NEVER call `UFleshAsset::SetDataflowAsset` or `SetDataflowTerminal` on 5.7.4.
- NEVER enable `ChaosFlesh` without technical-director sign-off and a written "May I write".
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the deformable component has no rest collection or when the `CCGS_CHAOS` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the sign-off record, the Flesh asset and deformable component, official rest-collection or tick evidence, and a `CCGS_CHAOS` line with `bodies` and `time_ms` against pre-written thresholds.
- FAIL if sign-off is missing when the plugin was enabled, if the component did not receive a rest collection or never ticked, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin enablement has technical-director sign-off
- [ ] Component type is `UDeformableTetrahedralComponent` (not an invented Chaos-prefixed alias)
- [ ] Rest collection was set with official `SetRestCollection`
- [ ] 5.8-only Flesh asset Dataflow setters were not used on 5.7.4
- [ ] Time came from `STATGROUP_ChaosFlesh` or a named wall-clock
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official Flesh asset/component types and `UDeformableTetrahedralComponent` are present. `UFleshAsset` Dataflow setters found on 5.8 were not present on this header. A live Flesh run was not executed in this staging pass. |
| 5.8.4 | The same official types plus `UFleshAsset` Dataflow asset/terminal setters. A live Flesh run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: copying a 5.8 Flesh asset that depends on `SetDataflowTerminal` will not match this header. `-nullrhi` can hide tetrahedral rendering and look like a missing component.
- 5.8.4: `SetDataflowAsset` on `UFleshAsset` is not the same call as `UGeometryCollection::SetDataflowAsset`. Mixing the two in a log makes the proof unreadible.
- Both pins: the class lives in `ChaosDeformableTetrahedralComponent.h` but is named `UDeformableTetrahedralComponent`. Searching only for a `UChaos*` prefix misses the official type.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 ChaosFlesh trees on 2026-11-17.
- `FleshAsset.h`, `ChaosDeformableTetrahedralComponent.h`
<!-- skill-contract:end -->
