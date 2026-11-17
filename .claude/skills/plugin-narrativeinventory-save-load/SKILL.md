---
name: plugin-narrativeinventory-save-load
description: "MUST use when Narrative Inventory contents are saved or loaded (UNarrativeInventoryComponent Save/Load/DeleteSave, UInventorySaveGame, FNarrativeSavedItem). Covers per-player slot names and what the save does not keep."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, network-programmer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin NarrativeInventory (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [NarrativeInventory]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [gameplay-programmer, qa]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (Fab 2.0.4); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (Fab 2.0.6); workflow NOT ASSESSED until run"
  trigger_keywords: ["Narrative Inventory save", "UInventorySaveGame", "FNarrativeSavedItem", "inventory save slot", "SaveGameToSlot"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `NarrativeInventory`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Narrativ07a4bccfee74V7`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Narrative Inventory: saving and loading inventories (UInventorySaveGame)

The component saves itself to a `USaveGame` slot: currency plus, per item, its class, quantity, active and favourite flags. That is enough for simple items but loses any per-instance state, and the default slot name is shared, so two players on one server overwrite each other. Fab purchase (Narrative Tools, Inc.); no licence file in the plugin, headers say "Copyright Narrative Tools 2025"; tagged `licencja_nieznana` in CCGS (proprietary, learning and tests only).

## What the plugin contains (read-only analysis)

- `InventoryComponent.h`: `Save(SaveName = "NarrativeInventorySaveData", Slot = 0)` and `Load(...)` are `BlueprintAuthorityOnly`; `DeleteSave(...)` is not.
- `InventorySaveGame.h`: `UInventorySaveGame` with `SavedCurrency` and `SavedItems` (`TArray<FNarrativeSavedItem>`); `FNarrativeSavedItem` stores `ItemClass`, `Quantity`, `bActive`, `bFavourited` (`UPROPERTY(SaveGame)`).
- `Private/InventoryComponent.cpp` `Save`: `UGameplayStatics::CreateSaveGameObject` + `SaveGameToSlot`; synchronous.
- `Load`: returns false if the slot does not exist; otherwise deactivates active items, empties `Items`, restores currency and re-adds items by class; the deactivate loop dereferences each entry of `Items` without a null check.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Narrative Inventory 2.0.4 (Narrative Tools, Inc., Fab) installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Narrativ07a4bccfee74V7/` (binaries shipped by Fab). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Narrative Inventory 2.0.6 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Narrativaf898603655bV8/`. Source compared with the 5.7 copy (2026-11-17): the public API is identical; 2.0.6 only re-enables three `LogTemp` warnings in the stacking path of `TryAddItem_Internal` and adds the object name to two equipment warnings. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Player or container inventories must persist between sessions.
- A save/load round-trip test is written for inventories.

## When not to use

the project-wide save architecture (`ue-cpp-savegames`, `plugin-dynamicsave-manager-setup`), item RPCs (`plugin-narrativeinventory-server-items`).

## Workflow

1. Decide the owner of persistence: the plugin slot per inventory, or your own save system that reads `Items`/`Currency` and writes them into the project save (preferred when other systems also save).
2. If you use the plugin slot, build a unique `SaveName` per player and per container (for example a stable player id plus the container's save id); never keep the default name in multiplayer.
3. Call `Save`/`Load` on the server only (they are authority-only) and at safe points; `SaveGameToSlot` is synchronous, so avoid calling it every frame or during combat spikes.
4. List the per-instance item state your game needs (durability, custom stats, attachments). The plugin saves only class, quantity, active and favourite flags; anything else needs a subclass of the save object or your own record.
5. Guard `Load` against null entries in `Items` (or make sure none exist) before calling it.
6. Write a round-trip test: fill, save, clear, load, compare class/quantity/active/currency; repeat with two players on one server to prove slots do not collide.

## Verify

- Round-trip comparison shows identical classes, quantities, active flags and currency.
- Two players on one server keep separate inventories after save and load.

## Gotchas found in the plugin

- Default slot name is shared by every component.
- Per-instance item properties are lost.
- `Load` empties `Items` before reading, so a failed cast leaves an empty inventory.
- `DeleteSave` is client-callable.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Saving and Loading Your Game (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.7)
- [Saving and Loading Your Game (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Narrativ07a4bccfee74V7/` (read-only; never copied into the project)

## Related skills

- `ue-cpp-savegames`
- `disc-save-systems`
- `plugin-narrativeinventory-server-items`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Narrative Inventory contents are saved, loaded or tested for persistence. Do NOT use it for: the project-wide save architecture (`ue-cpp-savegames`, `plugin-dynamicsave-manager-setup`), item RPCs (`plugin-narrativeinventory-server-items`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Decide plugin slot versus project save system.
3. Use a unique save name per player and container.
4. Save and load on the server at safe points.
5. Extend the record for per-instance item state.
6. Run the round-trip and two-player collision test.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); the plugin is installed for both pins (2.0.4 on 5.7.4, 2.0.6 on 5.8.4), so check the version folder of the active pin before citing a line.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER use the default `SaveName` for more than one inventory in a multiplayer game.
- NEVER call `Load` or `Save` from a client.
- NEVER assume durability or other per-item fields survive a plugin save.
- NEVER ship this `licencja_nieznana` plugin's save format in P.P. without clearance; your own record format is `wlasny_PP`.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the save-name scheme, the list of saved fields versus game-required fields, and the logs of the round-trip and two-player tests.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Persistence owner decided
- [ ] Unique save names
- [ ] Server-only save and load
- [ ] Per-instance state handled
- [ ] Round-trip test passed
- [ ] Two-player collision test passed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Narrative Inventory 2.0.4 (Narrative Tools, Inc., Fab) installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Narrativ07a4bccfee74V7/` (binaries shipped by Fab). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Narrative Inventory 2.0.6 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Narrativaf898603655bV8/`. Source compared with the 5.7 copy (2026-11-17): the public API is identical; 2.0.6 only re-enables three `LogTemp` warnings in the stacking path of `TryAddItem_Internal` and adds the object name to two equipment warnings. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `Save`/`Load` are `BlueprintAuthorityOnly`, so calling them from a client Blueprint silently does nothing.
- 5.8.4: identical in 2.0.6.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) NarrativeInventory tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Saving and Loading Your Game (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.7)
- [Saving and Loading Your Game (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
