---
name: ue-world-procedural-foliage
description: "MUST use when official Procedural Foliage volumes or spawners are simulated and a CCGS_WORLD PFFOLIAGE proof is required. Do not use it for painted foliage, Procedural Vegetation Editor, or Nanite foliage."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, world-builder, level-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Systems / world (official Procedural Foliage volume simulation). Complements `ue-landscape-and-foliage` (painted foliage), `ue-procedural-vegetation` (PVE), `ue-nanite-foliage`, and `ue-pcg-framework`.

# Procedural Foliage volumes and spawners

Painted Static Mesh / Actor Foliage stays in `ue-landscape-and-foliage`. Procedural Vegetation Editor stays in `ue-procedural-vegetation`. This skill is the older official Procedural Foliage pipeline in the Foliage module (no separate plugin).

Official types on both pins:

- `AProceduralFoliageVolume`, `UProceduralFoliageComponent`, `UProceduralFoliageSpawner`
- Instance struct `FProceduralFoliageInstance`
- Editor library `UProceduralFoliageEditorLibrary`: `ResimulateProceduralFoliageVolumes`, `ResimulateProceduralFoliageComponents`, `ClearProceduralFoliageVolumes`, `ClearProceduralFoliageComponents`
- Related (do not count as this proof unless the volume produced them): `UFoliageType_InstancedStaticMesh`, `AInstancedFoliageActor`

Simulate via the official library (or `CreateProceduralFoliageInstances` on the spawner). Count volumes and resulting instances.

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_WORLD PFFOLIAGE pin=<5.7.4|5.8.4> volumes=<int> instances=<int>`

FAIL if the line is missing, if `volumes` is 0, or if `instances` is 0 after a required resimulate.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Place AProceduralFoliageVolume with UProceduralFoliageSpawner on map <MAP> and resimulate via UProceduralFoliageEditorLibrary::ResimulateProceduralFoliageVolumes on pin <5.7.4|5.8.4>. Emit CCGS_WORLD PFFOLIAGE volumes=<int> instances=<int> and FAIL if volumes is 0 or instances is 0 after resimulate.`
2. `Clear then resimulate procedural foliage on <MAP>. Do not paint foliage, do not open Procedural Vegetation Editor, and do not use PCG scatter as a substitute.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Procedural Foliage volumes or spawners are simulated and must emit `CCGS_WORLD PFFOLIAGE`. Do NOT use it for: painted foliage (`ue-landscape-and-foliage`), Procedural Vegetation Editor (`ue-procedural-vegetation`), Nanite foliage (`ue-nanite-foliage`), or PCG scatter (`ue-pcg-framework`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the volume set, the `UProceduralFoliageSpawner` / foliage types, and the written instance minimum.
3. Confirm `AProceduralFoliageVolume`, `UProceduralFoliageSpawner`, `UProceduralFoliageComponent` and `UProceduralFoliageEditorLibrary` on this pin. Do not use PVE or painted foliage as substitutes.
4. After a lock and "May I write this to [paths]?", resimulate with `ResimulateProceduralFoliageVolumes` (or the component overload). On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_WORLD PFFOLIAGE`. FAIL if `volumes` is 0, or if `instances` is 0 after a required resimulate.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER treat painted foliage, PVE graphs, or Nanite foliage assemblies as this proof.
- NEVER invent a Procedural Foliage plugin name; these types live in the Engine Foliage module.
- NEVER skip the official resimulate / clear library when the plan requires a fresh simulation.

### 4. Definition of Done (evidence required)

- Required evidence: the volume and spawner paths, the resimulate call, instance count, and a `CCGS_WORLD PFFOLIAGE pin=... volumes=... instances=...` line.
- FAIL if the line is missing, `volumes` is 0, or `instances` is 0 after a required resimulate.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Volumes are `AProceduralFoliageVolume` with a `UProceduralFoliageSpawner`
- [ ] Resimulate used `UProceduralFoliageEditorLibrary`
- [ ] `volumes>=1`; required `instances` meets the plan
- [ ] PVE / painted / Nanite-foliage / PCG scatter were not substituted
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_WORLD PFFOLIAGE` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `AProceduralFoliageVolume`, `UProceduralFoliageSpawner`, `UProceduralFoliageComponent`, `FProceduralFoliageInstance` and `UProceduralFoliageEditorLibrary` were found. A live resimulate was not executed in this staging pass. |
| 5.8.4 | The same Procedural Foliage types are present. A live resimulate was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: painting instances in Foliage mode does not increment this `instances` count honestly; resimulate the volume.
- 5.8.4: do not substitute a 5.8 PVE Grower graph for `AProceduralFoliageVolume`.
- Both pins: PCG scatter remains `ue-pcg-framework`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Foliage/Public/ProceduralFoliageVolume.h`, `ProceduralFoliageComponent.h`, `ProceduralFoliageInstance.h`, `Engine/Source/Editor/FoliageEdit/Public/ProceduralFoliageEditorLibrary.h`.

<!-- skill-contract:end -->
