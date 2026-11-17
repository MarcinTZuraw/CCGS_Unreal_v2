---
name: plugin-metaroad-bake-traffic
description: "Use when MetaRoad roads are finalised: bake via UMetaRoadBakeHost/BakeSettings, FBX export settings, HLOD and Nanite of baked meshes, lane data for ZoneGraph/Mass traffic, MetaTrafficController (5.8 build only)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, ai-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin MetaRoad (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [MetaRoad]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [env-art, programming]
  content_kinds: [level, mesh]
  engine_574: "plugin installed (3.0.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (3.2.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["MetaRoad", "bake roads", "FBX export", "ZoneGraph lanes", "traffic", "MetaTrafficController"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `MetaRoad`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/UnrealDrb8742c1e7b25V3`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# MetaRoad: baking and FBX export, ZoneGraph lanes and traffic hookup

Live road splines are for editing; shipped maps use baked meshes. Lane data feeds ZoneGraph so Mass traffic can drive the same roads.

## What the plugin contains (read-only analysis)

- `UMetaRoadBakeHost`, `UMetaRoadBakeSettings`, `UMetaRoadFbxExportHost`, `UMetaRoadFbxExportSettings`, `UMetaRoadFbxBuildHost`; `URoadGraphDataComponent`, `URoadConnection`, `ULaneConnection`; 5.8 build adds `MetaTrafficController.h`.
- Modules `MetaRoad` (runtime) and `MetaRoadEditor` (Win64, Linux, Mac); depends on GeometryProcessing, MeshModelingToolset, ModelingToolsEditorMode, ZoneGraph.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | MetaRoad 3.0.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/UnrealDrb8742c1e7b25V3/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | MetaRoad 3.2.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/MetaRoad08e3462d55e7V4/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `MetaTrafficController.h` and drops the public `OpUtils.h`. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Roads are ready for production or traffic.

## When not to use

authoring (`plugin-metaroad-road-networks`), Mass crowds (`ue-mass-crowd-zonegraph`).

## Workflow

1. Bake roads with recorded bake settings; keep the editable source.
2. Enable Nanite/HLOD on baked meshes per project rules.
3. Generate lane data for ZoneGraph and validate lane connections at junctions.
4. On 5.8.4, wire traffic through the traffic controller; on 5.7.4 use Mass/ZoneGraph only.
5. Measure draw calls before and after baking.

## Verify

- Bake settings, lane validation screenshots and draw-call numbers.

## Gotchas found in the plugin

- Re-baking overwrites manual fixes.
- Broken lane connections strand traffic.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/UnrealDrb8742c1e7b25V3/` (read-only; never copied into the project)

## Related skills

- `plugin-metaroad-road-networks`
- `ue-mass-crowd-zonegraph`
- `ue-world-hlod`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when MetaRoad roads are baked or used for traffic. Do NOT use it for: authoring (`plugin-metaroad-road-networks`), Mass crowds (`ue-mass-crowd-zonegraph`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Bake roads with recorded bake settings.
3. Enable Nanite/HLOD on baked meshes per project rules.
4. Generate lane data for ZoneGraph and validate lane connections at junctions.
5. On 5.8.4, wire traffic through the traffic controller.
6. Measure draw calls before and after baking.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); MetaRoad is installed for both pins (3.0.0 on 5.7.4, 3.2.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship live road splines when baked meshes are required.
- NEVER edit baked output instead of the source.
- NEVER claim `MetaTrafficController` on 5.7.4.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: bake record and numbers on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Bake settings
- [ ] Nanite/HLOD
- [ ] Lane data
- [ ] Traffic per pin
- [ ] Draw calls

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | MetaRoad 3.0.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/UnrealDrb8742c1e7b25V3/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | MetaRoad 3.2.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/MetaRoad08e3462d55e7V4/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `MetaTrafficController.h` and drops the public `OpUtils.h`. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no traffic controller header.
- 5.8.4: `MetaTrafficController.h` present.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) MetaRoad tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
