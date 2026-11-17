---
name: ue-onlgeo-mesh-boolean-remesh
description: "MUST use when official Geometry Script mesh booleans or uniform remesh must be applied and a CCGS_ONLGEO BOOLEAN proof is required. Use ApplyMeshBoolean and ApplyUniformRemesh; do not invent UGeometryScriptLibrary_RemeshFunctions or ApplyRemesh."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, engine-programmer, ue-blueprint-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (OnlineSubsystem, Online Services, OnlineServicesEOS, Geometry Scripting, Modeling Tools Editor Mode, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools (official Geometry Script boolean and remeshing libraries). Complements `ue-onlgeo-dynamic-mesh-bp-python` (how to host UDynamicMesh) and `ue-onlgeo-procedural-props`.

# Mesh booleans and remesh

Dynamic-mesh hosting stays in `ue-onlgeo-dynamic-mesh-bp-python`. This skill proves boolean and remesh operations.

Official APIs on both pins:

- `UGeometryScriptLibrary_MeshBooleanFunctions::ApplyMeshBoolean` (`MeshBooleanFunctions.cpp`)
- `UGeometryScriptLibrary_RemeshingFunctions::ApplyUniformRemesh` (`MeshRemeshFunctions.cpp`)

Do not invent `UGeometryScriptLibrary_RemeshFunctions`, `ApplyRemesh`, or `ApplyMeshBoolean_List`. Those names were not found. `RemeshMesh` appears as an internal op (`FRemeshMeshOp`); the Blueprint/Python entry is `ApplyUniformRemesh`.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_ONLGEO BOOLEAN pin=<5.7.4|5.8.4> booleans=<int> remesh=<int>`

FAIL if the line is missing, if `booleans + remesh` is 0, or if `UGeometryScriptLibrary_RemeshFunctions` / `ApplyRemesh` / `ApplyMeshBoolean_List` was invented.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run UGeometryScriptLibrary_MeshBooleanFunctions::ApplyMeshBoolean and/or UGeometryScriptLibrary_RemeshingFunctions::ApplyUniformRemesh on UDynamicMesh assets. Emit CCGS_ONLGEO BOOLEAN booleans=<int> remesh=<int> and FAIL if the sum is 0. Do not invent UGeometryScriptLibrary_RemeshFunctions, ApplyRemesh, or ApplyMeshBoolean_List.`
2. `Do not use this run as a written millisecond budget (ue-onlgeo-geo-perf).`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Geometry Script booleans or uniform remesh must be applied and emit `CCGS_ONLGEO BOOLEAN`. Do NOT use it for: primitive authoring alone (`ue-onlgeo-procedural-props`) or inventing `ApplyRemesh`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the target and tool `UDynamicMesh` objects, whether a boolean, a remesh, or both are required, and the official function names.
3. Confirm `ApplyMeshBoolean` on `UGeometryScriptLibrary_MeshBooleanFunctions` and `ApplyUniformRemesh` on `UGeometryScriptLibrary_RemeshingFunctions`. Treat `UGeometryScriptLibrary_RemeshFunctions`, `ApplyRemesh` and `ApplyMeshBoolean_List` as absent.
4. After a lock and "May I write this to [paths]?", run the operations. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_ONLGEO BOOLEAN`. FAIL if `booleans + remesh` is 0 or an unsourced function name was used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_ONLGEO` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UGeometryScriptLibrary_RemeshFunctions`, `ApplyRemesh` or `ApplyMeshBoolean_List`.
- NEVER count a primitive append alone as a boolean or remesh.
- NEVER pass `-nullrhi` when evaluating GPU-visible mesh work in the editor.

### 4. Definition of Done (evidence required)

- Required evidence: the official functions used, boolean and remesh counts, output mesh paths, and a `CCGS_ONLGEO BOOLEAN pin=... booleans=... remesh=...` line.
- FAIL if the line is missing, `booleans + remesh` is 0, or an unsourced remesh/boolean function name was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Booleans used `UGeometryScriptLibrary_MeshBooleanFunctions::ApplyMeshBoolean`
- [ ] Remesh used `UGeometryScriptLibrary_RemeshingFunctions::ApplyUniformRemesh`
- [ ] `booleans+remesh>=1`
- [ ] Invented remesh/boolean names were not used
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_ONLGEO BOOLEAN` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `ApplyMeshBoolean` and `ApplyUniformRemesh` were found on the official libraries. Invented remesh library names were not found. A live boolean/remesh run was not executed in this staging pass. |
| 5.8.4 | The same boolean and remesh functions are present. A live boolean/remesh run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the official remesh library name is `RemeshingFunctions`, not `RemeshFunctions`.
- Both pins: millisecond budgets belong in `ue-onlgeo-geo-perf`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `MeshBooleanFunctions.cpp` (`ApplyMeshBoolean`); `MeshRemeshFunctions.cpp` (`ApplyUniformRemesh` on `UGeometryScriptLibrary_RemeshingFunctions`).

<!-- skill-contract:end -->
