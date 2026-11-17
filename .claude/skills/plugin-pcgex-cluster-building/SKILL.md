---
name: plugin-pcgex-cluster-building
description: "MUST use when PCGEx turns PCG points into connected clusters: Delaunay/Voronoi/convex-hull/dual diagrams, Connect Points with probes, Mesh/Path to Clusters, Fuse and Sanitize. Covers the Vtx/Edges data contract."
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
  trigger_keywords: ["PCGEx", "cluster", "Delaunay", "Voronoi", "Connect Points", "probe", "Vtx Edges", "graph from points"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PCGExtendedToolkit`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5`. The source plugin is MIT-licensed (its LICENSE file is in the plugin folder; keep the copyright and permission notice with any copied portion). This skill is our own text (`wlasny_PP`), written from scratch; no plugin code is copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PCGEx: building clusters (Vtx/Edges graphs) from points

PCGEx represents a graph as two linked PCG data sets: points on the `Vtx` pin and edge points on the `Edges` pin, bound together by internal tags. Every cluster node in the toolkit expects that pair. This skill covers how to create clusters, keep them valid and hand them to later nodes. PCGEx is MIT-licensed (Copyright (c) 2025 Timothé Lapetite, LICENSE in the plugin folder; Fab and GitHub distribution). It depends on the engine plugins PCG, GeometryScripting and PCGGeometryScriptInterop.

## What the plugin contains (read-only analysis)

- `PCGExCore/Public/Clusters/PCGExClusterCommon.h`: pin labels `Vtx` and `Edges` (`SourceVerticesLabel`, `SourceEdgesLabel`), vertex tag built from the `PCGEx` prefix (`Tag_PCGExVtx`).
- Diagram builders (`PCGExElementsClustersDiagrams`): `UPCGExBuildDelaunayGraphSettings` (`bUrquhart`, `bOutputSites`, `bMarkHull`, `HullAttributeName` default `bIsOnHull`), `BuildDelaunayGraph2D`, `BuildVoronoiGraph`/`2D`, `BuildConvexHull`/`2D`, `BuildDualGraph`, `BuildCellDiagram`.
- Probing (`PCGExElementsProbing`): `UPCGExConnectPointsSettings` (`bPreventCoincidence`, `CoincidenceTolerance` 0.001, `bProjectPoints`) with probe providers such as Closest, KNN, Direction, Chain, Theta, Spanner, DBSCAN, Hub-Spoke, Gradient Flow.
- Other builders in `PCGExElementsClusters`: `MeshToClusters`, `PathToClusters`, `BuildCustomGraph`, `CopyClustersToPoints`, `FuseClusters` (point/point, point/edge and edge/edge intersections with blending), `SanitizeClusters`, `MakeClustersUnique`, `PackClusters`/`UnpackClusters`.
- Every builder carries `FPCGExGraphBuilderDetails GraphBuilderDetails` that controls pruning of small or invalid clusters.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Road, cave, room or network layouts need explicit connections between points.
- A graph must be built once and reused by refine, pathfinding or flood-fill nodes.

## When not to use

vanilla PCG scattering and filters (`ue-pcg-graph-authoring`), edge refinement (`plugin-pcgex-cluster-refine`), pathfinding (`plugin-pcgex-pathfinding`).

## Workflow

1. Choose the builder by intent: Delaunay or its Urquhart variant for organic networks, Voronoi for cell regions, convex hull for outlines, Connect Points with probes for rule-based links, Mesh/Path to Clusters when geometry already exists.
2. Keep `Vtx` and `Edges` outputs wired together into the next PCGEx node; never feed only one of them or mix pairs from different builders.
3. Set the 2D variants (or `bProjectPoints` with projection details) for terrain-following layouts so height noise does not break triangulation.
4. Tune `GraphBuilderDetails` to drop clusters below a minimum size and keep the output deterministic for the same seed and input order.
5. After merging graphs or moving points, run `FuseClusters` (with the intersection types you need) and then `SanitizeClusters` before any analysis node.
6. Inspect the result with the PCG debug view and count vertices and edges per cluster; write the counts in the evidence.

## Verify

- PCG debug capture shows the expected number of clusters, vertices and edges for a fixed seed, twice in a row.
- No downstream PCGEx node logs a missing or mismatched Vtx/Edges pair.

## Gotchas found in the plugin

- Feeding `Vtx` without its matching `Edges` breaks every cluster node.
- 3D Delaunay on noisy terrain produces vertical edges; use the 2D builder.
- Coincident points create degenerate edges unless coincidence prevention is on.
- Large point counts make Voronoi/Delaunay expensive; build once and cache.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/` (read-only; never copied into the project)

## Related skills

- `ue-pcg-graph-authoring`
- `ue-pcg-framework`
- `plugin-pcgex-cluster-refine`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PCGEx builds clusters from points, meshes or paths, or clusters are fused or sanitized. Do NOT use it for: vanilla PCG scattering and filters (`ue-pcg-graph-authoring`), edge refinement (`plugin-pcgex-cluster-refine`), pathfinding (`plugin-pcgex-pathfinding`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Pick the builder by layout intent.
3. Wire Vtx and Edges as a pair.
4. Use 2D variants or projection on terrain.
5. Prune small clusters in GraphBuilderDetails.
6. Fuse and sanitize after merges; record counts.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PCGEx (PCG Extended Toolkit) is installed for both pins (0.77.1 on 5.7.4, 0.77.2 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER split a Vtx/Edges pair or recombine pairs from different builders.
- NEVER rebuild clusters every frame at runtime; build in editor or at generation time and reuse.
- NEVER skip sanitizing after fusing or editing clusters.
- NEVER copy PCGEx source into P.P. without keeping its MIT notice.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the PCG graph asset path, the builder settings, and a debug capture or log with cluster, vertex and edge counts for the same seed run twice.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Builder chosen by intent
- [ ] Vtx/Edges kept paired
- [ ] Terrain handled with 2D/projection
- [ ] Small clusters pruned
- [ ] Fuse and sanitize after merges
- [ ] Deterministic counts recorded

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: builders output nothing when fewer than three non-coincident points reach a 2D triangulation; check counts before blaming settings.
- 5.8.4: same node set on 0.77.2; extra Niagara and skinned-mesh collections exist only there.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PCGExtendedToolkit tagged `MIT`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
<!-- skill-contract:end -->
