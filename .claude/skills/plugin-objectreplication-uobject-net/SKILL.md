---
name: plugin-objectreplication-uobject-net
description: "Replicate Blueprint UObjects with ObjectReplication: UORManagerComponent registered subobject list, UORReplicatedObject (ReplicationState, RPC routing via outer actor), register/unregister, destroy rules. Use when Blueprint UObjects must replicate."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, ue-replication-specialist, gameplay-programmer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin ObjectReplication (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [ObjectReplication]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [network-programmer, qa]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["UObject replication", "subobject", "UORManagerComponent", "UORReplicatedObject", "registered subobject list", "Blueprint replication"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `ObjectReplication`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/ObjectReplication`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# ObjectReplication: replicating Blueprint UObjects (inventory items, quests) as registered subobjects

Plain UObjects do not replicate, and Blueprint alone cannot make them. This plugin provides a base class for replicated Blueprint objects and a manager component that registers them in the engine's registered-subobject list, so items, quests or abilities can be objects instead of actors. The rules about outer, authority and destruction are where multiplayer bugs come from.

## What the plugin contains (read-only analysis)

- `Source/ObjectReplication/Public/ORManagerComponent.h` (`UORManagerComponent`): `RegisterReplicatedObject`, `UnregisterReplicatedObject(obj, bDestroyObject)`, `GetRegisteredReplicatedObjects`; constructor sets `SetIsReplicatedByDefault(true)` and, on UE 5.1+, `bReplicateUsingRegisteredSubObjectList = true` and calls `AddReplicatedSubObject` / `RemoveReplicatedSubObject`.
- `Public/ORReplicatedObject.h` (`UORReplicatedObject`): replicated `ReplicationState` (Replicates / DoNotReplicate) drives `IsSupportedForNetworking`; `GetLifetimeReplicatedProps` adds the Blueprint replication list; `GetOwningActor()` = `GetTypedOuter<AActor>()`; RPCs route through the outer's `GetFunctionCallspace` and the owner actor's net driver.
- `ObjectReplicationEditor`: asset factories and type actions so "Replicated Object" and "Manager Component" Blueprints can be created from the content browser.
- Allow list Win64, Mac, Linux (and more); runtime + editor modules.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `ObjectReplication` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list includes Win64. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- Inventory items, quest states or ability data must be Blueprint UObjects that replicate.
- A replicated object shows up late, twice or never on clients.

## When not to use

Actor or component replication basics (`ue-replication-specialist` agent skills), GAS attributes (`ue-gas-setup`).

## Workflow

1. Create objects on the server only, with the owning actor (the one with the manager component) as the outer; `GetOwningActor` walks outers, so an outer of the wrong actor routes RPCs and relevancy wrongly.
2. Register each object with `RegisterReplicatedObject` immediately after creation; unregister before dropping the last reference, passing `bDestroyObject` true when it should die on clients too.
3. Mark replicated properties in the object Blueprint as usual; they replicate only while `ReplicationState` is Replicates.
4. Call Server/Client RPCs on the object only when the owning actor has a net connection owner (for Server RPCs the client must own the actor).
5. Keep the object count per actor bounded and measure bandwidth with `stat net` in a two-client test.
6. Test late join: connect a client after objects exist and confirm they arrive with current values.

## Verify

- Two-client PIE: object properties match on both clients after changes and after late join.
- Unregister with destroy removes the object on clients (no stale reference in client logs).

## Gotchas found in the plugin

- Objects created on a client never replicate.
- Forgetting to unregister keeps the subobject alive in the replication list (leak).
- Server RPCs from a client that does not own the actor are dropped.
- Switching `ReplicationState` to DoNotReplicate stops updates but leaves the client copy.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Replicating UObjects (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicating-uobjects-in-unreal-engine?application_version=5.7)
- [Replicating UObjects (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicating-uobjects-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/ObjectReplication/` (read-only; never copied into the project)

## Related skills

- `plugin-resourcecomp-health-widgets-net`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Blueprint UObjects are replicated with the ObjectReplication plugin. Do NOT use it for: Actor or component replication basics (`ue-replication-specialist` agent skills), GAS attributes (`ue-gas-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Create on server with the manager's actor as outer.
3. Register on creation and unregister (with destroy flag decided) on removal.
4. Mark replicated properties and keep ReplicationState Replicates while needed.
5. Use RPCs only through owned actors.
6. Measure bandwidth and test late join with two clients.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER create replicated objects on clients.
- NEVER use an outer other than the actor that holds the manager component.
- NEVER drop a registered object without unregistering it.
- NEVER ship a product build with this `licencja_nieznana` plugin; use own C++ with the registered subobject list for P.P.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a two-client PIE log or capture showing property sync, late-join sync, unregister-destroy, and a `stat net` figure for the planned object count.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Server-side creation with correct outer
- [ ] Register/unregister symmetric
- [ ] RPCs only via owned actors
- [ ] Late join verified
- [ ] Bandwidth measured

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `ObjectReplication` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list includes Win64. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the plugin relies on the 5.1+ registered subobject list; custom `ReplicateSubobjects` overrides in project classes must not bypass it.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) ObjectReplication tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Replicating UObjects (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicating-uobjects-in-unreal-engine?application_version=5.7)
- [Replicating UObjects (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/replicating-uobjects-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
