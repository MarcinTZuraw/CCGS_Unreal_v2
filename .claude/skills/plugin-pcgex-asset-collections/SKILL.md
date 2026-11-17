---
name: plugin-pcgex-asset-collections
description: "MUST use when PCGEx distributes assets: Mesh/Actor/Level/PCG data asset collections with weights and material overrides, selector providers (weighted, anti-repeat, quota, noise field) and Asset Staging/Spawn Actors."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, tools-programmer, level-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin PCGExtendedToolkit (MIT) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [PCGExtendedToolkit]
  plugin_licence: MIT
  skill_licence: wlasny_PP
  roles: [tools, designer]
  content_kinds: [level, mesh]
  engine_574: "plugin installed (0.77.1); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (0.77.2); workflow NOT ASSESSED until run"
  trigger_keywords: ["PCGEx", "asset collection", "mesh collection", "actor collection", "staging", "selector", "weighted distribution", "anti-repeat"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PCGExtendedToolkit`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5`. The source plugin is MIT-licensed (its LICENSE file is in the plugin folder; keep the copyright and permission notice with any copied portion). This skill is our own text (`wlasny_PP`), written from scratch; no plugin code is copied.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PCGEx: asset collections, selectors and staging

PCGEx collections are data assets that list meshes, actors, levels or PCG data with weights, tags and per-entry overrides. Staging nodes pick entries per point with a selector, write the choice to attributes and later spawn or load it. PCGEx is MIT-licensed (Copyright (c) 2025 Timothé Lapetite, LICENSE in the plugin folder; Fab and GitHub distribution). It depends on the engine plugins PCG, GeometryScripting and PCGGeometryScriptInterop.

## What the plugin contains (read-only analysis)

- Collection types (`PCGExCollections/Public/Collections`): `UPCGExMeshCollection` (`StaticMesh`, `Weight`, material overrides, global ISM/SM descriptors), `UPCGExActorCollection`, `UPCGExLevelCollection`, `UPCGExPCGDataAssetCollection`, `UPCGExBitmaskCollection`, `UPCGExOmniCollection`, `UPCGExVariantCollection`, `UPCGExManagedAssetCollection`.
- Selector providers: Classic, Density Weighted, Anti-Repeat, Quota, Interleaved, Cascade, Curve Remapped, Range Based, Closest Match, Best Fit, Noise Field.
- Staging nodes: `UPCGExAssetStagingSettings`, `UPCGExStagingFittingSettings`, `UPCGExStagingSpawnActorsSettings`, `UPCGExStagingLoadLevelSettings`, `UPCGExStagingLoadPropertiesSettings`, `UPCGExStagingSwapSettings`, `UPCGExSocketStagingSettings`, `UPCGExBuildAssetCollectionSettings`, `UPCGExGetCollectionDataSettings`.
- Project settings `UPCGExCollectionsSettings`: `bDisableCollisionByDefault` true, default exporter/filter/bounds-evaluator classes.
- 5.8.4 (0.77.2) only: `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Many meshes or actors must be distributed with weights, quotas or no-repeat rules.
- Level or PCG data variants are picked per point.

## When not to use

vanilla Static Mesh Spawner setups (`ue-pcg-mesh-instancing`), asset licence tagging (`ue-asset-pipeline`).

## Workflow

1. Create one collection per asset family and tag each entry with the CCGS licence tag of the asset (see `ue-asset-pipeline`); never mix `licencja_nieznana` assets into product collections.
2. Set weights and material overrides in the collection, not in the graph, so designers edit one asset.
3. Choose a selector: weighted for density, anti-repeat or interleaved for visual variety, quota for exact counts, noise field for clustered variation.
4. Stage first (`Asset Staging`), inspect the written attributes, then spawn (`Staging Spawn Actors`) or use the staged data in a mesh spawner.
5. Remember collision is disabled by default for staged meshes (`bDisableCollisionByDefault`); enable it where gameplay needs it.
6. Record per-entry counts for a fixed seed and compare them with the intended weights or quotas.

## Verify

- Per-entry counts for a fixed seed match weights or quotas within tolerance.
- Collision behaves as designed on spawned assets.

## Gotchas found in the plugin

- Collision off by default surprises gameplay tests.
- Changing collection order can change selection for the same seed.
- Niagara and skinned-mesh collections do not exist on 5.7.4.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/` (read-only; never copied into the project)

## Related skills

- `ue-pcg-mesh-instancing`
- `plugin-pcgex-cluster-building`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PCGEx collections, selectors or staging nodes distribute assets. Do NOT use it for: vanilla Static Mesh Spawner setups (`ue-pcg-mesh-instancing`), asset licence tagging (`ue-asset-pipeline`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. One collection per asset family with licence tags.
3. Weights and overrides in the collection.
4. Pick the selector by goal.
5. Stage, inspect, then spawn.
6. Check collision and per-entry counts.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PCGEx (PCG Extended Toolkit) is installed for both pins (0.77.1 on 5.7.4, 0.77.2 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER put assets tagged `licencja_nieznana` into collections used for P.P. or shipped builds.
- NEVER use Niagara or skinned-mesh collections on a 5.7.4 pin.
- NEVER spawn directly without inspecting staged attributes first.
- NEVER copy PCGEx source into P.P. without keeping its MIT notice.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the collection asset paths with licence tags per entry, selector choice, and per-entry counts for a fixed seed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Collections per family
- [ ] Licence tags per entry
- [ ] Selector chosen by goal
- [ ] Staged before spawn
- [ ] Collision decided
- [ ] Counts match weights

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PCGEx (PCG Extended Toolkit) 0.77.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PCGExten913ede4c38a2V5/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | PCGEx (PCG Extended Toolkit) 0.77.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PCGExten1dda27593d86V6/`. Header comparison with 5.7 (2026-11-17): same module list; 5.8 adds `UPCGExNiagaraCollection`, `UPCGExSkinnedMeshCollection` and a skinned-mesh selector, plus small changes in neighbor samplers. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only mesh, actor, level, PCG data, bitmask, omni, variant and managed collections exist on 0.77.1.
- 5.8.4: 0.77.2 adds Niagara and skinned-mesh collections; they are 5.8-only.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PCGExtendedToolkit tagged `MIT`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Procedural Content Generation Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7)
- [Procedural Content Generation Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8)
<!-- skill-contract:end -->
