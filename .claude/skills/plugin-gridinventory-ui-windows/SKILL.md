---
name: plugin-gridinventory-ui-windows
description: "MUST use when GridInventory screens are built or switched: UInventoryLayoutWidget, UGridWindowsLayoutWidget draggable windows (inventory, inspect, split, transfer), item context actions and render-target icons. 5.7.4 only."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, ue-umg-specialist, ux-designer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin GridInventory (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [GridInventory]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [ui-programmer, designer, qa]
  content_kinds: [blueprint, cpp, texture]
  engine_574: "plugin installed (Fab 0.3.4); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["GridInventory UI", "UGridWindowsLayoutWidget", "UGridDraggableWindow", "inventory layout", "generated item icons", "UGridItemActionBase"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `GridInventory`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/GridInvebb5b504a73f0V4`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# GridInventory: inventory layouts, draggable windows, item actions and generated icons

The UI side of GridInventory is a set of UMG base classes: a layout widget that hosts one inventory, a window manager that opens draggable windows for inventories, item inspection, stack splitting and transfers, context-menu actions per item, and an icon generator that renders item meshes into textures. Example Widget Blueprints and actors ship in the plugin Content folder. Fab purchase (Solar Corp); headers say "All right reserved"; no licence file; tagged `licencja_nieznana` (proprietary, learning and tests only). Two files (`GridGameplayMessageSubsystem.h`, `GameplayMessageTypes2.h`) state they are based on Lyra example code (Epic).

## What the plugin contains (read-only analysis)

- `Widgets/InventoryLayoutWidget.h`: `UInventoryLayoutWidget::InitLayout(UInventory*)`, `InventoryWidgetClass`.
- `Widgets/DraggableWindow/GridWindowsLayoutWidget.h`: `ShowInventoryWindow`, `ShowInspectWindow`, `ShowSplitItemPopupWindow`, `ShowTransferringItemPopupWindow` (each takes an `FGridWindowSpecification`), `ClearLayout`, `MaxWindowsCount` (default 4), `NewWindowPositionOffset`.
- `GridDraggableWindow.h`: `UGridDraggableWindow` (`CloseWindow`, `FocusWindow`, `AddWidgetToContentSlot`, `OnDraggableWindowClosed`).
- `Actions/GridItemActionBase.h`: `UGridItemActionBase` with `ActionName`, `ExecuteAction(FGridActionContext)` / `BP_ExecuteAction`; actions granted per inventory (`FInventoryDefinition::ActionsToGrant`) or per owner (`IGridItemOwner::GetOwnerActionClasses`). Content examples: `BP_DiscardAction`, `BP_DropAction`, `BP_InspectAction`, `BP_OpenContainerAction`.
- `Subsystems/GridTextureGenerationSubsystem.h` + `Actors/GridRenderTargetActor.h`: spawns render-target actors to draw item icons (`UGridItem::GenerateIcon`, `bUseGeneratedIcons`).
- Content (107 files): `WBP_GridInventory`, `WBP_GridItem`, `WBP_InventoryLayout`, `WBP_PlayerInventory`, `WBP_EquipArea`, `BP_GridInventoryCharacter`, `BP_Stash`, `BP_GridItemPickupActor`/`BP_GridItemDropActor`, example `IA_*` inventory assets.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | GridInventory 0.3.4 (Solar Corp, Fab) installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/GridInvebb5b504a73f0V4/` (runtime, editor and K2 node modules; depends on EnhancedInput). Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: GridInventory is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- Inventory, stash or container screens are built on GridInventory.
- Layouts are switched at runtime (player inventory versus container windows) or item actions are added.

## When not to use

grid logic (`plugin-gridinventory-grid-placement`), CommonUI routing and focus (`ue-umg-commonui`), general HUD layers (`plugin-widgetmanager-layered-hud`).

## Workflow

1. Subclass the plugin widgets in project Widget Blueprints (do not edit the plugin Content); choose one window manager (`UGridWindowsLayoutWidget`) per screen.
2. Open windows through the `Show*Window` functions with a filled `FGridWindowSpecification`; decide what happens at `MaxWindowsCount` and close windows on screen exit with `ClearLayout`.
3. Switch layouts at runtime by closing the current windows and calling `InitLayout` on the new layout with the target `UInventory`; keep a single owner for input focus (CommonUI if the project uses it).
4. Add item actions as `UGridItemActionBase` subclasses, grant them through `ActionsToGrant` or `GetOwnerActionClasses`, and make `ExecuteAction` call your own gameplay code (drop, discard, use).
5. If generated icons are used, place the render-target actors away from gameplay space, limit how many icons generate per frame, and cache results; otherwise set `bUseGeneratedIcons` false and use authored thumbnails.
6. Test keyboard/gamepad navigation, window focus, the split popup with min/max stacks, and opening a container while the player inventory is open.

## Verify

- Screen test shows windows open, focus, close and respect the window limit; split popup conserves stacks.
- Icon generation does not spike frame time (stat unit capture) or icons are authored.

## Gotchas found in the plugin

- Window count is capped by `MaxWindowsCount` (default 4).
- Generated icons spawn actors in the world.
- Example content includes input assets and a character Blueprint; do not ship them.
- No gamepad-specific navigation is provided by the base classes.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [UMG UI Designer (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/umg-ui-designer-for-unreal-engine?application_version=5.7)
- [UMG UI Designer (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/umg-ui-designer-for-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/GridInvebb5b504a73f0V4/` (read-only; never copied into the project)

## Related skills

- `plugin-gridinventory-grid-placement`
- `ue-umg-commonui`
- `plugin-widgetmanager-layered-hud`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when GridInventory screens, windows, item actions or icons are built or switched. Do NOT use it for: grid logic (`plugin-gridinventory-grid-placement`), CommonUI routing and focus (`ue-umg-commonui`), general HUD layers (`plugin-widgetmanager-layered-hud`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Subclass plugin widgets in project assets.
3. Open and close windows through the window manager with a window limit.
4. Switch layouts with InitLayout on a single focus owner.
5. Implement item actions in own subclasses.
6. Decide generated versus authored icons and test navigation.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); GridInventory is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER edit or ship the plugin Content Widget Blueprints in P.P.; build project subclasses.
- NEVER let two widgets own input focus while a grid window is open.
- NEVER cite or use GridInventory on 5.8.4; report ENV_BLOCKED there.
- NEVER generate icons every frame; cache them or use authored thumbnails.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the widget subclass list, the window-limit and focus test log, the split popup test, and a `stat unit` capture during icon generation (or the decision to use authored icons).
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Project widget subclasses
- [ ] Window limit handled
- [ ] Layout switch tested
- [ ] Item actions in own code
- [ ] Icon strategy decided
- [ ] Gamepad navigation tested

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | GridInventory 0.3.4 (Solar Corp, Fab) installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/GridInvebb5b504a73f0V4/` (runtime, editor and K2 node modules; depends on EnhancedInput). Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: GridInventory is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: window functions take the specification by reference (`UPARAM(ref)`), so Blueprint callers must pass a variable, not a literal struct pin.
- 5.8.4: plugin not installed: ENV_BLOCKED.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) GridInventory tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [UMG UI Designer (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/umg-ui-designer-for-unreal-engine?application_version=5.7)
- [UMG UI Designer (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/umg-ui-designer-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
