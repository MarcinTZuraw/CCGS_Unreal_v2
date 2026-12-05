---
name: ue-chaos-destruction
description: "MUST use when official Chaos Destruction is authored or proven with Geometry Collections (UGeometryCollectionComponent, AGeometryCollectionActor, SetEnableDamageFromCollision, CrumbleCluster, ApplyExternalStrain, Fracture plugin). Not Apex."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, engine-programmer, level-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Chaos, Geometry Collection, Field System, Chaos Vehicles, Chaos Cloth, Chaos Flesh, Chaos Caching, PhysicsControl and engine PhysicsAsset trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer / world (Geometry Collection destruction). Complements `ue-physics-chaos` and `ue-dataflow`.

# Chaos Destruction (Geometry Collections)

On both pins the asset is `UGeometryCollection` and the component is `UGeometryCollectionComponent`, with actor `AGeometryCollectionActor`. Runtime damage and clustering APIs confirmed on both pins include `SetEnableDamageFromCollision`, `ApplyExternalStrain`, `ApplyInternalStrain`, `CrumbleCluster`, `CrumbleActiveClusters`, `SetAnchoredByIndex`, `SetAnchoredByBox`, `RemoveAllAnchors`, and `SetRestCollection`. Dataflow on the collection uses `SetDataflowAsset` / `GetDataflowAsset` (graph authoring itself stays in `ue-dataflow`).

The editor fracture tool lives in the official plugin `Fracture` (Beta, `EnabledByDefault` false on both pins). The runtime/editor Geometry Collection plugin is `GeometryCollectionPlugin` (Beta, `EnabledByDefault` false). Enable Beta/Experimental plugins only after sign-off, a lock, and "May I write this to [path]?".

5.8.4 only (forbidden on 5.7.4): `SetLinearDampingPerTransform` and `SetAngularDampingPerTransform` on `UGeometryCollectionComponent`. Do not call them on a 5.7.4 project.

NVIDIA `ApexDestruction` is a separate plugin (`EnabledByDefault` false) and is not the Chaos Geometry Collection path. Do not use it as a substitute in this skill.

Fields that drive strain or anchors are authored with `ue-chaos-fields`. World Partition cell setup stays in `ue-world-partition`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UGeometryCollection`, `UGeometryCollectionComponent`, `AGeometryCollectionActor` | available | available |
| `SetEnableDamageFromCollision`, `CrumbleCluster`, `ApplyExternalStrain` | available | available |
| Plugins `GeometryCollectionPlugin` (Beta, default off), `Fracture` (Beta, default off) | available | available |
| `SetLinearDampingPerTransform`, `SetAngularDampingPerTransform` | not available | available (5.8-only) |
| `ApexDestruction` as the Chaos path | present as a separate non-Chaos plugin | same — do not use as substitute |

## Execution pack (re-checked 2026-11-28)

**Plugin shape.** `GeometryCollectionPlugin` holds editor, Sequencer and Dataflow-node modules (`GeometryCollectionEditor`, `GeometryCollectionTracks`, `GeometryCollectionSequencer`, `GeometryCollectionNodes`, `GeometryCollectionDepNodes`) and depends on `Fracture`, `ChaosSolverPlugin`, `Dataflow`, `PlanarCut`, `GeometryProcessing`, `GeometryDataflow`, `ProceduralMeshComponent` and `EditorScriptingUtilities`. The runtime types themselves live in the engine module `GeometryCollectionEngine` (`Engine/Source/Runtime/Experimental/GeometryCollectionEngine`).

**C++.** Build.cs: `"GeometryCollectionEngine"`, `"Chaos"`, `"ChaosSolverEngine"` (all engine modules on both pins). Gameplay reacts to destruction through the component events, enabled per component with `SetNotifyBreaks`, `SetNotifyRemovals`, `SetNotifyCrumblings` (global variants `SetNotifyGlobalBreaks`, ... for one listener per world):

- `OnChaosBreakEvent` (`FChaosBreakEvent`), `OnChaosRemovalEvent` (`FChaosRemovalEvent`), `OnChaosCrumblingEvent` (`FChaosCrumblingEvent`), `OnChaosPhysicsCollision`.
- Damage: `SetDamageThreshold`, `SetDamageModel`, `SetDamagePropagationData`, `SetUseMaterialDamageModifiers`, `ApplyExternalStrain`, `ApplyInternalStrain`, `CrumbleCluster`, `CrumbleActiveClusters`; fields through `ApplyPhysicsField` / `ApplyKinematicField` (`ue-chaos-fields`).
- State: `IsRootBroken`, `GetRootIndex`, `ResetState`, `FindLeafTransformByLineTrace` (hit to piece index for weapon impacts).
- 5.8.4 only: `GetCurrentTransforms`, `GetCurrentTransformsFromIndices`, `SetLinearDampingPerTransform`, `SetAngularDampingPerTransform`, `SetNotifyTrailings`, `SetNotifyGlobalTrailings`.

**Blueprint.** All functions above are Blueprint-callable on both pins (5.8-only ones only on 5.8.4). Bind the Chaos events on the component; spawn VFX/SFX pairs from the break and crumble events (`ue-vfx-audio-loop`), never from a per-frame poll.

**Data (asset `UGeometryCollection`, same on both pins).** Damage: `DamageModel`, `DamageThreshold`, `bUseSizeSpecificDamageThreshold`, `bUseMaterialDamageModifiers`, `DamagePropagationData`. Clustering: `EnableClustering`, `MaxClusterLevel`, `ClusterConnectionType`, `bAutomaticCrumblePartialClusters`. Collision: `CollisionType`, `MaximumCollisionParticles`, `SizeSpecificData`. Cost: `EnableNanite`, `bEnableNaniteFallback`, `AutoInstanceMeshes`, `bRemoveOnMaxSleep`, `RemovalDuration`, `bScaleOnRemoval`. Thresholds and removal times come from the game design document and the perf budget (`ue-chaos-perf-budgets`).

**Source mesh.** The unfractured mesh comes from `SourceArt` (Blender in CCGS) through `ue-import-interchange`; fracture happens in the editor Fracture mode or a Dataflow graph (`ue-dataflow`), not in the DCC, so pieces stay a Geometry Collection.

**Python (editor, needs `PythonScriptPlugin` enabled in the project; allowlisted in `Q-ARCHITECTURE-002`).** Audit only: list `unreal.GeometryCollection` assets and report `damage_threshold`, `enable_nanite`, `remove_on_max_sleep` per asset against the budget, through `python tools/ue_run.py python --script <file>`. No fracturing from Python in this skill.

**Test.** No dedicated GeometryCollection automation test was identified in this check; the project functional test below is the runtime evidence.

**Genre profiles.** `fps` (cover and wall breach: strain from weapon hits via `FindLeafTransformByLineTrace`), `sandbox_building` (player structures: anchors with `SetAnchoredByBox`, size-specific thresholds), `survival_horror` (scripted breaks: `CrumbleCluster` from a trigger), `racing` (roadside props: collision damage, removal on sleep), `tpp_action` and `action_adventure` (set-piece collapse driven by fields). Destruction in multiplayer needs a replication review (`ue-replication-specialist`) before use.

## Proof

Place a Geometry Collection, run a written break or crumble, and log `CCGS_CHAOS pin=<5.7.4|5.8.4> bodies=<int> time_ms=<float>`. `bodies` is the official piece/cluster/component count written in the plan (for example a sourced cluster crumble count or a component tally, not a guessed `GetNumPieces`). `time_ms` is `STATGROUP_GeometryCollection` / `STATGROUP_Chaos` or a named wall-clock. FAIL if required clusters never crumble, if counts or time miss the thresholds, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Chaos Geometry Collections are fractured, damaged, clustered, or proven at runtime. Do NOT use it for: collision channel setup (`ue-physics-chaos`); Dataflow graph authoring (`ue-dataflow`); Field System setup (`ue-chaos-fields`); using Apex Destruction as if it were Chaos.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the Geometry Collection asset, the component/actor, the intended break or crumble, and the `bodies` / `time_ms` thresholds.
3. Confirm `GeometryCollectionPlugin` and, if fracturing in editor, the `Fracture` plugin on this pin. Enable them only after sign-off, a lock, and "May I write this to [path]?".
4. Drive damage with official component APIs present on this pin. On 5.7.4 do not call `SetLinearDampingPerTransform` or `SetAngularDampingPerTransform`. Do not use Apex Destruction.
5. Run the headless `CCGS_CHAOS` proof and record the official piece/cluster/component count.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call `SetLinearDampingPerTransform` or `SetAngularDampingPerTransform` on 5.7.4.
- NEVER substitute `ApexDestruction` for Geometry Collections.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when required clusters did not crumble or when the `CCGS_CHAOS` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the Geometry Collection asset/component, official evidence of the written break or crumble, and a `CCGS_CHAOS` line with `bodies` and `time_ms` against pre-written thresholds.
- FAIL if the break/crumble has no official evidence, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Asset and component are official Geometry Collection types
- [ ] Fracture/GeometryCollection plugins had sign-off when enabled
- [ ] 5.8-only per-transform damping was not used on 5.7.4
- [ ] Apex Destruction was not used as the Chaos path
- [ ] Piece/cluster count came from a written official source
- [ ] Gameplay reacts through `OnChaosBreakEvent` / `OnChaosCrumblingEvent` with notify flags set, not by polling
- [ ] Damage thresholds and removal settings in the asset match the written budget
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official Geometry Collection types, strain/crumble/anchor APIs, and the Beta Fracture / GeometryCollection plugins are present. Per-transform damping setters are absent. A live destruction run was not executed in this staging pass. |
| 5.8.4 | The same official types plus 5.8-only per-transform damping setters. A live run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can skip rendering so a crumbled cluster is not visible in a capture, even when simulation ran. Do not call the 5.8 damping setters.
- 5.8.4: `SetLinearDampingPerTransform` is not a substitute for `SetEnableDamageFromCollision`. Using it without writing it down makes a 5.7 comparison invalid.
- Both pins: `CrumbleCluster` needs a valid cluster index. Crumbling an already-released root without recording `GetRootIndex` makes the proof unrepeatable. `SetDataflowAsset` does not evaluate the graph; that is `ue-dataflow`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 GeometryCollectionEngine, GeometryCollectionPlugin, and Fracture trees on 2026-11-17.
- `GeometryCollectionComponent.h`, `GeometryCollectionObject.h`, `GeometryCollectionActor.h`
<!-- skill-contract:end -->
