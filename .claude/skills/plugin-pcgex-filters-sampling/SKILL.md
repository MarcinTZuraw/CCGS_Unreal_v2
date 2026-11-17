---
name: plugin-pcgex-filters-sampling
description: "MUST use when PCGEx filters or samples data: filter providers and AND/OR filter groups, Sample Nearest Point/Spline/Surface/Path/Bounds, overlap and self pruning, and cluster flood-fill/diffusion with fill controls."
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
  trigger_keywords: ["PCGEx", "filter group", "point filter", "sample nearest surface", "sample nearest spline", "flood fill", "diffusion", "self pruning"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PCGExtendedToolkit`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5`. The source plugin is MIT-licensed (its LICENSE file is in the plugin folder; keep the copyright and permission notice with any copied portion). This skill is our own text (`wlasny_PP`), written from scratch; no plugin code is copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PCGEx: reusable filter groups, sampling and flood-fill diffusion

PCGEx filters are sub-nodes that plug into many operations, so selection logic is written once. Sampling nodes read nearby points, splines, surfaces or textures into attributes, and flood-fill nodes spread values across clusters with stop conditions. PCGEx is MIT-licensed (Copyright (c) 2025 Timothé Lapetite, LICENSE in the plugin folder; Fab and GitHub distribution). It depends on the engine plugins PCG, GeometryScripting and PCGGeometryScriptInterop.

## What the plugin contains (read-only analysis)

- Filters (`PCGExFilters`): `UPCGExFilterProviderSettings`, `UPCGExFilterGroupProviderSettings` (`Mode` AND/OR, `bInvert`, `Priority`), vertex/edge filter providers and cluster state providers.
- Sampling (`PCGExElementsSampling`): `SampleNearestPoint`, `SampleNearestSpline`, `SampleNearestSurface` (`SurfaceSource` ActorReferences, `Distance` 1000, `bWriteSuccess` with `bSamplingSuccess`), `SampleNearestPath`, `SampleNearestBounds`, `SampleInsidePath`, `SampleTexture`, `SampleSockets`, `DiscardByOverlap`, `SelfPruning`, `SampleOverlapStats`.
- Flood fill (`PCGExElementsFloodFill`): `ClusterDiffusion`, `ClusterDiffuse`, `BFSDepth`, fill-control providers (depth, count, length, branch limit, heuristics budget/threshold/scoring, attribute threshold/accumulation, running average, keep direction, vertex/edge filters).
- Metadata helpers in `PCGExElementsMeta`: partition by values, attribute remap, attribute stats, write index, refresh seed.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- The same selection rule is needed by several PCGEx nodes.
- Points need distance to surfaces or splines, or overlaps must be pruned.
- Values must spread over a cluster (districts, influence zones).

## When not to use

vanilla PCG filters and density (`ue-pcg-density-biomes`), cluster building (`plugin-pcgex-cluster-building`).

## Workflow

1. Write each selection rule as a filter provider and combine them in a filter group with an explicit AND/OR mode; reuse the group instead of copying filters.
2. For surface sampling, decide the source (actor references or world) and the maximum distance; write the success attribute and use it to discard failed samples.
3. Prune overlaps with `DiscardByOverlap` or `SelfPruning` before spawning, not after.
4. For diffusion, define seeds, the fill controls that stop growth (depth, count, budget) and the attribute written; test on a small cluster first.
5. Log counts in and out of each filter, sampler and pruner for a fixed seed.

## Verify

- Count log per stage for a fixed seed; failed samples are discarded via the success attribute.
- Diffusion result stops at the configured limits.

## Gotchas found in the plugin

- Surface sampling against actor references fails silently when the attribute holds no valid actor.
- Filter group priority changes evaluation order.
- Unbounded diffusion on large clusters is slow.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/` (read-only; never copied into the project)

## Related skills

- `ue-pcg-density-biomes`
- `plugin-pcgex-cluster-building`
- `ue-pcg-graph-authoring`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PCGEx filter groups, sampling, pruning or flood-fill nodes are used. Do NOT use it for: vanilla PCG filters and density (`ue-pcg-density-biomes`), cluster building (`plugin-pcgex-cluster-building`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write rules as filter providers and group them.
3. Configure surface sampling with success attribute.
4. Prune overlaps before spawning.
5. Define diffusion seeds and stop controls.
6. Log counts per stage.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PCGEx (PCG Extended Toolkit) is installed for both pins (0.77.1 on 5.7.4, 0.77.2 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER copy the same filter chain into several nodes; use a filter group.
- NEVER spawn from samples without checking the success attribute.
- NEVER run diffusion without a stop control.
- NEVER copy PCGEx source into P.P. without keeping its MIT notice.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the filter group definitions, sampling settings, and per-stage count logs for a fixed seed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Filters grouped and reused
- [ ] Sampling success checked
- [ ] Overlaps pruned before spawn
- [ ] Diffusion bounded
- [ ] Counts logged

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: several samplers keep `_DEPRECATED` distance fields; set the shorthand `Distance` input instead.
- 5.8.4: same node set on 0.77.2; extra Niagara and skinned-mesh collections exist only there.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PCGExtendedToolkit tagged `MIT`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
<!-- skill-contract:end -->
