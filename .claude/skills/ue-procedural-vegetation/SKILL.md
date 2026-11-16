---
name: ue-procedural-vegetation
description: "Procedural Vegetation Editor (Experimental, plugin ProceduralVegetationEditor): PCG-based vegetation graphs exporting Nanite foliage. 5.7 importer workflow; 5.8 Grower/Grafting; 5.7 PVE assets do not open in 5.8."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, world-builder]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, world-builder
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Procedural Vegetation Editor (PVE)

PVE is a node-based vegetation creation tool built on PCG. In 5.8 there are three creation workflows: the Grower node (pseudo-botanical growth, primary), Recursive Growth/Grafting, and Import of existing vegetation meshes. Output is a Nanite asset using Nanite Foliage (instancing, GPU skeletal-driven animation, voxels at distance).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Experimental (initial release: importer node + skeletal presets, gravity/carve/scale, export to skeletal/static mesh incl. Nanite foliage assemblies). |
| UE 5.8.4 | Experimental (Growth/Grower node, seed generation, skeletal extraction, grafting, object avoidance, trimming, mesher, trunk material compositor). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `ProceduralVegetationEditor` | Procedural Vegetation Editor | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Building a tree/shrub library inside the engine.
- Planning vegetation for Nanite Foliage.

## When not to use

Scattering vegetation in the world -> `ue-pcg-framework`. Rendering/wind setup -> `ue-nanite-foliage`.

## Workflow

1. Decide the pin first: **5.7 PVE assets cannot be opened in 5.8** (Epic, "Important Changes 5.7 -> 5.8"). Author PVE graphs on the pin that will ship, or re-author after an engine move.
2. Enable the plugin (Edit > Plugins > Experimental > Other > Procedural Vegetation Editor), restart; per project.
3. Create a graph: Content Browser > Foliage > Procedural Vegetation > Procedural Vegetation Graph; pick a sample graph or blank.
4. 5.8 node categories: Import, Growth (Grower, Grafter Palette, Graft Distributor), Post Growth Modifier, Manual Editing (Trim, TRS, Object Avoidance), Meshing (Mesh Builder), Foliage (Foliage Palette, Foliage Distributor), Export.
5. Export baked assets and place only the exported assets in levels.
6. Generated trees are new binary assets: propose-and-ask per the asset policy and tag provenance as own/generated.

## Verify

- Inspect output in the graph viewport; check the exported asset in a level with Nanite Foliage enabled (`ue-nanite-foliage`).
- Profile foliage density on target hardware; unmeasured = `NOT ASSESSED`.

## Gotchas

- "Do not drop PVE graph output into the world - only exported assets should be added to the world."
- 5.8 removed the Preset Loader (use Growth Data Loader / Profile Loader) and external foliage import (use Foliage Distributor).
- Experimental: substantial architectural changes can happen between releases.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Procedural Vegetation Editor (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-vegetation-editor-in-unreal-engine?application_version=5.8)
- [Procedural Vegetation Editor (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-vegetation-editor-pve-in-unreal-engine?application_version=5.7)
- [UE 5.7 release notes - PVE](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#proceduralvegetationeditor)
- [UE 5.8 release notes - PVE](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#proceduralvegetationeditor(experimental))

## Related skills

- `ue-nanite-foliage`
- `ue-pcg-framework`
