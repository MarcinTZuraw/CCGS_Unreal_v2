---
name: plugin-interactiveworld-brushes-volumes
description: "Place InteractiveWorld brushes (UInteractBrush on characters, wheels, projectiles) and AWorldInteractVolume areas that wake drawing boards; draw rules, multi-draw, class filters. Use when a level designer sets up where and what deforms."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [level-designer, technical-artist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin InteractiveWorld (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [InteractiveWorld]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [level-designer, technical-artist]
  content_kinds: [blueprint, cpp, map]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["UInteractBrush", "AWorldInteractVolume", "footprint brush", "wheel tracks", "interact volume"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `InteractiveWorld`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/InteractiveWorld`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# InteractiveWorld: placing interact brushes and interact volumes in levels

Brushes are scene components that stamp shapes into drawing boards; volumes decide where a board is awake. Level designers control cost and look through a handful of brush flags and volume placement, so a placement procedure saves both frame time and art passes.

## What the plugin contains (read-only analysis)

- `Source/InteractiveWorld/Public/InteractBrush.h`: `Size`, `bOverrideCullRadius`/`CullRadiusOverride`, `bDrawEveryFrame` (false), `bDrawOnMovement` (true), `MovementTolerance` (0.1,0.1,0.1), `bUseDrawOnlyDrawingBoardsClassList` + `DrawOnlyDrawingBoardsClassList`, `bUseMultiDraw`, `MaxDrawDistance` (10).
- `Private/InteractBrush.cpp`: draws when `bDrawEveryFrame`, on a manual draw, or when the transform moved beyond `MovementTolerance` and `bDrawOnMovement`; with multi-draw it stamps `ceil(distance / MaxDrawDistance)` times to fill gaps at speed.
- `Source/InteractiveWorld/Public/WorldInteractVolume.h` (an `APhysicsVolume`): overlap begin/end on the brush component registers brushes with the bound drawing boards; `ManualInteractBrushEnterArea`/`LeaveArea` for scripted cases; `BindingDrawingBoards`.
- `Source/InteractiveWorld/Public/InteractiveWorldSubsystem.h`: `RegisterBrush`, `UnregisterBrush`, `RegisterDrawingBoard`, `BrushCullDistance` (-1 = no culling; otherwise XY distance from player camera 0).
- Content brush blueprints (names only): `BP_Brush_Capture`, `BP_Brush_Fluid`, `BP_Brush_MudStep`, `BP_Brush_Shape`, `BP_Brush_Turbulent`, `BP_Brush_Wheel`, `BP_MasterInteractBrush`, `BP_SharedSceneCapture`; enums `E_BrushShape`, `E_InteractMode`, `E_SimulateLocation`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `InteractiveWorld` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A level designer marks snow fields, mud pits or ponds and decides which actors leave marks.
- Vehicles leave dotted instead of continuous tracks.

## When not to use

Board/material setup (`plugin-interactiveworld-drawing-boards`) or frame budget work (`plugin-interactiveworld-rt-budget`).

## Workflow

1. Mark interaction zones with interact volumes only where the surface exists; boards with `bUseInteractVolume` sleep outside them.
2. Attach one brush per contact point (each foot socket, each wheel); keep `bDrawEveryFrame` off and rely on `bDrawOnMovement` so idle characters cost nothing.
3. For fast movers (vehicles, sliding) enable `bUseMultiDraw` and set `MaxDrawDistance` below the brush size so stamps overlap.
4. Restrict brushes with `DrawOnlyDrawingBoardsClassList` (for example wheels draw on mud and snow, not on water).
5. Set the subsystem `BrushCullDistance` so distant brushes are skipped; note it uses player camera 0 only.
6. Write a placement sheet per level: volumes, brush owners, filters, cull distance.

## Verify

- Top-down capture of a vehicle at maximum speed showing continuous tracks with multi-draw on.
- Idle-character test: `stat game` or the board debug shows no draws while standing still.

## Gotchas found in the plugin

- Brush culling measures from player camera manager 0; split-screen player 2 loses distant marks.
- Multi-draw only runs if the previous draw succeeded.
- Volumes are physics volumes; overlapping gameplay physics volumes can change movement settings.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/InteractiveWorld/` (read-only; never copied into the project)

## Related skills

- `plugin-interactiveworld-drawing-boards`
- `plugin-interactiveworld-rt-budget`
- `disc-level-design`
- `ue-world-partition`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when interact brushes or interact volumes of the InteractiveWorld plugin are placed or tuned in a level. Do NOT use it for: Board/material setup (`plugin-interactiveworld-drawing-boards`) or frame budget work (`plugin-interactiveworld-rt-budget`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the placement sheet: zones and their volumes, actors with brushes, brush sizes, filters, multi-draw settings, cull distance.
3. Place volumes only over the surfaces and bind them to their drawing boards.
4. Configure brush draw rules (on movement, multi-draw at speed, board class filter).
5. Run a traversal test: walk, run and drive through every zone and capture continuity of tracks.
6. Check split-screen or multi-camera cases against the camera-0 culling rule.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER enable `bDrawEveryFrame` on many brushes as a fix for gaps; use multi-draw.
- NEVER cover a whole level with one interact volume.
- NEVER rely on brush culling in split-screen without testing every player.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the placement sheet, 5.7.4 captures of continuous tracks at max speed and of idle cost, and the split-screen note if the game supports it.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Volumes cover only real surfaces
- [ ] Each contact point has its own brush
- [ ] Fast movers use multi-draw with overlap
- [ ] Board class filters prevent wrong surfaces
- [ ] Cull distance was tested with every camera

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `InteractiveWorld` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `AWorldInteractVolume` derives from `APhysicsVolume`; its priority vs other physics volumes follows engine volume priority rules.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) InteractiveWorld tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
