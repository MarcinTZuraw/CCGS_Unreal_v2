---
name: plugin-agx-terrain-shovels
description: "Use when AGX deformable terrain is set up: AAGX_Terrain with terrain properties and material, UAGX_ShovelComponent cutting/top edges and tooth direction, terrain paging radii, soil particle rendering via Niagara, particle budgets."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, world-builder, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin AGXUnreal (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [AGXUnreal]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, env-art]
  content_kinds: [level, cpp]
  engine_574: "plugin installed (2.2.1); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.4.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["AGX terrain", "AAGX_Terrain", "shovel", "excavation", "soil particles", "terrain paging"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `AGXUnreal`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# AGX Dynamics: deformable terrain, shovels and soil particles

AGX terrain turns a height field into soil that shovels can dig and push. It is heavy, so edges, paging and particle counts must be set deliberately.

## What the plugin contains (read-only analysis)

- `AAGX_Terrain`: `SetTerrainProperties`, `SetTerrainMaterial`, `SetShapeMaterial`, `SetEnableTerrainPaging`, `SetTerrainPagerRadii`/`SetRequiredRadius`/`SetPreloadRadius`, `GetNumParticles`, `GetSpawnedParticleSystemComponent`.
- `UAGX_ShovelComponent`: `SetCuttingEdge`, `SetTopEdge`, `SetToothDirection`, `SetShovelProperties`, `FinalizeShovelEdit`; `UAGX_ShovelProperties`, `UAGX_TerrainProperties`; particle renderers `AGX_SoilParticleRendererComponent`, `AGX_UpsamplingParticleRendererComponent`; 5.8 build adds `AGX_TerrainWheelComponent`.
- Win64 only (all modules allow-list `Win64`). The native AGX Dynamics runtime needs a licence from Algoryx; the licence file and activation keys are machine secrets and never go into the repository.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | AGX Dynamics for Unreal 2.2.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | AGX Dynamics for Unreal 2.4.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AGXDynam2589d5538494V11/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `AGX_TerrainWheelComponent`/`AGX_TerrainWheelSettings`, `AGX_WireLinkComponent`, `AGX_RealInterval_FL` and OpenPLX IMU/lidar output-view libraries, and replaces `AGX_SensorEnvironment` with `AGX_SensorEnvironmentSubsystem`. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Excavators, bulldozers or vehicles must deform soil.

## When not to use

static landscape sculpting (`ue-world-landscape-edit-layers`), simulation basics (`plugin-agx-simulation-setup`).

## Workflow

1. Place `AAGX_Terrain` over the source height field and assign terrain properties and material assets.
2. Author shovel edges in the shovel component (cutting edge, top edge, tooth direction) and call `FinalizeShovelEdit` after changes.
3. Enable terrain paging for large areas and set required/preload radii around the machines.
4. Set a particle budget and watch `GetNumParticles` during a dig test.
5. Record frame time and particle count for a scripted dig.

## Verify

- Dig-test log with particle counts and frame time; screenshot of shovel edges.

## Gotchas found in the plugin

- Wrong edge directions make the shovel push instead of cut.
- Paging radii too small cause visible popping under the machine.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10/` (read-only; never copied into the project)

## Related skills

- `plugin-agx-simulation-setup`
- `plugin-agx-vehicles-tracks`
- `ue-world-landscape-edit-layers`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when AGX deformable terrain or shovels are used. Do NOT use it for: static landscape sculpting (`ue-world-landscape-edit-layers`), simulation basics (`plugin-agx-simulation-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Place `AAGX_Terrain` over the source height field and assign terrain properties and material assets.
3. Author shovel edges in the shovel component (cutting edge, top edge, tooth direction) and call `FinalizeShovelEdit` after changes.
4. Enable terrain paging for large areas and set required/preload radii around the machines.
5. Set a particle budget and watch `GetNumParticles` during a dig test.
6. Record frame time and particle count for a scripted dig.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); AGX Dynamics for Unreal is installed for both pins (2.2.1 on 5.7.4, 2.4.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship without a particle budget.
- NEVER edit shovel edges without finalising the edit.
- NEVER claim terrain-wheel features on 5.7.4 (5.8 build only).
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: dig-test log and edge screenshot on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Terrain assets set
- [ ] Edges finalised
- [ ] Paging radii
- [ ] Particle budget
- [ ] Dig test logged

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | AGX Dynamics for Unreal 2.2.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | AGX Dynamics for Unreal 2.4.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AGXDynam2589d5538494V11/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `AGX_TerrainWheelComponent`/`AGX_TerrainWheelSettings`, `AGX_WireLinkComponent`, `AGX_RealInterval_FL` and OpenPLX IMU/lidar output-view libraries, and replaces `AGX_SensorEnvironment` with `AGX_SensorEnvironmentSubsystem`. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no `AGX_TerrainWheelComponent` in 2.2.1.
- 5.8.4: `AGX_TerrainWheelComponent`/`AGX_TerrainWheelSettings` available in 2.4.0.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) AGXUnreal tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
