---
name: plugin-pcgex-paths-clipper2
description: "MUST use when PCGEx edits paths or polygons: resample, smooth, subdivide, offset, bevel, shrink, split, path to spline, and Clipper2 boolean, offset, rect clip, decompose and triangulate. Covers projection and closed/open ends."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, world-builder, level-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin PCGExtendedToolkit (MIT) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [PCGExtendedToolkit]
  plugin_licence: MIT
  skill_licence: wlasny_PP
  roles: [tools, designer]
  content_kinds: [level, config]
  engine_574: "plugin installed (0.77.1); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (0.77.2); workflow NOT ASSESSED until run"
  trigger_keywords: ["PCGEx", "paths", "resample", "smooth", "offset path", "Clipper2", "polygon boolean", "spline"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PCGExtendedToolkit`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5`. The source plugin is MIT-licensed (its LICENSE file is in the plugin folder; keep the copyright and permission notice with any copied portion). This skill is our own text (`wlasny_PP`), written from scratch; no plugin code is copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PCGEx: path operations and Clipper2 polygon booleans/offsets

PCGEx treats ordered point sets as paths and gives a full toolbox to clean them, plus Clipper2-based 2D polygon booleans and offsets for plots, roads and borders. PCGEx is MIT-licensed (Copyright (c) 2025 Timothé Lapetite, LICENSE in the plugin folder; Fab and GitHub distribution). It depends on the engine plugins PCG, GeometryScripting and PCGGeometryScriptInterop.

## What the plugin contains (read-only analysis)

- Path nodes (`PCGExElementsPaths`): `ResamplePath` (`Mode` Sweep, `ResolutionMode` Distance, `SampleLength` 100, `bRedistributeEvenly`), `Smooth` (`SmoothingMethod`, `SmoothingAmount`, `bPreserveStart`/`End`), `Subdivide`, `OffsetPath`, `BevelPath`, `ShrinkPath`, `SplitPath`, `FuseCollinear`, `PathCrossings`, `PathStitch`, `CreateSpline`, `SplineToPath`, `PathSplineMeshSimple`, `WriteTangents`.
- Clipper2 nodes (`PCGExElementsClipper2`): `UPCGExClipper2BooleanSettings` (`Operation` Union by default, `FillRule` NonZero, `bUseOperandPin`, `ProjectionDetails`), `UPCGExClipper2OffsetSettings` (`Offset` 10, `Iterations`, `JoinType` Round, `MiterLimit` 2, `EndTypeClosed` Polygon, `EndTypeOpen` Round), `Clipper2RectClip`, `Clipper2Decompose`, `Clipper2Volume`; `Clipper2Triangulate` in `PCGExElementsTopology`.
- Many numeric inputs use the "input shorthand" structs, accepting either a constant or an attribute selector (for example `@Last`).
- Deprecated fields remain on several settings (`Resolution_DEPRECATED`, `InfluenceConstant_DEPRECATED`); the shorthand inputs replace them.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Splines or paths from pathfinding need cleaning before meshing.
- Plots, sidewalks or borders are built with polygon union, difference or offsets.

## When not to use

vanilla spline sampling (`ue-pcg-landscape-splines`), cluster work (`plugin-pcgex-cluster-building`).

## Workflow

1. Decide whether each path is closed or open and keep that flag consistent; Clipper2 end types differ for closed and open paths.
2. Set projection details for Clipper2 nodes so 3D paths are flattened on the intended plane.
3. Clean paths in a fixed order: fuse collinear, resample to a known length, smooth, then offset or bevel.
4. Use boolean union/difference with explicit fill rules; use the operand pin when one set cuts another.
5. Convert to splines last (`CreateSpline`) and check tangents before spawning spline meshes.
6. Record point counts and a screenshot or debug capture per stage.

## Verify

- Debug captures per stage with point counts; boolean results have no self-intersections.
- Spline meshes along the result show no flipped tangents.

## Gotchas found in the plugin

- Wrong fill rule yields holes or filled holes.
- Offsets on open paths use the open end type, not the closed one.
- Resampling before fusing collinear points wastes points.
- Deprecated fields are ignored when the shorthand input is set.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/` (read-only; never copied into the project)

## Related skills

- `ue-pcg-landscape-splines`
- `plugin-pcgex-pathfinding`
- `ue-pcg-mesh-instancing`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PCGEx path or Clipper2 polygon nodes are used. Do NOT use it for: vanilla spline sampling (`ue-pcg-landscape-splines`), cluster work (`plugin-pcgex-cluster-building`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Fix closed/open per path.
3. Set Clipper2 projection.
4. Clean in a fixed order.
5. Run booleans with explicit fill rules.
6. Convert to splines last and record counts.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PCGEx (PCG Extended Toolkit) is installed for both pins (0.77.1 on 5.7.4, 0.77.2 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER feed 3D paths to Clipper2 without projection settings.
- NEVER mix closed and open semantics in one boolean.
- NEVER mesh paths before smoothing and resampling.
- NEVER copy PCGEx source into P.P. without keeping its MIT notice.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the stage list with settings, point counts per stage, and captures of boolean and offset results.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Closed/open fixed
- [ ] Projection set
- [ ] Fixed cleaning order
- [ ] Fill rules explicit
- [ ] Spline tangents checked

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: input shorthand values default to a named attribute; when it is missing the constant is used silently. Check the attribute exists.
- 5.8.4: same node set on 0.77.2; extra Niagara and skinned-mesh collections exist only there.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PCGExtendedToolkit tagged `MIT`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
<!-- skill-contract:end -->
