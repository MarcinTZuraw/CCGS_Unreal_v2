---
name: plugin-pcgex-cluster-refine
description: "MUST use when PCGEx clusters are pruned or reshaped: Refine Edges operations (MST, Gabriel, skeleton, keep/remove by length or score, line trace, overlap), Relax Clusters, Simplify, Cut Edges and Edge/Vtx filters."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, world-builder]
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
  trigger_keywords: ["PCGEx", "Refine Edges", "MST", "Gabriel", "remove overlap", "relax clusters", "simplify clusters", "cut edges"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PCGExtendedToolkit`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5`. The source plugin is MIT-licensed (its LICENSE file is in the plugin folder; keep the copyright and permission notice with any copied portion). This skill is our own text (`wlasny_PP`), written from scratch; no plugin code is copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PCGEx: refining, relaxing and simplifying clusters

Raw triangulations are too dense for roads or corridors. PCGEx refines them with instanced operations plugged into one node, then relaxes or simplifies the result. This skill covers choosing an operation, its sanitization and how to keep the output usable for pathfinding. PCGEx is MIT-licensed (Copyright (c) 2025 Timothé Lapetite, LICENSE in the plugin folder; Fab and GitHub distribution). It depends on the engine plugins PCG, GeometryScripting and PCGGeometryScriptInterop.

## What the plugin contains (read-only analysis)

- `UPCGExRefineEdgesSettings`: `Refinement` (instanced `UPCGExEdgeRefineInstancedFactory`), `HeuristicScoreMode`, `Mode` (`EPCGExRefineEdgesOutput::Clusters` by default), `Sanitization` (`EPCGExRefineSanitization::None` by default), `bRestoreEdgesThatConnectToValidNodes`, `bAllowZeroPointOutputs`.
- Refine operations (`PCGExElementsClustersRefine`): `UPCGExEdgeRefinePrimMST`, `UPCGExEdgeRefineGabriel`, `UPCGExEdgeRefineSkeleton`, `UPCGExEdgeRefineTrajanDFS`, `UPCGExEdgeRefineLineTrace`, `UPCGExEdgeRemoveOverlap`, `UPCGExEdgeRemoveLeaves`/`Recursive`, keep/remove longest, shortest, highest or lowest score, and refine by filter.
- Related nodes: `RelaxClusters` (`PCGExElementsClustersRelax`), `SimplifyClusters`, `CutEdges`, `FilterVtx`, `EdgeOrder`, `FlagNodes`, `ClusterCentrality`.
- Edge and vertex filter providers in `PCGExElementsClusters` and `PCGExFilters` (edge length, neighbor count, edge direction/angle, endpoint compare and regex).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A dense graph must become a sparse road, river or corridor network.
- Clusters need smoothing or fewer nodes before meshing.

## When not to use

building clusters (`plugin-pcgex-cluster-building`), routing across a cluster (`plugin-pcgex-pathfinding`).

## Workflow

1. Write the target shape: tree-like (MST), proximity-respecting (Gabriel), centre lines (skeleton), or score-based pruning with heuristics.
2. Set one `Refinement` operation per node and chain nodes for multi-step pruning; keep `Mode` on Clusters unless you only need edges.
3. Choose `Sanitization` explicitly: leave None only when you sanitize afterwards; otherwise remove leaves or isolated nodes in the same node.
4. Use `UPCGExEdgeRefineLineTrace` or `RemoveOverlap` when edges must avoid collision or crossing; note that traces depend on the world at generation time.
5. Relax or simplify after refinement, not before, so the pruning works on the original geometry.
6. Record edge counts before and after each step and check the cluster is still connected where the design needs it.

## Verify

- Debug captures show edge counts per step and the final cluster connectivity matches the design.
- The same seed gives the same refined network twice.

## Gotchas found in the plugin

- MST removes all loops; add edges back if the design needs cycles.
- Line-trace refinement changes when level geometry changes.
- Zero-point outputs are dropped unless `bAllowZeroPointOutputs` is on, which can hide an empty result.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/` (read-only; never copied into the project)

## Related skills

- `plugin-pcgex-cluster-building`
- `plugin-pcgex-pathfinding`
- `ue-pcg-graph-authoring`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PCGEx clusters are refined, relaxed, simplified or filtered. Do NOT use it for: building clusters (`plugin-pcgex-cluster-building`), routing across a cluster (`plugin-pcgex-pathfinding`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the target network shape.
3. Use one refine operation per node and chain.
4. Set sanitization explicitly.
5. Use trace/overlap operations for collision-aware networks.
6. Relax/simplify after refinement and record counts.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PCGEx (PCG Extended Toolkit) is installed for both pins (0.77.1 on 5.7.4, 0.77.2 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER chain refine steps without recording counts; silent over-pruning is the common failure.
- NEVER rely on line-trace refinement in runtime generation without collision being loaded.
- NEVER relax before refining.
- NEVER copy PCGEx source into P.P. without keeping its MIT notice.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the refine chain with operation names, edge counts per step, and a connectivity check of the final cluster.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Target shape written
- [ ] One operation per node
- [ ] Sanitization explicit
- [ ] Trace-based steps justified
- [ ] Counts recorded per step

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `bOutputEdgesOnly_DEPRECATED` is still on the settings class; use `Mode` instead.
- 5.8.4: same node set on 0.77.2; extra Niagara and skinned-mesh collections exist only there.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PCGExtendedToolkit tagged `MIT`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
<!-- skill-contract:end -->
