---
name: ue-mesh-terrain
description: "UE 5.8 Mesh Terrain (Experimental): 3D mesh-based terrain with non-destructive modifiers, priority layers, weight channels, PCG Query/Write nodes, World Partition/OFPA. Plugins MeshPartition. MUST use when terrain is built with Mesh Terrain."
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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when terrain is built with Mesh Terrain. Do NOT use it for: 5.7.4 projects or shipping-critical terrain where Experimental is not accepted -> Landscape and `/ue-world-partition`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Confirm the 5.8 pin and get `technical-director` sign-off (Experimental) through `/architecture-decision`.
3. Enable the four plugins listed above (edits `.uproject`; lock and ask). Mesh Terrain mode then appears with tabs Create, Edit, Modifiers, Sculpt, ...
4. Create the base mesh partition actor (Create tab) or convert static meshes / primitive shapes (Edit, Shapes); configure a Mesh Partition Definition ...
5. Build the look with modifiers on priority layers; sculpt/paint requires selecting a modifier first. Use the Mesh Partition Outliner (Tools > Mesh ...
6. PCG: the mesh partition Query node loads surface geometry in the PCG volume (convert with ToPoint); the Write node writes back modified points - ...
7. Team work: Mesh Terrain is integrated with World Partition and OFPA (5.8 release notes); preview sections exist to reduce revision-control contention ...
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER mix Landscape and Mesh Terrain on one area without an ADR.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a `stat startfile`/`stat stopfile` capture (Saved/Profiling) plus `stat unit` and `stat gpu` numbers from a Standalone or packaged build on the terrain test area on 5.8.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Feature status per pin is recorded
- [ ] Streaming and LOD are tested
- [ ] Collision is verified
- [ ] Iterate with the Outliner timings; report the slowest modifiers.
- [ ] PIE cold start in an unloaded cell; compare streaming with the World Partition tools (`/ue-world-partition`).
- [ ] Anything not measured is `NOT ASSESSED`.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Not available (Mesh Partition plugins are absent in 5.7.4; use Landscape). |
| 5.8.4 | Experimental. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `MeshPartition` (Mesh Partition): present in 5.8.4; EnabledByDefault 5.8.4: not set - enable it explicitly when it is not on by default.
- Plugin `MeshPartitionWater` (Mesh Partition Water): present in 5.8.4; EnabledByDefault 5.8.4: not set - enable it explicitly when it is not on by default.
- Plugin `PCGMeshPartitionInterop` (Procedural Content Generation Framework (PCG) Mesh Partition Interop): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `MeshTerrainMode` (Mesh Terrain Mode): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/mesh-terrain-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/accessing-mesh-terrain-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/crafting-mesh-terrain-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/pcg-and-mesh-terrain-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#meshterrain(experimental)
- https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available
<!-- skill-contract:end -->
