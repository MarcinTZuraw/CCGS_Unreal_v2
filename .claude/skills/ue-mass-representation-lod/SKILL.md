---
name: ue-mass-representation-lod
description: "MUST use when official Mass representation or simulation LOD is set (EMassRepresentationType, HighRes/LowRes actors vs StaticMeshInstance ISM, UMassVisualizationTrait, UMassUpdateISMProcessor, UMassSimulationLODProcessor)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [unreal-specialist, world-builder, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Mass / ZoneGraph / Smart Objects / StateTree plugin and engine-module trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Artist / engine specialist (representation and LOD). Complements `ue-mass-ai`. Official Mass types only.

# Mass representation and LOD

On both pins the official representation enum `EMassRepresentationType` is `HighResSpawnedActor`, `LowResSpawnedActor`, `StaticMeshInstance`, and `None`. Far-field instancing uses `FMassStaticMeshInstanceVisualizationMeshDesc` (a `UStaticMesh`, material overrides, LOD significance range, shadow and mobility flags) and processors such as `UMassUpdateISMProcessor` and `UMassStationaryISMSwitcherProcessor`. Shared ISM data is `FMassISMCSharedData`. Visualization traits include `UMassVisualizationTrait`, `UMassMovableVisualizationTrait`, and `UMassStationaryVisualizationTrait`. Simulation LOD is `UMassSimulationLODProcessor` / `UMassSimulationLODTrait` with `FMassSimulationLODFragment`. Representation LOD fragments are `FMassRepresentationFragment` and `FMassRepresentationLODFragment`. Distance collection uses `UMassDistanceLODProcessor` / `UMassLODCollectorProcessor`. Crowd-specific visualization types such as `UMassCrowdVisualizationTrait` and `UMassCrowdVisualizationLODProcessor` exist on both pins.

No official class named `UMassVertexAnimation` or `FMassVertexAnimation` was found in the 5.7.4 or 5.8.4 MassGameplay / MassCrowd trees. Vertex-animation (VAT) on an ISM mesh is a material/mesh content choice on `StaticMeshInstance` representations, not a separate Mass type in these trees. Do not invent a Mass VAT component.

5.8.4 only (forbidden on 5.7.4): instanced skinned-mesh representation types such as `FMassSkinnedMeshInstanceVisualizationMeshDesc`, `UMassUpdateInstancedSkinnedMeshProcessor`, and related `FMassRenderISM*` / `FMassRepresentationAnimationFragment` helpers. MetaHuman Crowd's Mass visualization path is `ue-metahuman-crowds` and exists only on 5.8.4.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `EMassRepresentationType` (`HighResSpawnedActor`, `LowResSpawnedActor`, `StaticMeshInstance`, `None`) | available | available |
| `FMassStaticMeshInstanceVisualizationMeshDesc`, `UMassUpdateISMProcessor`, `UMassVisualizationTrait`, `UMassSimulationLODProcessor` | available | available |
| `UMassVertexAnimation` / `FMassVertexAnimation` | not found | not found |
| `FMassSkinnedMeshInstanceVisualizationMeshDesc`, `UMassUpdateInstancedSkinnedMeshProcessor` | not available | available (5.8-only) |

## Proof

Spawn a budgeted crowd, run headless, and log `CCGS_MASS` with `entities` and `processor_ms`. Write down which `EMassRepresentationType` values were expected at the test camera distance. FAIL if required ISM or actor representations never appear (use official debug cvars such as `mass.debug.Representation` / `mass.debug.RepresentationLOD` when you need a log, after confirming them on this pin), if counts miss the bounds, or if `processor_ms` exceeds the threshold. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Mass representation types or simulation/visualization LOD are configured or proven (ISM vs spawned actors, significance ranges). Do NOT use it for: MetaHuman Crowd asset pipeline (`ue-metahuman-crowds`, 5.8.4 only); writing new processors (`ue-mass-fragments-processors`); the numeric budget gates themselves (`ue-mass-perf-budgets`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the visualization trait, the meshes, the intended `EMassRepresentationType` per distance, and the entity / `processor_ms` thresholds.
3. Author representation only with types present on this pin. On 5.7.4 do not use instanced skinned-mesh 5.8 types. Do not invent a Mass vertex-animation component.
4. Confirm official debug or inspection cvars (`mass.debug.Representation`, `mass.debug.RepresentationLOD`) on this pin before relying on them.
5. Run the headless `CCGS_MASS` proof at a written camera/viewer setup. Record the representation types actually used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use `FMassSkinnedMeshInstanceVisualizationMeshDesc` or `UMassUpdateInstancedSkinnedMeshProcessor` on 5.7.4.
- NEVER invent `UMassVertexAnimation`.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when required representation types did not appear or when counts or time miss the thresholds.

### 4. Definition of Done (evidence required)

- Required evidence: the representation types expected and observed, the trait/mesh list, and a `CCGS_MASS` line with `entities` and `processor_ms` against pre-written thresholds.
- FAIL if required ISM/actor modes did not appear, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Each distance band maps to an official `EMassRepresentationType`
- [ ] ISM meshes use `FMassStaticMeshInstanceVisualizationMeshDesc` on both pins
- [ ] 5.8 skinned-ISM types were not used on 5.7.4
- [ ] No invented Mass vertex-animation class
- [ ] Viewer/camera setup for the LOD test was written down
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Actor and `StaticMeshInstance` representation, ISM update/switch processors, and simulation/visualization LOD types are present. Instanced skinned-mesh Mass types are absent. Live LOD run was not executed in this staging pass. |
| 5.8.4 | The same 5.7 types plus 5.8-only instanced skinned-mesh representation. Live LOD run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: copying a 5.8 MetaHuman or skinned-ISM config into 5.7 will not compile or run. `-nullrhi` can skip rendering so ISM presence cannot be judged.
- 5.8.4: instanced skinned meshes are not the same budget as `StaticMeshInstance`. MetaHuman Crowd visualization belongs to `ue-metahuman-crowds`, not this skill's default path.
- Both pins: `UMassSimulationLODProcessor` and representation LOD can diverge (an entity can simulate at a different LOD than it renders). Mixing those two numbers without saying so invalidates the proof.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MassGameplay / MassCrowd trees on 2026-11-17.
- `MassRepresentationTypes.h` (`EMassRepresentationType`, `FMassStaticMeshInstanceVisualizationMeshDesc`)
- `UMassUpdateISMProcessor`, `UMassVisualizationTrait`, `UMassSimulationLODProcessor` headers under MassGameplay / MassCrowd
<!-- skill-contract:end -->
