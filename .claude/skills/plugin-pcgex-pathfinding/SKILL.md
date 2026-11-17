---
name: plugin-pcgex-pathfinding
description: "MUST use when PCGEx computes paths: Pathfinding Edges/Plot Edges/Grow Paths on clusters with A*, Dijkstra, Bellman-Ford or bidirectional search and heuristics, or Pathfinding Navmesh. Covers goal pickers and determinism."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, world-builder, ai-programmer]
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
  trigger_keywords: ["PCGEx", "pathfinding", "A*", "Dijkstra", "heuristics", "goal picker", "navmesh pathfinding", "plot edges"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PCGExtendedToolkit`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5`. The source plugin is MIT-licensed (its LICENSE file is in the plugin folder; keep the copyright and permission notice with any copied portion). This skill is our own text (`wlasny_PP`), written from scratch; no plugin code is copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PCGEx: pathfinding on clusters and navmesh (seeds, goals, heuristics)

PCGEx finds paths across a cluster between seed and goal points, scored by stackable heuristics, or across the navigation mesh. Results are PCG paths that feed spline or mesh nodes. PCGEx is MIT-licensed (Copyright (c) 2025 Timothé Lapetite, LICENSE in the plugin folder; Fab and GitHub distribution). It depends on the engine plugins PCG, GeometryScripting and PCGGeometryScriptInterop.

## What the plugin contains (read-only analysis)

- `UPCGExPathfindingEdgesSettings`: `OutputMode` (Paths by default), `GoalPicker` (`UPCGExGoalPickerAll`, `...Random`, `...Attribute`), `bAddSeedToPath`, `bAddGoalToPath`, `PathComposition`, `SeedPicking`/`GoalPicking`, `SearchAlgorithm` (instanced), `HeuristicScoreMode`.
- Search algorithms (`PCGExElementsPathfinding`): `UPCGExSearchAStar`, `UPCGExSearchDijkstra`, `UPCGExSearchBellmanFord`, `UPCGExSearchBidirectional`.
- Heuristic providers (`PCGExHeuristics`): Shortest Distance, Least Nodes, Steepness, Turn Penalty, Inertia, Gradient, Azimuth, Feedback, Attribute; scores combine per `EPCGExHeuristicScoreMode` (WeightedAverage default).
- Other nodes: `PathfindingPlotEdges` (ordered waypoints), `PathfindingGrowPaths`, `FindContours`, `FindAllCells`, `FindClusterHull`.
- `UPCGExPathfindingNavmeshSettings` (`PCGExElementsPathfindingNavmesh`): `bRequireNavigableEndLocation` true, `FuseDistance` 10, `PathfindingMode`, `NavAgentProperties`; needs a built navmesh at generation time.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Roads, rivers or trails must connect points of interest across a generated network.
- Path cost must follow slope, turns or custom attributes.

## When not to use

runtime AI navigation (`ue-cpp-ai-navigation`, `ue-behavior-trees`), building or refining the cluster (`plugin-pcgex-cluster-building`, `plugin-pcgex-cluster-refine`).

## Workflow

1. Prepare a sanitized cluster and seed/goal point sets; decide the goal picker (all goals, random, or by attribute index).
2. Pick the search: A* for one-to-one with a good heuristic, Dijkstra when no heuristic applies, bidirectional for long paths, Bellman-Ford only when negative costs are needed.
3. Stack heuristics with explicit weights (for example Shortest Distance plus Steepness and Turn Penalty) and write the weights down.
4. Use Plot Edges for ordered multi-stop routes; Grow Paths for branching growth.
5. For navmesh pathfinding, make sure the navmesh is built in the generating world and keep `bRequireNavigableEndLocation` on; treat failures as data, not silent gaps.
6. Check that every seed produced a path (count paths versus seeds) and that results are stable for the same input order.

## Verify

- Log or debug capture with seeds, goals and produced path counts; missing paths are listed.
- Two runs with the same input give identical paths.

## Gotchas found in the plugin

- Unconnected clusters give no path without an error per seed.
- Navmesh pathfinding returns nothing when the navmesh is not built in that world.
- Heuristic weights interact; changing one reorders many paths.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/` (read-only; never copied into the project)

## Related skills

- `plugin-pcgex-cluster-refine`
- `ue-pcg-landscape-splines`
- `ue-cpp-ai-navigation`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PCGEx computes paths on clusters or on the navmesh. Do NOT use it for: runtime AI navigation (`ue-cpp-ai-navigation`, `ue-behavior-trees`), building or refining the cluster (`plugin-pcgex-cluster-building`, `plugin-pcgex-cluster-refine`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Prepare cluster, seeds and goals; choose goal picker.
3. Choose the search algorithm.
4. Stack weighted heuristics.
5. Use Plot or Grow for multi-stop or branching.
6. Verify path counts and stability.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PCGEx (PCG Extended Toolkit) is installed for both pins (0.77.1 on 5.7.4, 0.77.2 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER treat a missing path as success; compare path count with seed count.
- NEVER run navmesh pathfinding in a commandlet or world without a built navmesh.
- NEVER use Bellman-Ford on large clusters without a reason.
- NEVER copy PCGEx source into P.P. without keeping its MIT notice.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: seed, goal and path counts per run, the heuristic weight table, and a debug capture of the paths for a fixed seed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Cluster sanitized
- [ ] Search chosen by need
- [ ] Heuristic weights recorded
- [ ] Path count equals seed count or gaps listed
- [ ] Determinism checked

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: navmesh mode needs the NavigationSystem in the generating world; editor preview without a navmesh gives empty results.
- 5.8.4: same node set on 0.77.2; extra Niagara and skinned-mesh collections exist only there.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PCGExtendedToolkit tagged `MIT`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
<!-- skill-contract:end -->
