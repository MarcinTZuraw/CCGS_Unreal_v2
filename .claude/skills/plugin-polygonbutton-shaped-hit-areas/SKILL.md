---
name: plugin-polygonbutton-shaped-hit-areas
description: "Build UMG buttons with polygon hit areas using PolygonButton: UPolygonButton NormalizedPolygon (0..1 local coords), designer vertex editor, UPolygonOverlay for overlapping shapes, mouse-only hit test. Use when clickable areas are not rectangles."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, ux-designer, ue-umg-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin PolygonButton (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [PolygonButton]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [ui-programmer, ux-designer]
  content_kinds: [cpp, widget]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["polygon button", "custom hit area", "UPolygonButton", "map regions", "radial menu", "UPolygonOverlay"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PolygonButton`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/PolygonButton`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PolygonButton: buttons with polygon hit areas (map regions, radial menus, irregular icons)

UMG buttons are rectangles, so map regions, wedge-shaped radial menu items and overlapping icons steal each other's clicks. PolygonButton replaces the hit test with a polygon in normalised local coordinates and adds an overlay panel that lets overlapping polygon buttons coexist. It solves mouse and touch; gamepad navigation still sees rectangles.

## What the plugin contains (read-only analysis)

- `Source/PolygonButton/Public/PolygonButton.h` (`UPolygonButton : UButton`): `NormalizedPolygon` (`FPolygon2D` with `Vertices`), `SetPolygonVertices`, `GetPolygonVertices`.
- `Private/SPolygonButton.cpp`: mouse position converted with `AbsoluteToLocal` and divided by `GetLocalSize()`; clicks and hover outside the polygon are ignored; an empty polygon falls back to the normal rectangle.
- `Public/PolygonOverlay.h` / `PolygonOverlaySlot.h` (`UPolygonOverlay : UPanelWidget`, `AddChildToOverlay`): lets overlapping polygon buttons pass clicks to the shape actually under the cursor; `SPolygonOverlay::SupportsKeyboardFocus` is overridden.
- `PolygonButtonEditor`: `FPolygon2DStructCustomization` and a designer extension (`FPolygonButtonExtension`) to edit vertices in the UMG designer. Allow list: Win64, Android, IOS, Mac.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `PolygonButton` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Android, IOS, Mac. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A world map with clickable countries/regions, a radial wheel, or irregular icons is built.
- Overlapping buttons trigger the wrong item.

## When not to use

Rectangular buttons (plain UMG), screen management (`plugin-widgetmanager-layered-hud`).

## Workflow

1. Author vertices in the designer extension in normalised 0..1 coordinates of the button's own box; keep polygons convex or simple (no self-intersection).
2. Put overlapping shapes inside a `UPolygonOverlay` instead of a normal overlay, so the click reaches the shape under the cursor.
3. Match visuals to hit areas: the brush image and the polygon must line up at every resolution, so size the button with a fixed aspect (Scale Box or Size Box).
4. Add gamepad navigation explicitly (explicit navigation rules or a selection cursor), because focus navigation uses widget rectangles, not polygons.
5. Test with mouse at 3 resolutions and with touch on a device if mobile is targeted; record misclicks at the edges between shapes.

## Verify

- Edge-click test: clicks 5 px inside each border hit the right shape, 5 px outside hit the neighbour, at three resolutions.
- Gamepad can reach every shape.

## Gotchas found in the plugin

- Coordinates are normalised to the button box; stretching the button without fixed aspect misaligns art and hit area.
- Empty polygon means a full rectangle hit area.
- Focus navigation ignores polygons.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Enhanced Input (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.7)
- [Enhanced Input (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/PolygonButton/` (read-only; never copied into the project)

## Related skills

- `plugin-widgetmanager-layered-hud`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UMG buttons need polygon-shaped hit areas built with PolygonButton. Do NOT use it for: Rectangular buttons (plain UMG), screen management (`plugin-widgetmanager-layered-hud`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Author normalised, non-self-intersecting polygons per button.
3. Place overlapping shapes in UPolygonOverlay.
4. Lock button aspect so art and polygon align.
5. Add explicit gamepad navigation.
6. Run an edge-click test at three resolutions and record misclicks.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER use self-intersecting polygons.
- NEVER overlap polygon buttons outside a UPolygonOverlay.
- NEVER ship a polygon menu without gamepad navigation when gamepads are supported.
- NEVER ship a product build with this `licencja_nieznana` plugin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the edge-click test sheet at three resolutions, a designer screenshot of polygons over art, and the gamepad navigation pass.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Polygons normalised and simple
- [ ] Overlaps inside UPolygonOverlay
- [ ] Fixed aspect for art alignment
- [ ] Gamepad navigation added
- [ ] Edge-click test passed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `PolygonButton` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Android, IOS, Mac. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the editor module (designer extension) loads only in the editor; vertex editing in a packaged game must use `SetPolygonVertices`.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PolygonButton tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Enhanced Input (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.7)
- [Enhanced Input (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
