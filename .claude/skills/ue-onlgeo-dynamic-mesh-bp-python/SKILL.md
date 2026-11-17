---
name: ue-onlgeo-dynamic-mesh-bp-python
description: "MUST use when Geometry Script dynamic-mesh work runs from Blueprint or Editor Python with a CCGS_ONLGEO DYNMESH line (UDynamicMesh, UGeometryScriptLibrary_*). Not for PCG, FastGeo, UMG, World Partition or Niagara Python hosts."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ue-blueprint-specialist, tools-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (OnlineSubsystem, Online Services, OnlineServicesEOS, Geometry Scripting, Modeling Tools Editor Mode, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools / Blueprint (official Geometry Script libraries). Complements `ue-pie-python` (PIE host only), `ue-pcg-framework` (PCG, including PCGGeometryScriptInterop), and `ue-fast-geometry-streaming`.

# Dynamic mesh in Blueprint and Editor Python

PCG, Fast Geometry Streaming and PIE-session hosting stay in their own skills. This skill is Geometry Script on `UDynamicMesh`.

Plugin `GeometryScripting` (FriendlyName Geometry Script) is official, not beta/experimental. It has no `EnabledByDefault` key; enable it explicitly. It exposes Blueprint/Python libraries for creating and editing meshes.

Official types on both pins:

- `UDynamicMesh`, `UDynamicMeshComponent`
- Function libraries `UGeometryScriptLibrary_*` (for example `MeshPrimitiveFunctions`, `MeshBooleanFunctions`, `RemeshingFunctions`, `MeshUVFunctions`, `CollisionFunctions`, `SceneUtilityFunctions`, `StaticMeshFunctions`)
- Asset copies: `UGeometryScriptLibrary_StaticMeshFunctions` (`ScriptName` `GeometryScript_AssetUtils`): `CopyMeshFromStaticMesh`, `CopyMeshToStaticMesh`

Editor Python should call these official libraries (enable the plugin first). Do not invent `UDynamicMeshBase`. Do not require 5.8-only `UGeometryScriptLibrary_MeshWeightMapFunctions` on 5.7.4.

Do not count UMG StringTable, World Partition, Water, Landscape or Niagara asset queries as this proof (`ue-ui-python-validation`, `ue-world-python-validation`, `ue-nianet-niagara-python`).

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`. Python host may use `-ExecutePythonScript`.

Proof line:

`CCGS_ONLGEO DYNMESH pin=<5.7.4|5.8.4> meshes=<int> scripts=<int>`

FAIL if the line is missing, if `meshes` is 0, if the script only queried non-geometry UI/world/Niagara types, or if `UGeometryScriptLibrary_MeshWeightMapFunctions` was required on 5.7.4.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable GeometryScripting and build or edit a UDynamicMesh from Blueprint or Editor Python (-ExecutePythonScript, -RenderOffScreen). Use official UGeometryScriptLibrary_* functions (for example CopyMeshFromStaticMesh / AppendBox / CopyMeshToStaticMesh). Emit CCGS_ONLGEO DYNMESH meshes=<int> scripts=<int> and FAIL if meshes is 0 or the script queried UMG, World Partition or Niagara types. Do not require UGeometryScriptLibrary_MeshWeightMapFunctions on 5.7.4.`
2. `Do not use this as a PCG or FastGeo proof.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Geometry Script dynamic-mesh work must be run from Blueprint or Editor Python and emit `CCGS_ONLGEO DYNMESH`. Do NOT use it for: PCG (`ue-pcg-framework`), FastGeo (`ue-fast-geometry-streaming`), PIE hosting (`ue-pie-python`), or UMG/World/Niagara Python hosts.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether the work is Blueprint or Editor Python, the `UDynamicMesh` assets or components, and the official `UGeometryScriptLibrary_*` functions to call.
3. Confirm plugin `GeometryScripting` and `UDynamicMesh` / the named libraries on this pin. Treat `UDynamicMeshBase` as absent. Treat `UGeometryScriptLibrary_MeshWeightMapFunctions` as 5.8-only. Do not query UMG, World Partition or Niagara types here.
4. After a lock and "May I write this to [paths]?", run the Blueprint or Editor Python (`-ExecutePythonScript` if used). On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_ONLGEO DYNMESH`. FAIL if `meshes` is 0, if the script only queried UI/world/Niagara types, or if the 5.8-only weight-map library was required on 5.7.4.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_ONLGEO` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UDynamicMeshBase` or a Lightweight/Flipbook Niagara type in this script.
- NEVER require `UGeometryScriptLibrary_MeshWeightMapFunctions` on 5.7.4 (5.8-only).
- NEVER treat a UMG, World Partition, Water, Landscape or Niagara Python query as this proof.
- NEVER pass `-nullrhi` to the Editor Python or Blueprint host.

### 4. Definition of Done (evidence required)

- Required evidence: the Blueprint or Python path, the official Geometry Script types called, mesh counts, and a `CCGS_ONLGEO DYNMESH pin=... meshes=... scripts=...` line.
- FAIL if the line is missing, `meshes` is 0, the script only queried non-geometry UI/world/Niagara types, or `UGeometryScriptLibrary_MeshWeightMapFunctions` was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Work used `UDynamicMesh` and official `UGeometryScriptLibrary_*` functions
- [ ] `meshes>=1`
- [ ] UMG / World Partition / Niagara queries were not the proof
- [ ] `MeshWeightMapFunctions` was not required on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_ONLGEO DYNMESH` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `GeometryScripting` is present (not beta; `EnabledByDefault` unset). `UDynamicMesh` and the listed libraries are present. `UGeometryScriptLibrary_MeshWeightMapFunctions` is absent on this pin. A live Blueprint/Python run was not executed in this staging pass. |
| 5.8.4 | The same Geometry Script types are present. `UGeometryScriptLibrary_MeshWeightMapFunctions` exists on 5.8.4 and must not be required on 5.7.4. A live Blueprint/Python run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: do not call MeshWeightMapFunctions.
- 5.8.4: that library is optional and must not be back-ported as a 5.7 requirement.
- Both pins: PCGGeometryScriptInterop is a PCG interop plugin, not this proof.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- Plugin `GeometryScripting`; `UDynamicMesh`; `UGeometryScriptLibrary_StaticMeshFunctions` (`CopyMeshFromStaticMesh`, `CopyMeshToStaticMesh`).

<!-- skill-contract:end -->
