---
name: ue-render-nanite-meshes
description: "MUST use when Nanite must be enabled on static meshes and fallback behaviour must be proven with a CCGS_RENDER NANITEMESH line. Complements ue-nanite-foliage; do not use it for experimental Nanite foliage, skinning, assemblies or voxels."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, performance-analyst, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine (official Nanite mesh enablement and fallback). Complements `ue-nanite-foliage` (experimental foliage, skinning, assemblies, voxels) and `ue-cpp-materials-rendering` (C++ HasValidNaniteData notes).

# Nanite static meshes and fallback

`ue-nanite-foliage` owns experimental Nanite foliage, skinning, assemblies and voxels. This skill proves Nanite on ordinary static meshes and records fallback.

Official APIs / CVars on both pins:

- Asset: `UStaticMesh::HasValidNaniteData()`. Component: `UStaticMeshComponent::HasValidNaniteData()` (virtual). Do not call these as if they lived on a generic `UMeshComponent` or `UObject`. Editor-only `IsNaniteEnabled()` is not the runtime proof.
- Fallback mesh: `UStaticMesh::HasNaniteFallbackMesh(EShaderPlatform)` (also declared on the mesh render-data type in `StaticMeshResources.h`). Do not invent a `NaniteFallback` UClass or `r.Nanite.Fallback`.
- Masked materials: `r.Nanite.AllowMaskedMaterials`.
- Translucent materials are not rendered by Nanite; confirm fallback with `UStaticMesh::HasNaniteFallbackMesh` rather than an invented type.
- Related allow switches exist (`r.Nanite.AllowSkinnedMeshes`, `r.Nanite.AllowAssemblies`, `r.Nanite.AllowVoxels`) but those features stay in `ue-nanite-foliage` and must not be required here.

Do not invent `r.Nanite.Fallback`. Do not require 5.7-only Nanite impostor CVars (`r.Nanite.Streaming.Imposters`, `r.Nanite.ImposterMaxPixels`) on 5.8.4. Debug views stay in `ue-render-nanite-debug`.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RENDER NANITEMESH pin=<5.7.4|5.8.4> meshes=<int> nanite=<int> fallback=<int>`

FAIL if the line is missing, if `meshes` is 0, if `nanite` is 0 when Nanite was required, or if experimental foliage/skinning/assemblies were counted as this proof.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable Nanite on static meshes <MESH_LIST> and confirm HasValidNaniteData. Record any translucency fallback. Launch with -RenderOffScreen. Emit CCGS_RENDER NANITEMESH meshes=<int> nanite=<int> fallback=<int> and FAIL if meshes is 0 or required nanite is 0. Do not count Nanite foliage, skinning, assemblies or voxels (ue-nanite-foliage). Do not invent r.Nanite.Fallback.`
2. `Debug views belong in ue-render-nanite-debug.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Nanite must be enabled on static meshes and fallback must be proven with `CCGS_RENDER NANITEMESH`. Do NOT use it for: Nanite foliage, skinning, assemblies or voxels (`ue-nanite-foliage`), or Nanite visualization (`ue-render-nanite-debug`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the static meshes, whether Nanite data is required, and any expected fallback (for example translucent materials).
3. Confirm `UStaticMesh::HasValidNaniteData` (and `UStaticMeshComponent::HasValidNaniteData` if proving a component) plus `r.Nanite.AllowMaskedMaterials` on this pin. Use `UStaticMesh::HasNaniteFallbackMesh` for fallback. Treat a `NaniteFallback` UClass and `r.Nanite.Fallback` as absent. Leave skinned queries (`USkeletalMesh::HasValidNaniteData` / `USkinnedMeshComponent::HasValidNaniteData`) and `r.Nanite.AllowSkinnedMeshes` / `AllowAssemblies` / `AllowVoxels` to `ue-nanite-foliage`.
4. After a lock and "May I write this to [paths]?", enable Nanite on the planned static meshes and record fallback cases. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RENDER NANITEMESH`. FAIL if `meshes` is 0, if `nanite` is 0 when required, or if foliage/skinning/assemblies were counted here.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `r.Nanite.Fallback` or a `NaniteFallback` class.
- NEVER treat Nanite foliage, skinning, assemblies or voxels as this static-mesh proof.
- NEVER require 5.7-only Nanite impostor CVars on 5.8.4.
- NEVER pass `-nullrhi` when proving Nanite meshes.

### 4. Definition of Done (evidence required)

- Required evidence: the mesh paths, `HasValidNaniteData` counts, fallback reasons, and a `CCGS_RENDER NANITEMESH pin=... meshes=... nanite=... fallback=...` line.
- FAIL if the line is missing, `meshes` is 0, `nanite` is 0 when Nanite was required, or experimental foliage/skinning/assemblies were counted as this proof.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Meshes used `UStaticMesh::HasValidNaniteData` (or `UStaticMeshComponent::HasValidNaniteData`); `nanite` matches the plan
- [ ] Fallback (for example translucency) was recorded without invented types
- [ ] Foliage / skinning / assemblies / voxels were not counted here
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_RENDER NANITEMESH` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `HasValidNaniteData` and `r.Nanite.AllowMaskedMaterials` are present. Impostor CVars that are 5.7-only must not be required on 5.8. A live mesh enablement was not executed in this staging pass. |
| 5.8.4 | The same static-mesh Nanite APIs are present. 5.7-only impostor CVars are absent on this pin. A live mesh enablement was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: impostor streaming CVars exist but are not this proof and are 5.7-only.
- 5.8.4: do not require those impostor CVars.
- Both pins: skinned/assembly/voxel work stays in `ue-nanite-foliage`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `UStaticMesh::HasValidNaniteData`; `r.Nanite.AllowMaskedMaterials`.

<!-- skill-contract:end -->
