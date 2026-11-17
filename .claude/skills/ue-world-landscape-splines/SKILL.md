---
name: ue-world-landscape-splines
description: "MUST use when official Landscape Splines are authored and a CCGS_WORLD SPLINES proof is required. Complements PCG landscape-spline sampling; do not use PCG nodes as a substitute for ULandscapeSplinesComponent."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [level-designer, world-builder, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Level design (official Landscape Spline actors and components). Complements `ue-pcg-landscape-splines` (PCG sampling of a landscape or spline) and `ue-landscape-and-foliage` (terrain create).

# Landscape Splines (control points and segments)

PCG may sample a spline (`ue-pcg-landscape-splines`). This skill authors the Landscape Spline itself.

Official types on both pins:

- `ALandscapeSplineActor`, `ULandscapeSplinesComponent`
- `ULandscapeSplineControlPoint`, `ULandscapeSplineSegment`
- Optional World Partition builder for spline meshes: `UWorldPartitionLandscapeSplineMeshesBuilder` and `ALandscapeSplineMeshesActor` (present in UnrealEd). Use it only when the map is partitioned and spline meshes must be rebuilt; it is not a PCG generate step.

Count spline actors, segments and control points. A PCG graph that only reads a spline does not satisfy this proof.

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`. If the spline-mesh builder requires commandlet rendering, pass `-AllowCommandletRendering` and never `-nullrhi`.

Proof line:

`CCGS_WORLD SPLINES pin=<5.7.4|5.8.4> actors=<int> segments=<int> points=<int>`

FAIL if the line is missing, if `actors` is 0, if `segments` is 0, or if `points` is 0.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Author Landscape Splines on <LANDSCAPE> in map <MAP> as ALandscapeSplineActor with ULandscapeSplineSegment and control points on pin <5.7.4|5.8.4>. Emit CCGS_WORLD SPLINES actors=<int> segments=<int> points=<int> and FAIL if any is 0.`
2. `If <MAP> is World Partitioned and spline meshes need a rebuild, run UWorldPartitionLandscapeSplineMeshesBuilder (never -nullrhi). Do not substitute a PCG spline-sample graph.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Landscape Splines are authored and must emit `CCGS_WORLD SPLINES`. Do NOT use it for: PCG sampling of a landscape or spline (`ue-pcg-landscape-splines`), terrain create (`ue-landscape-and-foliage`), or Landmass brushes (`ue-world-landmass`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the landscape, the intended spline path, and the written minimums for segments and points.
3. Confirm `ALandscapeSplineActor`, `ULandscapeSplinesComponent`, `ULandscapeSplineControlPoint` and `ULandscapeSplineSegment` on this pin. Do not treat a PCG spline sample as these types.
4. Author the spline (lock and ask before writes). If a partitioned map needs spline meshes rebuilt, use `UWorldPartitionLandscapeSplineMeshesBuilder` with honest rendering flags, never `-nullrhi`.
5. Capture `CCGS_WORLD SPLINES`. FAIL if `actors`, `segments` or `points` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER treat a PCG 'data from spline' node as a `ULandscapeSplinesComponent` proof.
- NEVER invent a spline actor class; use `ALandscapeSplineActor`.
- NEVER pass `-nullrhi` to `UWorldPartitionLandscapeSplineMeshesBuilder` when it requires rendering.

### 4. Definition of Done (evidence required)

- Required evidence: the spline actor paths, segment and control-point counts, any builder command and exit code, and a `CCGS_WORLD SPLINES pin=... actors=... segments=... points=...` line.
- FAIL if the line is missing, `actors` is 0, `segments` is 0, or `points` is 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Spline lives on `ALandscapeSplineActor` / `ULandscapeSplinesComponent`
- [ ] `segments>=1` and `points>=1`
- [ ] PCG sampling was not used as a substitute
- [ ] If the WP spline-mesh builder ran, rendering flags were honest
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_WORLD SPLINES` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `ALandscapeSplineActor`, `ULandscapeSplinesComponent`, control points, segments and `UWorldPartitionLandscapeSplineMeshesBuilder` were found. A live spline authoring pass was not executed in this staging pass. |
| 5.8.4 | The same Landscape Spline types and builder are present. A live spline authoring pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a PCG graph that samples an empty landscape is not a spline. Author `ULandscapeSplineSegment` first.
- 5.8.4: the same spline types apply; do not invent a 5.8-only spline class.
- Both pins: `ue-pcg-landscape-splines` remains the PCG sampling skill.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Landscape/Classes/LandscapeInfo.h`, `Engine/Source/Editor/LandscapeEditor/Private/LandscapeSplineSelection.cpp`, `Engine/Source/Editor/UnrealEd/Public/WorldPartition/WorldPartitionLandscapeSplineMeshesBuilder.h`.

<!-- skill-contract:end -->
