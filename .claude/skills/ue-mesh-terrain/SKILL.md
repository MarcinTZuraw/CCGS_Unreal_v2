---
name: ue-mesh-terrain
description: "UE 5.8 Mesh Terrain (Experimental): 3D mesh-based terrain with non-destructive modifiers, priority layers, weight channels, PCG Query/Write nodes, World Partition/OFPA. Plugins MeshPartition, MeshTerrainMode. 5.8.4 only."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, level-designer, technical-artist]
engine-pin: "Unreal Engine 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** world-builder, level-designer, technical-artist
> **Pin:** Unreal Engine 5.8.4 only (not available on 5.7.4)

# Mesh Terrain / Mesh Partition

Mesh Terrain is Epic's experimental mesh-based terrain for large worlds: true 3D geometry (overhangs, tunnels, cliffs), non-uniform resolution, Nanite, variable tessellation and virtual texturing, built from non-destructive, stackable modifiers. Epic's aim is to remove the heightfield-only constraints of Landscape. Terms: *Mesh Partition* = the system/actor/geometry; *Mesh Terrain* = the tooling; base, compiled (runtime) and preview (editor) sections; Mesh Partition Definition (data-asset recipe); weight channels; modifiers (actor components); priority layers (modifier write order).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Not available (Mesh Partition plugins are absent in 5.7.4; use Landscape). |
| UE 5.8.4 | Experimental. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `MeshPartition` | Mesh Partition | 5.8.4 | 5.8.4: not set |
| `MeshPartitionWater` | Mesh Partition Water | 5.8.4 | 5.8.4: not set |
| `PCGMeshPartitionInterop` | Procedural Content Generation Framework (PCG) Mesh Partition Interop | 5.8.4 | 5.8.4: false |
| `MeshTerrainMode` | Mesh Terrain Mode | 5.8.4 | 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. This feature exists only on 5.8.4 - on a 5.7 pin stop and report `NOT ASSESSED - not available on the 5.7.4 pin`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Planning terrain for a 5.8 open world that needs overhangs/caves or variable resolution.
- Driving terrain edits or scattering from PCG.

## When not to use

5.7.4 projects or shipping-critical terrain where Experimental is not accepted -> Landscape and `/ue-world-partition`.

## Workflow

1. Confirm the 5.8 pin and get `technical-director` sign-off (Experimental) through `/architecture-decision`.
2. Enable the four plugins listed above (edits `.uproject`; lock and ask). Mesh Terrain mode then appears with tabs Create, Edit, Modifiers, Sculpt, Paint, Shapes.
3. Create the base mesh partition actor (Create tab) or convert static meshes / primitive shapes (Edit, Shapes); configure a Mesh Partition Definition asset.
4. Build the look with modifiers on priority layers; sculpt/paint requires selecting a modifier first. Use the Mesh Partition Outliner (Tools > Mesh Partition Settings) - modifiers are listed in build order from the bottom with their processing time; the "Build To" slider limits how much of the stack is built while iterating.
5. PCG: the mesh partition Query node loads surface geometry in the PCG volume (convert with ToPoint); the Write node writes back modified points - point count must match the Query and original positions must be kept (e.g. a `SourcePositions` FVector attribute, or modify `Destination Positions`). Connect the same priority layer/sub-priority to Query and Write and avoid an inclusive Query, to prevent feedback loops. Spawners: Patch Instance Spawner, Mesh Projection Instance Spawner.
6. Team work: Mesh Terrain is integrated with World Partition and OFPA (5.8 release notes); preview sections exist to reduce revision-control contention - still lock per actor file as in `/ue-world-partition`.

## Verify

- Iterate with the Outliner timings; report the slowest modifiers.
- PIE cold start in an unloaded cell; compare streaming with the World Partition tools (`/ue-world-partition`).
- Anything not measured is `NOT ASSESSED`.

## Gotchas

- Experimental: "use caution when shipping".
- A 5.8 Mesh Terrain level cannot be opened on the 5.7.4 pin; keep 5.7 builds on Landscape.
- Do not invent console variables or node names beyond those in Epic's pages.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Mesh Terrain (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/mesh-terrain-in-unreal-engine?application_version=5.8)
- [Accessing Mesh Terrain (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/accessing-mesh-terrain-in-unreal-engine?application_version=5.8)
- [Crafting Mesh Terrain (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/crafting-mesh-terrain-in-unreal-engine?application_version=5.8)
- [PCG and Mesh Terrain (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/pcg-and-mesh-terrain-in-unreal-engine?application_version=5.8)
- [UE 5.8 release notes - Mesh Terrain](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#meshterrain(experimental))
- [UE 5.8 announcement (WP/OFPA integration)](https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available)

## Related skills

- `ue-world-partition`
- `ue-pcg-framework`
- `ue-procedural-vegetation`
- `ue-fast-geometry-streaming`
