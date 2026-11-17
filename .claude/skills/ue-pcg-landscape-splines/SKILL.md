---
name: ue-pcg-landscape-splines
description: "MUST use when PCG samples a Landscape or spline, builds Polygon2D outlines, or lays out streets along them (Data From Actor, Wait Landscape Ready, spline sampler/create/spawn). 5.8-only AlignPoints and ApplySplineToComponent stay on 5.8.4."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, level-designer, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the official PCG plugin trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections or third-party PCG plugins. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer / world (Landscape, splines, street and city layout). Complements `ue-pcg-density-biomes` (density windows) and `ue-mesh-terrain` (5.8 Mesh Terrain query/write, which this skill does not repeat).

# PCG with Landscape and splines

Landscape input is official data and sampler/wait nodes, not a class named `UPCGGetLandscapeDataSettings` (that name was not found on either pin). Use `UPCGDataFromActorSettings` to pull landscape or spline actors, `UPCGLandscapeData` (and the landscape cache types present on the pin), `UPCGWaitLandscapeReadySettings`, and when textures must be generated, `UPCGGenerateLandscapeTexturesSettings`. All four settings/types exist on 5.7.4 and 5.8.4.

Spline input and output on both pins: `UPCGSplineData`, `UPCGSplineSamplerSettings`, `UPCGCreateSplineSettings`, `UPCGSpawnSplineSettings`, `UPCGSpawnSplineMeshSettings`, `UPCGCreateSurfaceFromSplineSettings`, `UPCGGetSplineControlPointsSettings`. Polygon outlines for blocks or lots use `UPCGCreatePolygon2DSettings` / `UPCGPolygon2DData` (both pins).

5.8.4 only (forbidden on 5.7.4): `UPCGAlignPointsSettings` and `UPCGApplySplineToComponentSettings`. If a street layout needs those nodes on 5.7.4, stop with NOT SOURCEABLE or redesign with nodes that exist on 5.7.4.

Do not cite a studio biome port or any plugin that is not the official engine PCG / Landscape stack.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UPCGDataFromActorSettings`, `UPCGWaitLandscapeReadySettings`, `UPCGGenerateLandscapeTexturesSettings` | available | available |
| `UPCGSplineSamplerSettings`, `UPCGCreateSplineSettings`, `UPCGSpawnSplineSettings`, `UPCGSpawnSplineMeshSettings`, `UPCGCreateSurfaceFromSplineSettings`, `UPCGGetSplineControlPointsSettings` | available | available |
| `UPCGCreatePolygon2DSettings`, `UPCGPolygon2DData` | available | available |
| `UPCGGetLandscapeDataSettings`, `UPCGGetSplineDataSettings` | not found | not found |
| `UPCGAlignPointsSettings`, `UPCGApplySplineToComponentSettings` | not available | available (5.8-only) |

## Proof

Author the graph with only nodes available on the active pin, then run `ue-pcg-python-headless` (or `ue-pcg-partitioned-world` when the map is partitioned). The `CCGS_PCG_GEN` line must include instance or spline-segment count and `time_ms`. FAIL above the written thresholds, if landscape/spline input was required and produced no sample, or if a 5.8-only node was placed on 5.7.4. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a PCG graph samples a Landscape or a spline, builds Polygon2D lots, or authors street/city layout along those inputs. Do NOT use it for: density windows and official biome samples without landscape/spline input (`ue-pcg-density-biomes`); 5.8 Mesh Terrain PCG Query/Write (`ue-mesh-terrain`); mesh instancing after the layout is already sampled (`ue-pcg-mesh-instancing`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the Landscape and/or spline actors, the intended street or lot layout, the node list, the instance or segment cap, and the `time_ms` threshold.
3. Pull landscape or spline actors with `UPCGDataFromActorSettings` (and wait with `UPCGWaitLandscapeReadySettings` when the landscape must be ready). Do not invent `UPCGGetLandscapeDataSettings` or `UPCGGetSplineDataSettings`.
4. Build the layout with sampler, create/spawn spline, Create Surface From Spline, and Polygon2D nodes that exist on this pin. On 5.7.4 do not place `UPCGAlignPointsSettings` or `UPCGApplySplineToComponentSettings`.
5. Run `ue-pcg-python-headless` (or the partitioned builder if that skill applies). Count spawned instances or spline meshes from managed resources after generate.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use `UPCGAlignPointsSettings` or `UPCGApplySplineToComponentSettings` on 5.7.4.
- NEVER invent `UPCGGetLandscapeDataSettings` or `UPCGGetSplineDataSettings`.
- NEVER base the graph on a non-official biome or landscape plugin.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the log line is missing, when required landscape/spline sampling produced nothing, or when instances or time exceed the written thresholds.

### 4. Definition of Done (evidence required)

- Required evidence: the node list with pin availability, the headless or builder command and exit code 0, the `CCGS_PCG_GEN` line with count and `time_ms`, and the pre-written thresholds.
- FAIL if a 5.8-only node is on a 5.7.4 graph, if required sampling produced no output, if the log line is missing, or if count or time exceeds the threshold.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Landscape/spline actors were read through official Data From Actor / wait nodes
- [ ] Every node in the graph exists on the active pin
- [ ] 5.8-only Align Points / Apply Spline To Component were not used on 5.7.4
- [ ] Invented "Get Landscape Data" / "Get Spline Data" settings names were not used
- [ ] Headless proof logged count and time against pre-written thresholds
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Data From Actor, Wait Landscape Ready, Generate Landscape Textures, spline sampler/create/spawn/surface/control-points, and Polygon2D settings are present. Align Points and Apply Spline To Component are absent. Live generate was not run in this staging pass. |
| 5.8.4 | The same 5.7 nodes plus `UPCGAlignPointsSettings` and `UPCGApplySplineToComponentSettings`. Live generate was not run in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a graph copied from 5.8 that contains Align Points or Apply Spline To Component will not open cleanly. Sampling a landscape before it is ready needs `UPCGWaitLandscapeReadySettings`, not a guessed delay node. `-nullrhi` can abort the proof.
- 5.8.4: Align Points and Apply Spline To Component are not back-portable. Mesh Terrain query/write belongs to `ue-mesh-terrain`, not this skill.
- Both pins: `UPCGSpawnSplineSettings` and `UPCGSpawnSplineMeshSettings` are different spawn paths; mixing their counts into one cap without saying so makes the budget incomparable. `UPCGGetLandscapeDataSettings` was not found; do not use that name.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 PCG trees on 2026-11-17.
- Official headers under `Engine/Plugins/PCG/Source/PCG/Public/` and `Private/Elements/` (landscape and spline settings listed above)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8
<!-- skill-contract:end -->
