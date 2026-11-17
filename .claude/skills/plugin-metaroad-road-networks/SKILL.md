---
name: plugin-metaroad-road-networks
description: "Use when roads are built with MetaRoad: editor mode tools (DrawRoadTool, DrawRoundaboutTool, IntersectionSolverTool), URoadSplineComponent lane sections, road/curb/mark profiles, lane attribute descriptors, build presets."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, level-designer, technical-artist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin MetaRoad (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [MetaRoad]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [env-art, level-design]
  content_kinds: [level, mesh]
  engine_574: "plugin installed (3.0.0); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (3.2.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["MetaRoad", "road network", "intersection", "roundabout", "lane profile", "road spline"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `MetaRoad`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/UnrealDrb8742c1e7b25V3`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# MetaRoad: authoring road networks, profiles, intersections and roundabouts

MetaRoad turns splines into roads with lanes, curbs and markings, and solves intersections. Profiles and presets keep roads consistent across a map.

## What the plugin contains (read-only analysis)

- Tools: `UDrawRoadTool`, `UDrawRoundaboutTool`, `UIntersectionSolverTool`; `URoadSplineComponent` (`GetLaneSections`, `GetRoadLayout`, `TrimLaneSections`); assets `URoadProfile`, `URoadCurbProfile`, `URoadMarkProfile`, `URoadBuildPreset`.
- Lane attributes: `URoadLaneAttributeSplineMeshDescriptor`, `...MarkDescriptor`, `...SidewalkHeightDescriptor`, `...SpeedDescriptor`, `...LandscapeDescriptor`; `UMetaRoadSubsystem`.
- Modules `MetaRoad` (runtime) and `MetaRoadEditor` (Win64, Linux, Mac); depends on GeometryProcessing, MeshModelingToolset, ModelingToolsEditorMode, ZoneGraph.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | MetaRoad 3.0.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/UnrealDrb8742c1e7b25V3/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | MetaRoad 3.2.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/MetaRoad08e3462d55e7V4/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `MetaTrafficController.h` and drops the public `OpUtils.h`. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A city or open world needs a road network.

## When not to use

landscape splines (`ue-world-landscape-splines`), baking/export (`plugin-metaroad-bake-traffic`).

## Workflow

1. Define road, curb and mark profiles and a build preset before drawing.
2. Draw roads with the road tool; use roundabout and intersection tools at junctions.
3. Attach lane attributes (speed, sidewalks, landscape conform) to profiles, not single roads.
4. Check intersections for gaps and markings.
5. Keep road data in a data layer or sublevel per region.

## Verify

- Screenshot set of junctions and profile list.

## Gotchas found in the plugin

- Editing a profile rebuilds every road using it.
- Landscape conform can dig holes.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/UnrealDrb8742c1e7b25V3/` (read-only; never copied into the project)

## Related skills

- `ue-world-landscape-splines`
- `plugin-metaroad-bake-traffic`
- `ue-world-data-layers`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when MetaRoad builds roads. Do NOT use it for: landscape splines (`ue-world-landscape-splines`), baking/export (`plugin-metaroad-bake-traffic`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Define road, curb and mark profiles and a build preset before drawing.
3. Draw roads with the road tool.
4. Attach lane attributes (speed, sidewalks, landscape conform) to profiles, not single roads.
5. Check intersections for gaps and markings.
6. Keep road data in a data layer or sublevel per region.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); MetaRoad is installed for both pins (3.0.0 on 5.7.4, 3.2.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER hand-edit generated road meshes.
- NEVER mix profiles ad hoc per road.
- NEVER skip junction checks.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: screenshots and profile list on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Profiles/preset
- [ ] Tools used
- [ ] Lane attributes
- [ ] Junction check
- [ ] Data organisation

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | MetaRoad 3.0.0 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/UnrealDrb8742c1e7b25V3/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | MetaRoad 3.2.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/MetaRoad08e3462d55e7V4/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `MetaTrafficController.h` and drops the public `OpUtils.h`. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: MetaRoad 3.0.0.
- 5.8.4: MetaRoad 3.2.0 (adds traffic controller header).

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) MetaRoad tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
