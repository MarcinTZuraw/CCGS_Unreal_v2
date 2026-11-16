---
name: ue-nanite-foliage
description: "Nanite Foliage (Experimental 5.7+): Nanite Assemblies, Nanite Skinning, Nanite Voxels, Dynamic Wind plugin; enable in Project Settings > Rendering then restart; skeletal-mesh trees with procedural wind."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, world-builder, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, world-builder, performance-analyst
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Nanite Foliage, Assemblies, Voxels and Dynamic Wind

Nanite Foliage combines three systems: Nanite Assemblies (instanced parts forming one asset), Nanite Skinning (skeletal-driven dynamic behaviour such as wind, avoiding per-material WPO raster bins) and Nanite Voxels (pixel-sized voxels for distant aggregate geometry). Epic targets lifelike animated foliage within a 60 fps budget on current-generation hardware.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Experimental (Nanite Assemblies + Blueprint API, Nanite Skinning, Nanite Voxels, USD assembly import, Dynamic Wind plugin, TSR thin geometry detection). |
| UE 5.8.4 | Experimental (doc page present for 5.8; see 5.8 notes for changes). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `DynamicWind` | Dynamic Wind | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `NaniteAssemblyEditorUtils` | Nanite Assembly Editor Utilities | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Dense forests on Nanite-capable targets.
- Replacing WPO wind with skeletal wind.

## When not to use

Authoring trees -> `ue-procedural-vegetation`. Scattering -> `ue-pcg-framework`.

## Workflow

1. Project Settings > Rendering > check **Nanite Foliage**; restart the editor (not on by default; a warning appears when an assembly is loaded without it).
2. Build assemblies from selections (editor tooling) or the Blueprint API; USD schemas can mark assemblies in DCCs.
3. Voxels: Static Mesh Details > Nanite Settings > Shape Preservation = Voxelize. Leave the extra voxel properties at defaults - Epic says some are not working yet.
4. Wind: enable **Dynamic Wind** (Plugins > Rendering, Experimental); create Dynamic Wind Skeletal Data (imported from JSON) classifying bones into Simulation Groups; on an Instanced Skinned Mesh Component select the Transform Provider Data.
5. Animation stops below a screen-size threshold (`r.Skinning.DefaultAnimationMinScreenSize`).

## Verify

- GPU profile of a dense view; compare WPO vs skinned wind cost; unmeasured = `NOT ASSESSED`.

## Gotchas

- Experimental: settings likely to change.
- Experimental features require `technical-director` sign-off before shipping.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Nanite Foliage (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-foliage?application_version=5.8)
- [Nanite Foliage (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-foliage?application_version=5.7)
- [UE 5.7 release notes - Nanite Foliage](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#nanitefoliageandskinning(experimental))

## Related skills

- `ue-procedural-vegetation`
- `ue-pcg-framework`
- `ue-world-partition`
