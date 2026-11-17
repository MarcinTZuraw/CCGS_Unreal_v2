---
name: plugin-simpleinventory-bag-shop
description: "MUST use when SimpleInventorySystem components are used (UAC_Item pickups, UAC_ItemsBag, UAC_Shop with FS_Item / FS_ShopItem). Lists its name-based identity, return-value and tick pitfalls. Single-player only."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, economy-designer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin SimpleInventorySystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [SimpleInventorySystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [gameplay-programmer, designer, qa]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (Fab 0.5); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (Fab 0.5, same source); workflow NOT ASSESSED until run"
  trigger_keywords: ["SimpleInventorySystem", "UAC_ItemsBag", "UAC_Item", "UAC_Shop", "FS_Item", "item bag", "shop list"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `SimpleInventorySystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SimpleIn9adc04d3cff8V6`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# SimpleInventorySystem: item bag, pickups and a shop list (single-player)

SimpleInventorySystem is three small components: `UAC_Item` on a pickup actor, `UAC_ItemsBag` on the player holding a `TArray<FS_Item>`, and `UAC_Shop` holding `FS_ShopItem` entries. It is enough for a prototype but has no replication, no save, identifies items by their display name and reports success in cases where nothing was stored. Fab purchase (Mecanes); headers say "All Rights Reserved"; no licence file; tagged `licencja_nieznana`.

## What the plugin contains (read-only analysis)

- `Public/AC_Item.h`: `UAC_Item` with `FS_Item Item`, `AddToBag(Actor, DestroyActor)` and `hasSpaceFor(Actor)`.
- `Public/AC_ItemsBag.h`: `UAC_ItemsBag` with `ItemsBag` (`TArray<FS_Item>`), `BagImage`, `SetItemQuantity`, `SetItemQuantityByIndex`, `RemoveItem`, `RemoveItemByIndex` (Blueprint), `AddItem`/`SetItem`/`AddNewItem` (`UFUNCTION()` only).
- `Public/AC_Shop.h`: `UAC_Shop` with `Name`, a list of `FS_ShopItem` (`IsPurchased`, `OnSale`, `Price`, `PromoPrice`, `currency` default "$", `Item`), `AddItemToShop`, `RemoveItemFromShop`, `RemoveItemFromShopByIndex`.
- `FS_Item`: `isStackable`, `Image` (`FS_ItemImage`), `Name`, `Description`, `Type` (`EE_ObjectType`: Object, Restaure, Shield, Weapon), `Quantity`, `Limit`; `operator==` compares `Name` only.
- `Private/AC_Item.cpp` `AddToBag`: the component-count guard uses `&&`, so it only fails when both counts differ from 1; it returns true after `AddItem` even when the stack was already at `Limit` and nothing was added.
- All three components enable ticking (`bCanEverTick = true`) with an empty tick; `SetItemQuantity` writes `UE_LOG(LogTemp, Display, ...)` debug lines.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | SimpleInventorySystem 0.5 (Mecanes, Fab) installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SimpleIn9adc04d3cff8V6/` (C++ only, no Content). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | SimpleInventorySystem 0.5 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/SimpleIn987dffd589c3V7/`; source identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A prototype needs a simple pickup-to-bag flow or a shop list.
- Existing use of these components is reviewed before a vertical slice.

## When not to use

networked inventories (`plugin-narrativeinventory-server-items`), grid inventories (`plugin-gridinventory-grid-placement`), economy balancing (`economy-designer` docs).

## Workflow

1. Give every item a stable unique `Name` key (or wrap the struct with your own id): stacking, removal and quantity changes all match by `Name`.
2. Check `hasSpaceFor` before `AddToBag`, and after the call compare the bag quantity to confirm something was stored; do not trust the return value alone.
3. Set `DestroyActor` true only when the whole pickup quantity was taken; with a partial stack the pickup keeps the remainder in `Item.Quantity`.
4. Disable ticking on the three components in your subclasses or Blueprint defaults (`PrimaryComponentTick.bCanEverTick`/`SetComponentTickEnabled(false)`).
5. Implement purchase logic yourself on top of `UAC_Shop` (currency check, `PromoPrice` when `OnSale`, marking `IsPurchased`); the plugin only stores the list.
6. Keep the system single-player, or mirror its state into your own replicated and saved data; it has neither.

## Verify

- Test log shows a full stack pickup rejected (bag quantity unchanged) and a partial pickup leaving the remainder on the actor.
- Profiler or `stat game` shows no tick cost from the three components.

## Gotchas found in the plugin

- Two different items with the same `Name` merge.
- `AddToBag` can return true without storing anything.
- The component-count guard is weaker than it looks (`&&`).
- Empty ticks on every component.
- Debug `LogTemp` lines in `SetItemQuantity`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Components (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/components-in-unreal-engine?application_version=5.7)
- [Components (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/components-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SimpleIn9adc04d3cff8V6/` (read-only; never copied into the project)

## Related skills

- `plugin-narrativeinventory-server-items`
- `plugin-gridinventory-grid-placement`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when SimpleInventorySystem bag, pickup or shop components are used or reviewed. Do NOT use it for: networked inventories (`plugin-narrativeinventory-server-items`), grid inventories (`plugin-gridinventory-grid-placement`), economy balancing (`economy-designer` docs).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Use unique item names as keys.
3. Check space and verify the stored quantity after AddToBag.
4. Handle partial pickups before destroying the actor.
5. Disable the empty ticks.
6. Write own purchase, replication and save logic.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); SimpleInventorySystem 0.5 is installed for both pins with identical source.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER rely on the `AddToBag` return value as proof that the item was stored.
- NEVER give two item types the same `Name`.
- NEVER use this plugin as networked or persistent state without your own layer.
- NEVER ship this `licencja_nieznana` plugin in P.P.; write your own bag as `wlasny_PP`.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the item-name key table, the pickup test log (full, partial, duplicate-name cases), the tick check, and the purchase-logic design.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Unique item names
- [ ] Stored quantity verified after pickup
- [ ] Partial pickups handled
- [ ] Ticks disabled
- [ ] Own purchase logic
- [ ] Networking and save decision recorded

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | SimpleInventorySystem 0.5 (Mecanes, Fab) installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/SimpleIn9adc04d3cff8V6/` (C++ only, no Content). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | SimpleInventorySystem 0.5 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/SimpleIn987dffd589c3V7/`; source identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `AddItem`, `SetItem` and `AddNewItem` are `UFUNCTION()` without `BlueprintCallable`; Blueprint code must go through `AddToBag`.
- 5.8.4: same source as 5.7.4.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) SimpleInventorySystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Components (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/components-in-unreal-engine?application_version=5.7)
- [Components (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/components-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
