---
name: plugin-interactiveworld-drawing-boards
description: "How InteractiveWorld drawing boards work (AWorldDrawingBoard, render targets, pixel-aligned canvas, simulate materials, displacement planes) and how to build our own equivalent. Use when snow/mud/water/foliage interaction is prototyped or reviewed."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, art-director, world-builder]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin InteractiveWorld (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [InteractiveWorld]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [technical-artist]
  content_kinds: [material, texture, mesh, niagara, blueprint, cpp]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["snow deformation", "mud tracks", "interactive water", "render target", "AWorldDrawingBoard", "footprints"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `InteractiveWorld`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/InteractiveWorld`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# InteractiveWorld: render-target drawing boards for snow, mud, water, fluid and foliage interaction

InteractiveWorld paints character and vehicle contacts into world-aligned render targets that follow the camera, then feeds those targets to materials (snow height, mud, water ripples, foliage bend) and Niagara. For a technical artist the plugin is a reference architecture: a drawing board actor per surface type, a canvas that snaps to pixel steps to avoid swimming, and a sleep timer that stops simulation when nothing draws.

## What the plugin contains (read-only analysis)

- `Source/InteractiveWorld/Public/WorldDrawingBoard.h`: `RTBrushDrawOn`, `RTSize` (default 1024x1024), `PixelWorldSize`, `CanvasWorldLocation`, `CanvasWorldSize` (1024x1024), `CanvasWorldYaw`, `bPixelAlignedMove` (true), `InteractHeight` (30), `SleepTime`, `bActive`, `bUseInteractVolume`, `InteractVolumes`; native events `PreSimulate`, `PostSimulate`; helpers `WorldToCanvasUV`, `WorldToCanvasSize`, `WorldToCanvasRotation`.
- `Private/WorldDrawingBoard.cpp`: brushes are drawn with `UKismetRenderingLibrary::BeginDrawCanvasToRenderTarget`/`EndDrawCanvasToRenderTarget`; `SetCanvasWorldLocation` floors the location to whole pixels when `bPixelAlignedMove` is on.
- Content (names only): drawing boards `BP_DrawingBoard_Snow/Mud/Water/Fluid/Foliage`, data assets `BP_DrawingBoardData_*` and `Data/DATA_*Interact`, render targets `RT_Snow`, `RT_Snow_Save`, `RT_Snow_Simu`, `RT_Mud`, `RT_WaterHeight0..2`, `RT_WaterHeightfieldNormal`, `RT_Foliage`, `RT_FluidOutput`; simulate materials such as `M_HeightSim`, `M_ComputeNormal`, `M_SnowMin`; meshes `SM_DisplacementPlane_LOD0..6`; Niagara `P_NS_Fluid`, `P_LeavesWithWind`, `P_PlaneArray`; 38 materials, 18 material functions, 14 render targets in total.
- `InteractiveWorld.uplugin`: single Runtime module, PlatformAllowList Win64.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `InteractiveWorld` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only (PlatformAllowList). |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A level needs deformable snow, mud tracks, rippling water or foliage that bends around the player.
- Art direction asks for a cost estimate of a trail/deformation feature.

## When not to use

Static terrain materials (`ue-mesh-terrain`), procedural foliage placement (`ue-pcg-framework`, `ue-nanite-foliage`) or brushes and volumes placement (`plugin-interactiveworld-brushes-volumes`).

## Workflow

1. List surface types needed (snow, mud, water, fluid, foliage) and give each its own drawing board; boards are separate render-target pipelines.
2. Derive `PixelWorldSize` = `CanvasWorldSize` / `RTSize` and decide it from the smallest footprint that must read (for example 2 cm/pixel for boots needs a small canvas or a large RT).
3. Keep `bPixelAlignedMove` on: the canvas follows the camera in whole-pixel steps so deformation does not swim.
4. Feed the board output into the receiving material through UVs from `WorldToCanvasUV` logic (world XY minus canvas origin, divided by canvas size) and a mask at the canvas edge.
5. For persistent trails use a save target (pattern of `RT_*_Save`) and a simulate pass (pattern of `RT_Snow_Simu`) that slowly refills; decide the refill speed with art direction.
6. Use displacement on a dedicated LOD plane (the plugin ships `SM_DisplacementPlane_LOD0..6`) or Nanite tessellation where available; document which one the project uses.
7. Build our own boards from scratch for P.P.: the plugin content and materials stay `licencja_nieznana`.

## Verify

- Video capture of a character walking in a circle: footprints stay fixed in the world while the camera moves (no swimming).
- RenderDoc or `ProfileGPU` capture showing the board draw passes.

## Gotchas found in the plugin

- Win64 only: the module does not load on other platforms.
- Every board is at least one render target plus save/simulate copies; five boards at 1024x1024 add up quickly.
- Without pixel alignment the canvas moves in sub-pixel steps and trails shimmer.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/InteractiveWorld/` (read-only; never copied into the project)

## Related skills

- `plugin-interactiveworld-brushes-volumes`
- `plugin-interactiveworld-rt-budget`
- `ue-cpp-materials-rendering`
- `ue-niagara-vfx`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when deformable snow, mud trails, water ripples or bending foliage are prototyped or reviewed with the InteractiveWorld plugin. Do NOT use it for: Static terrain materials (`ue-mesh-terrain`), procedural foliage placement (`ue-pcg-framework`, `ue-nanite-foliage`) or brushes and volumes placement (`plugin-interactiveworld-brushes-volumes`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. List the surface types and the drawing board per type with RT format and size.
3. Compute `PixelWorldSize` from `CanvasWorldSize` / `RTSize` and justify it with the smallest footprint size.
4. Check `bPixelAlignedMove`, the edge mask and the save/simulate passes in the receiving material.
5. Record GPU and memory cost of every board (see `plugin-interactiveworld-rt-budget`).
6. Capture the effect in the plugin example or our own test map with a moving character.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER copy the plugin materials, render targets, meshes or Niagara systems into P.P.; rebuild the technique from scratch.
- NEVER pick `RTSize` without the computed `PixelWorldSize` and footprint justification.
- NEVER promise console or Linux support for a feature built on this plugin (Win64 only).
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the board list with RT sizes and computed PixelWorldSize, a 5.7.4 capture showing stable trails while the camera moves, and a GPU capture of the board passes.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] One board per surface type with RT format and size
- [ ] PixelWorldSize justified by footprint size
- [ ] Pixel-aligned canvas and edge mask present
- [ ] Save/simulate refill speed approved by art direction
- [ ] GPU cost of each board recorded

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `InteractiveWorld` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only (PlatformAllowList). |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `UInteractiveWorldSubsystem` is a `UWorldSubsystem` plus `FTickableGameObject`; it ticks in every world, including editor preview worlds, unless guarded.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) InteractiveWorld tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
