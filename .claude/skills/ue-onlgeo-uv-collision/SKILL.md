---
name: ue-onlgeo-uv-collision
description: "MUST use when official Geometry Script UVs or collision must be generated on a mesh and a CCGS_ONLGEO UVCOL proof is required. Use MeshUVFunctions and CollisionFunctions; do not invent CopyCollisionToStaticMesh."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, engine-programmer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (OnlineSubsystem, Online Services, OnlineServicesEOS, Geometry Scripting, Modeling Tools Editor Mode, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools (official Geometry Script UV and collision libraries). Complements `ue-onlgeo-procedural-props` (mesh authoring) and `ue-onlgeo-dynamic-mesh-bp-python`.

# UV and collision generation

Prop authoring stays in `ue-onlgeo-procedural-props`. This skill proves UV and/or collision generation.

Official UV APIs on both pins (`UGeometryScriptLibrary_MeshUVFunctions`):

- `SetMeshUVsFromPlanarProjection`
- `SetMeshUVsFromBoxProjection`
- `SetMeshUVsFromCylinderProjection`
- `RecomputeMeshUVs`
- `CopyMeshToMeshUVLayer` / `CopyMeshUVLayerToMesh` / `SetMeshUVElementPosition`

Official collision APIs on both pins (`UGeometryScriptLibrary_CollisionFunctions`):

- `GenerateCollisionFromMesh`
- `SetStaticMeshCollisionFromMesh`
- `SetStaticMeshCollisionFromComponent`
- `SetStaticMeshCustomComplexCollision`
- `GetSimpleCollisionShapeCount`

`UGeometryScriptLibrary_MeshPrimitiveFunctions` also has `AppendSimpleCollisionShapes` and several `Append*WithCollision` helpers; they may supplement, but do not invent `CopyCollisionToStaticMesh` (absent). `AppendSimpleCollision` as a bare name was not the official CollisionFunctions entry; use `AppendSimpleCollisionShapes` or `GenerateCollisionFromMesh` / `SetStaticMeshCollisionFromMesh`.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_ONLGEO UVCOL pin=<5.7.4|5.8.4> uv=<int> collision=<int>`

FAIL if the line is missing, if the required channel (`uv` and/or `collision`) is 0, or if `CopyCollisionToStaticMesh` was invented.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, generate UVs with SetMeshUVsFromPlanarProjection (or Box/Cylinder) and/or collision with GenerateCollisionFromMesh or SetStaticMeshCollisionFromMesh. Emit CCGS_ONLGEO UVCOL uv=<int> collision=<int> and FAIL if a required channel is 0. Do not invent CopyCollisionToStaticMesh.`
2. `Do not treat this as a procedural-prop primitive count (ue-onlgeo-procedural-props).`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Geometry Script UVs or collision must be generated and emit `CCGS_ONLGEO UVCOL`. Do NOT use it for: primitive-only prop assembly (`ue-onlgeo-procedural-props`) or inventing `CopyCollisionToStaticMesh`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the mesh asset, whether UVs, collision, or both are required, and the official function names.
3. Confirm `UGeometryScriptLibrary_MeshUVFunctions` and `UGeometryScriptLibrary_CollisionFunctions` on this pin. Treat `CopyCollisionToStaticMesh` as absent. Prefer `SetStaticMeshCollisionFromMesh` / `GenerateCollisionFromMesh` over invented names.
4. After a lock and "May I write this to [paths]?", generate the UVs and/or collision. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_ONLGEO UVCOL`. FAIL if a required channel is 0 or `CopyCollisionToStaticMesh` was invented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_ONLGEO` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `CopyCollisionToStaticMesh`.
- NEVER invent an unsourced UV projection name; use the official `SetMeshUVsFrom*Projection` functions.
- NEVER report PASS when the planned UV or collision channel is 0.
- NEVER pass `-nullrhi` when writing collision or UV data in the editor.

### 4. Definition of Done (evidence required)

- Required evidence: the official UV and/or collision functions used, counts, output paths, and a `CCGS_ONLGEO UVCOL pin=... uv=... collision=...` line.
- FAIL if the line is missing, a required `uv` or `collision` count is 0, or `CopyCollisionToStaticMesh` was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] UVs used official `UGeometryScriptLibrary_MeshUVFunctions` (for example `SetMeshUVsFromPlanarProjection`)
- [ ] Collision used official `UGeometryScriptLibrary_CollisionFunctions` (for example `GenerateCollisionFromMesh` or `SetStaticMeshCollisionFromMesh`)
- [ ] Required channels are non-zero
- [ ] `CopyCollisionToStaticMesh` was not invented
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_ONLGEO UVCOL` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official UV projection and collision functions were found. `CopyCollisionToStaticMesh` was not found. A live UV/collision bake was not executed in this staging pass. |
| 5.8.4 | The same UV and collision functions are present. `CopyCollisionToStaticMesh` remains absent. A live UV/collision bake was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `SetStaticMeshCollisionFromComponent` is official and distinct from the missing `CopyCollisionToStaticMesh`.
- Both pins: a primitive `Append*WithCollision` helper may supplement, not replace, a planned `SetStaticMeshCollisionFromMesh` write.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `MeshUVFunctions.h`; `CollisionFunctions.h`.

<!-- skill-contract:end -->
