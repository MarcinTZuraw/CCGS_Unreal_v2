---
name: plugin-narrativeinventory-server-items
description: "MUST use when Narrative Inventory items are used, consumed, removed, looted or stored in multiplayer (UNarrativeInventoryComponent Server* RPCs, UNarrativeItem subobject replication). Adds the ownership checks the plugin leaves out."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, gameplay-programmer, security-engineer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin NarrativeInventory (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [NarrativeInventory]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [network-programmer, gameplay-programmer, qa]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (Fab 2.0.4); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (Fab 2.0.6); workflow NOT ASSESSED until run"
  trigger_keywords: ["Narrative Inventory", "UNarrativeInventoryComponent", "UNarrativeItem", "ServerUseItem", "ServerConsumeItem", "inventory replication", "loot vendor"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `NarrativeInventory`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Narrativ07a4bccfee74V7`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Narrative Inventory: server item RPCs, validation and item replication

Narrative Inventory is a networked component: items are `UNarrativeItem` subobjects replicated by the component, and every client action goes through a `Server, Reliable` RPC. The RPCs have no `WithValidation`, and several server paths accept any item pointer the client sends. This skill covers the call flow, the checks a project must add before shipping a multiplayer build, and the replication caveat for Iris. Fab purchase (Narrative Tools, Inc.); no licence file in the plugin, headers say "Copyright Narrative Tools 2025"; tagged `licencja_nieznana` in CCGS (proprietary, learning and tests only).

## What the plugin contains (read-only analysis)

- `NarrativeInventory/Public/InventoryComponent.h`: `UNarrativeInventoryComponent` (BlueprintSpawnableComponent) with `UseItem`, `ConsumeItem`, `RemoveItem`, `TryAddItemFromClass` (`BlueprintAuthorityOnly`), `TryAddFromLootTable`, `HasItem`, `FindItemByClass`, `GetSpaceForItem`, currency (`AddCurrency`/`SetCurrency`, authority only), weight and capacity setters, looting (`SetLootSource`, `RequestLootItem`, `RequestStoreItem`, `StopLooting`) and vendor prices (`GetBuyPrice`/`GetSellPrice`, BlueprintNativeEvent).
- RPCs (all `Server, Reliable`, none `WithValidation`): `ServerUseItem`, `ServerConsumeItem`, `ServerRemoveItem`, `ServerRequestLootItem`, `ServerRequestStoreItem`, `ServerStopLooting`; one `Client, Reliable` `ClientRefreshInventory`.
- Replicated state: `Items` (`ReplicatedUsing=OnRep_Items`), `Currency` (`OnRep_Currency`), `LootSource` (`OnRep_LootSource`). `Capacity` and `WeightCapacity` are not replicated and their setters have no authority check.
- `Private/InventoryComponent.cpp`: the server path of `UseItem` only checks that an item of the same class exists (`FindItemByClass(Item->GetClass())`); `RemoveItem` and `ConsumeItem` act on the passed pointer without checking that it belongs to this component's `Items`.
- Item replication uses the legacy `ReplicateSubobjects` override with `Channel->KeyNeedsToReplicate` and a per-item `RepKey` (`UNarrativeItem::MarkDirtyForReplication`); items are never registered with `AddReplicatedSubObject`.
- `UNarrativeItem` (`NarrativeItem.h`): `Quantity` (`OnRep_Quantity`), `bStackable`, `MaxStackSize`, `Weight`, `bConsumeOnUse`, `UseRechargeDuration`, `bCanActivate`/`bActive`, `OwningInventory`, `CanUse`, `CanBeRemoved`, `OnUse`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Narrative Inventory 2.0.4 (Narrative Tools, Inc., Fab) installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Narrativ07a4bccfee74V7/` (binaries shipped by Fab). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Narrative Inventory 2.0.6 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Narrativaf898603655bV8/`. Source compared with the 5.7 copy (2026-11-17): the public API is identical; 2.0.6 only re-enables three `LogTemp` warnings in the stacking path of `TryAddItem_Internal` and adds the object name to two equipment warnings. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Items are used, consumed, dropped, looted, stored or sold in a listen-server or dedicated-server game.
- A security or replication review covers the inventory.
- The project is about to switch to Iris or to the registered subobject list.

## When not to use

single-player-only inventories (`plugin-gridinventory-grid-placement`, `plugin-simpleinventory-bag-shop`), save files (`plugin-narrativeinventory-save-load`), generic RPC rules (`ue-replication-audit`).

## Workflow

1. List every client action that changes inventory state and map it to the plugin call: use -> `UseItem`/`ServerUseItem`, consume/drop -> `ConsumeItem`/`ServerConsumeItem`, remove -> `RemoveItem`/`ServerRemoveItem`, loot/store -> `RequestLootItem`/`RequestStoreItem`.
2. In a project subclass of `UNarrativeInventoryComponent`, override the server paths and reject an item unless `Items.Contains(Item)` (or, for loot, `LootSource->Items` contains it and the looter is the current `LootSource` user); clamp quantities to `Item->GetQuantity()`; log and drop the request otherwise.
3. For `UseItem`, check the exact instance, not only the class, and respect `UseRechargeDuration` on the server (`GetLastUseTime`) so a client cannot spam uses.
4. Set `Capacity` and `WeightCapacity` only on the server and replicate the values your UI needs (or derive them from data); the plugin setters are client-callable and not replicated.
5. Keep `TryAddItemFromClass`, `AddCurrency`, `SetCurrency` and `SetLootSource` on authority paths only (they are `BlueprintAuthorityOnly`); never expose them through a client RPC of your own without validation.
6. Before enabling Iris or `bReplicateUsingRegisteredSubObjectList` on the owner, add items to the registered subobject list (`AddReplicatedSubObject` on add, `RemoveReplicatedSubObject` on remove) in the subclass, or keep the legacy path; test that items still appear on clients.
7. Test with a dedicated server and two clients under packet lag: use, consume, loot from a vendor, store into a chest, and a forged request that sends another inventory's item pointer.

## Verify

- Server log shows the forged request (foreign item pointer) rejected and no change in either inventory.
- Clients see the same `Items`, quantities and currency as the server after each action, with and without packet lag.

## Gotchas found in the plugin

- `ServerConsumeItem`/`ServerRemoveItem` trust the pointer: a client that can reference a vendor or chest item can change it.
- `UseItem` validates by class only.
- Capacity setters are not authority-guarded and not replicated.
- Items vanish on clients if the owner switches to the registered subobject list without registering them.
- On 5.8.4 (2.0.6) every stack merge in `TryAddItem_Internal` prints a `LogTemp` warning; filter it, do not treat it as an error.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Replicating UObjects (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicating-uobjects-in-unreal-engine?application_version=5.7)
- [Replicating UObjects (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicating-uobjects-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Narrativ07a4bccfee74V7/` (read-only; never copied into the project)

## Related skills

- `ue-replication-audit`
- `ue-iris-replication`
- `plugin-narrativeinventory-save-load`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Narrative Inventory items change in a networked game or the inventory gets a replication or security review. Do NOT use it for: single-player-only inventories (`plugin-gridinventory-grid-placement`, `plugin-simpleinventory-bag-shop`), save files (`plugin-narrativeinventory-save-load`), generic RPC rules (`ue-replication-audit`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Map every client inventory action to its plugin RPC.
3. Add server-side ownership and quantity checks in a subclass.
4. Make capacity changes authority-only and replicated where needed.
5. Decide legacy versus registered subobject replication before Iris.
6. Run the dedicated-server test including a forged request.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); the plugin is installed for both pins (2.0.4 on 5.7.4, 2.0.6 on 5.8.4), so check the version folder of the active pin before citing a line.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship a multiplayer build with the unmodified `Server*` item RPCs: add ownership and quantity checks first.
- NEVER call `TryAddItemFromClass`, `AddCurrency` or `SetCurrency` from client code or from an unvalidated client RPC.
- NEVER enable Iris or the registered subobject list for an actor carrying this component without registering the item subobjects and re-testing.
- NEVER copy the plugin source into P.P.; subclass it in your own module or write your own component.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the action-to-RPC table, the subclass diff with the added checks, the dedicated-server log of the forged request being rejected, and a two-client comparison of items, quantities and currency.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every inventory action mapped to an RPC
- [ ] Ownership and quantity checks on the server
- [ ] Use recharge enforced on the server
- [ ] Capacity changes authority-only
- [ ] Subobject replication mode decided and tested
- [ ] Forged request test passed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Narrative Inventory 2.0.4 (Narrative Tools, Inc., Fab) installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Narrativ07a4bccfee74V7/` (binaries shipped by Fab). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Narrative Inventory 2.0.6 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/Narrativaf898603655bV8/`. Source compared with the 5.7 copy (2026-11-17): the public API is identical; 2.0.6 only re-enables three `LogTemp` warnings in the stacking path of `TryAddItem_Internal` and adds the object name to two equipment warnings. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `ServerUseItem` and friends compile without `_Validate` because they are declared without `WithValidation`; adding validation means overriding the server path in a subclass, not editing the plugin.
- 5.8.4: same API in 2.0.6; expect extra `LogTemp` warnings when stacks merge.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) NarrativeInventory tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Replicating UObjects (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicating-uobjects-in-unreal-engine?application_version=5.7)
- [Replicating UObjects (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicating-uobjects-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
