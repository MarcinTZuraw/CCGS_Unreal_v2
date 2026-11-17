---
name: plugin-dynamicsave-manager-setup
description: "Set up DynamicSaveSystem: ADynamicSaveManager filters (actor/component/object classes, SaveGame-flag-only), UDynamicSaveComponent per actor, slot calls and keying by path name. Use when a prototype saves world state with this plugin."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, systems-designer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin DynamicSaveSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [DynamicSaveSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [gameplay-programmer]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["save game", "ADynamicSaveManager", "UDynamicSaveComponent", "SaveGame flag", "autosave"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `DynamicSaveSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/DynamicSaveSystem`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# DynamicSaveSystem: reflection-based world save with ADynamicSaveManager and UDynamicSaveComponent

DynamicSaveSystem walks actors and objects by class, serialises their reflected properties (by default only those marked `SaveGame`) and writes everything to one `USaveGame` slot. It is quick to adopt, but its keys and its synchronous slot calls decide what survives a reload, so the setup must be deliberate.

## What the plugin contains (read-only analysis)

- `Source/DynamicSaveSystem/Public/DynamicSaveManager.h`: `GetDynamicSaveManager()`, `SaveGame(SaveGameName)`, `loadGame(SaveGameName)`, `AutoSaveGame()`, `ListSaveGameFiles()`, `SaveActor`, `SaveObject`, `SaveActorsDynamic`, `LoadActorsFromSavedData`, `SerializeObjectToBinary`/`DeserializeBinaryToObject`; config `FilterActors`, `FilterComponents`, `ExcludedComponents`, `FilterObjects`, `SaveOnly_SaveGamePropertyFlag` (true); event `GameLoaded`; flag `PreventManualSaves`.
- `Source/DynamicSaveSystem/Public/DynamicSaveComponent.h`: `ControlSpawning`, `ControlHidden`, `ControlTransform`, `isDestroyed`, `isHidden`, `ActorTransform`, `LoadActorOwner`, `TriggerSaveData`, `HandleOwnerDestroyed`.
- `Source/DynamicSaveSystem/Public/DynamicSaveGame.h`: `UDynamicSaveGame : USaveGame` with `ActorSavingMAP`, `ObjectSavingMAP`, `LevelName`, `CustomBinaryData`.
- `Private/DynamicSaveManager.cpp`: `UGameplayStatics::SaveGameToSlot(..., 0)`/`LoadGameFromSlot(..., 0)` (synchronous, user index 0); actors keyed by `GetPathName()`, objects keyed by class path (`ObjectSavingMAP.Add(Target->GetClass()->GetPathName(), ...)`); `GetAllActorsOfClass` per filtered class; property walk checks `CPF_SaveGame`.
- Content (names only): `DSM`, `DSMGameInstance`, `TestSave`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `DynamicSaveSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A prototype needs save/load of placed actors (opened doors, picked items, moved props) quickly.
- Loading restores the wrong actors or loses runtime-spawned ones.

## When not to use

Production save architecture (`ue-cpp-savegames`, `disc-save-systems`) or save-file inspection (`plugin-converttools-sav-json-inspection`).

## Workflow

1. Place one save manager per world and fill `FilterActors`/`FilterComponents`/`FilterObjects` with the smallest class set; every listed class costs a `GetAllActorsOfClass` per save.
2. Keep `SaveOnly_SaveGamePropertyFlag` on and mark exactly the persistent properties `UPROPERTY(SaveGame)`; review the list with design.
3. Add `UDynamicSaveComponent` to actors whose spawned/hidden/transform state must persist and set `ControlSpawning`, `ControlHidden`, `ControlTransform` explicitly.
4. Understand keys: placed actors are keyed by path name (stable), runtime-spawned actors get generated names that can differ between sessions; give spawned actors an own stable ID before relying on this plugin.
5. Objects saved with `SaveObject` are keyed by class path: only one object per class survives.
6. Treat saves as hitches: the slot calls are synchronous; save at checkpoints or behind a loading/transition screen.

## Verify

- Unreal Insights or `stat unit` capture across a save call in the largest level (hitch length).
- Round-trip test: change 10 placed and 5 spawned actors, save, restart PIE, load, compare.

## Gotchas found in the plugin

- Runtime-spawned actors are matched by generated names; the match can fail after a restart.
- Only one object per class survives `SaveObject`.
- Synchronous slot I/O on the game thread, slot user index 0 only.
- Win64 only.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Saving and Loading Your Game (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.7)
- [Saving and Loading Your Game (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/DynamicSaveSystem/` (read-only; never copied into the project)

## Related skills

- `plugin-dynamicsave-qa-roundtrip`
- `plugin-converttools-sav-json-inspection`
- `ue-cpp-savegames`
- `disc-save-systems`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when world state is saved or loaded with the DynamicSaveSystem plugin manager or component. Do NOT use it for: Production save architecture (`ue-cpp-savegames`, `disc-save-systems`) or save-file inspection (`plugin-converttools-sav-json-inspection`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. List persistent state per actor class and map it to `SaveGame` properties and component flags.
3. Configure the manager filters with the minimal class set and record the count of actors found per class.
4. Decide the ID strategy for runtime-spawned actors and for multiple objects of one class (plugin keys by path name and by class path).
5. Run the save/load round-trip test map (see `plugin-dynamicsave-qa-roundtrip`).
6. Measure the save hitch in the largest level.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER save on every frame or in tight gameplay moments; slot calls are synchronous.
- NEVER rely on this plugin for runtime-spawned actors without an own stable ID.
- NEVER save two objects of the same class with `SaveObject` and expect both back.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the persistent-state list, filter configuration with actor counts, the 5.7.4 round-trip log, and an Insights or stat capture of the save hitch.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Persistent properties are marked SaveGame and reviewed
- [ ] Filters list only needed classes
- [ ] Spawned actors have a stable ID strategy
- [ ] Save points avoid gameplay hitches
- [ ] Round-trip test passed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `DynamicSaveSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `UGameplayStatics::AsyncSaveGameToSlot` exists in the engine but the plugin does not use it; an own wrapper is needed for async saves.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) DynamicSaveSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Saving and Loading Your Game (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.7)
- [Saving and Loading Your Game (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
