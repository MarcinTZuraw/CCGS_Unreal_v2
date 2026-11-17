---
name: plugin-gridinventory-grid-placement
description: "MUST use when items are placed in a GridInventory grid (UInventory, FInventorySlot, UGridItem): fit and overlap checks, rotation, stacking, splitting, multiple slots per UInventoryAsset. Single-player only; 5.7.4 only."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, systems-designer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin GridInventory (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [GridInventory]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [gameplay-programmer, designer, qa]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (Fab 0.3.4); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["GridInventory", "grid inventory", "UInventory", "UGridItem", "CanFitItem", "item rotation", "stack split", "Tetris inventory"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `GridInventory`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/GridInvebb5b504a73f0V4`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# GridInventory: grid placement, overlap, rotation, stacking and splitting

GridInventory places `UGridItem` objects with a width and height into one or more rectangular slots defined in a `UInventoryAsset`. `TryAddItem` searches for space; the lower-level `AddItemInSlot` and `SplitItemToSlot` do not check anything, so callers must run `CanFitItem` first. The plugin has no replication and no save code. Fab purchase (Solar Corp); headers say "All right reserved"; no licence file; tagged `licencja_nieznana` (proprietary, learning and tests only). Two files (`GridGameplayMessageSubsystem.h`, `GameplayMessageTypes2.h`) state they are based on Lyra example code (Epic).

## What the plugin contains (read-only analysis)

- `Public/Inventory.h`: `UInventory` (`InitInventory(UInventoryAsset*)`, `TryAddItem`, `CanAddItem`, `CanFitItem(Item, SlotIndex, StartingTile, StopIfFirstTileOccupied, IgnoreSelfItem, OutTopLeft)`, `AddItemInSlot`, `SplitItemToSlot`, `StackItems`, `TransferItemsStack`, `RemoveItemFromSlot`, `RemoveItem`, `GetAllItems`, `TryGetItemFromPos`, events `OnItemAdded(Item, TopLeft, SlotIndex)` / `OnItemRemoved`).
- `FInventorySlot`: `SlotDimension`, grid cells (`FInventoryGridCell::AssociatedItem`), `CanFitItem`, `TryAddItem`, `RemoveItem`.
- `Public/GridItem.h`: `UGridItem` (EditInlineNew): `Dimensions`, rotation (`ToggleRotate`, `SetIsRotated`, `GetIsRotated`), stacking (`IsStackable`, `IsMaxStacksReached`, `SetCurrentStacks`, `CanStackWith`), item-on-item interaction (`CanInteractWithItem` / `TryInteractWithItem`, BlueprintNativeEvent), `ItemTags`, generated icons (`bUseGeneratedIcons`, `GenerateIcon`).
- `Public/InventoryAsset.h`: `UInventoryAsset` with `FInventoryDefinition` (`GridCellSize`, line colour/thickness, `ActionsToGrant`) and instanced `InventorySlots`; edited in a custom asset editor (`GridInventoryEditor`, `GridDrawer`). `UInventoryComponent` (`InitialItems`, `InventoryAsset`, `InitInventory`, `GetInventory`).
- `Private/Inventory.cpp`: `TryAddItem` rejects an item already present (`ensureAlwaysMsgf`) and tries slots in order; `AddItemInSlot` writes without a fit or index check; `SplitItemToSlot` duplicates the item with the new stack count and does not reduce the source stack.
- No `Replicated`, `Server` or `Client` specifier anywhere in the runtime module; no SaveGame code.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | GridInventory 0.3.4 (Solar Corp, Fab) installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/GridInvebb5b504a73f0V4/` (runtime, editor and K2 node modules; depends on EnhancedInput). Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: GridInventory is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- A Tetris-style grid inventory is built or tuned for a single-player game.
- Fit, overlap, rotation, stacking or split behaviour is tested.

## When not to use

multiplayer inventories (`plugin-narrativeinventory-server-items`), grid UI windows and icons (`plugin-gridinventory-ui-windows`), list-style bags (`plugin-simpleinventory-bag-shop`).

## Workflow

1. Design the slots in a `UInventoryAsset` (dimensions per slot, cell size) and the item footprints (`Dimensions`, rotation allowed or not, stack limit).
2. Add items through `TryAddItem` unless you control the exact cell; for manual placement call `CanFitItem` (with `IgnoreSelfItem` when moving an item inside its own inventory) and only then `AddItemInSlot` with a valid slot index.
3. When splitting, call `SplitItemToSlot` and then reduce the source with `SetCurrentStacks(Source - Split)`; check `CanFitItem` for the target cell first.
4. Merge stacks with `StackItems` / `TransferItemsStack` and read `OutWasFullTransfer` to decide whether to remove the giver.
5. Treat the system as single-player: if the game is networked, keep authoritative inventory state elsewhere and use GridInventory only as a local view, or write your own replicated layer.
6. Persist inventories yourself (item class, dimensions, rotation, stacks, slot index, top-left cell); the plugin has no save path.
7. Write automation or functional tests for: full slot rejection, overlap rejection, rotated fit, split conservation (total stacks unchanged) and duplicate-add rejection.

## Verify

- Tests show overlap and out-of-bounds placements rejected and rotated fits accepted.
- Total stack count is unchanged after any split or merge sequence.

## Gotchas found in the plugin

- `AddItemInSlot` and `SplitItemToSlot` skip fit and index checks.
- `SplitItemToSlot` duplicates stacks unless the caller reduces the source.
- Adding the same item twice fires an `ensureAlways`.
- No replication or save support.
- The event code derived from Lyra keeps Epic's licence terms for those parts.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Gameplay Tags (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-gameplay-tags?application_version=5.7)
- [Gameplay Tags (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-gameplay-tags?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/GridInvebb5b504a73f0V4/` (read-only; never copied into the project)

## Related skills

- `plugin-gridinventory-ui-windows`
- `ue-automation-tests`
- `ue-cpp-savegames`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when items are placed, rotated, stacked or split in a GridInventory grid. Do NOT use it for: multiplayer inventories (`plugin-narrativeinventory-server-items`), grid UI windows and icons (`plugin-gridinventory-ui-windows`), list-style bags (`plugin-simpleinventory-bag-shop`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Define slots and item footprints.
3. Place through TryAddItem or CanFitItem then AddItemInSlot.
4. Conserve stacks on split and merge.
5. Keep networking and saving outside the plugin.
6. Run the placement test set.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); GridInventory is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER call `AddItemInSlot` or `SplitItemToSlot` without a successful `CanFitItem` for that cell.
- NEVER use GridInventory as authoritative state in a multiplayer game.
- NEVER cite or use GridInventory on 5.8.4; report ENV_BLOCKED there.
- NEVER copy the plugin code (including its Lyra-derived message files) into P.P.; write your own grid logic as `wlasny_PP`.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the slot and footprint table, the test log for overlap, bounds, rotation, split conservation and duplicate add, and the note on how state is saved and networked.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Slots and footprints defined
- [ ] Manual placement guarded by CanFitItem
- [ ] Split and merge conserve stacks
- [ ] Networking decision recorded
- [ ] Own save path implemented
- [ ] Placement tests passed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | GridInventory 0.3.4 (Solar Corp, Fab) installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/GridInvebb5b504a73f0V4/` (runtime, editor and K2 node modules; depends on EnhancedInput). Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: GridInventory is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `CanFitItem` exists on `FInventorySlot` (two overloads, no slot index) and on `UInventory` (with a slot index guarded by `ensureAlways`); call the `UInventory` one from gameplay code, because `AddItemInSlot` itself indexes `InventorySlots` without any guard.
- 5.8.4: plugin not installed: ENV_BLOCKED.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) GridInventory tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Gameplay Tags (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-gameplay-tags?application_version=5.7)
- [Gameplay Tags (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-gameplay-tags?application_version=5.8)
<!-- skill-contract:end -->
