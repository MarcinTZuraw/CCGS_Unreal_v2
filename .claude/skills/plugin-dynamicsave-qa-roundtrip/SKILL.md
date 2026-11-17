---
name: plugin-dynamicsave-qa-roundtrip
description: "QA plan for DynamicSaveSystem saves: round-trip matrix (placed/spawned/destroyed/hidden/moved actors, object-per-class, level name), version drift and slot listing checks. Use when save/load is tested or a save bug is triaged."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-tester, qa-lead, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin DynamicSaveSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [DynamicSaveSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [qa]
  content_kinds: [blueprint, map]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["save load test", "round trip", "save corruption", "regression", "DynamicSaveSystem QA"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `DynamicSaveSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/DynamicSaveSystem`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# DynamicSaveSystem: QA round-trip and regression plan for reflection-based saves

A reflection-based save breaks in predictable places: renamed properties, spawned actors with new names, objects sharing a class, destroyed actors that come back. This QA plan targets those places with a fixed matrix and turns each failure into a reproducible bug report.

## What the plugin contains (read-only analysis)

- `UDynamicSaveComponent` flags `isDestroyed`, `isHidden`, `ActorTransform` and `HandleOwnerDestroyed` (owner destruction is recorded so load can remove the actor).
- `UDynamicSaveGame` stores `LevelName`; the manager exposes `ListSaveGameFiles()` (uses `IFileManager::FindFiles`).
- Keys: actors by `GetPathName()`, objects by class path, components by path or class path (see `Private/DynamicSaveManager.cpp`).
- Event `GameLoaded` and flag `AlreadyLoaded` signal completion; components poll `CheckAlreadyLoaded` every 0.1 s until then.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `DynamicSaveSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A build adds or changes save-relevant properties.
- A player report says an item came back, a door closed again, or a save vanished from the list.

## When not to use

Designing the save setup (`plugin-dynamicsave-manager-setup`) or generic flaky-test triage (`test-flakiness`).

## Workflow

1. Matrix rows: placed actor moved; placed actor destroyed; placed actor hidden; spawned actor kept; spawned actor destroyed; two objects of one class; property renamed between builds; save from level A loaded in level B.
2. For each row write the expected result, run save -> quit PIE -> start PIE -> load, and record actual result.
3. Version drift: save with build N, change a `SaveGame` property name in build N+1, load; expect the value to be lost silently - log it as a migration requirement.
4. Check `ListSaveGameFiles()` against the files in `Saved/SaveGames` after each save.
5. Inspect suspicious saves as JSON with `plugin-converttools-sav-json-inspection` and attach the JSON to the bug.
6. File bugs with the matrix row ID, the save file and the JSON dump.

## Verify

- Filled matrix with PASS/FAIL per row and links to captures.
- Bug reports that reference the row ID and the JSON dump.

## Gotchas found in the plugin

- Components poll every 0.1 s until the manager reports loaded; a missing manager means endless polling.
- Renamed properties lose data without an error.
- Spawned actors are the most fragile row.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Saving and Loading Your Game (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.7)
- [Saving and Loading Your Game (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/DynamicSaveSystem/` (read-only; never copied into the project)

## Related skills

- `plugin-dynamicsave-manager-setup`
- `plugin-converttools-sav-json-inspection`
- `regression-suite`
- `bug-report`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when save/load built on DynamicSaveSystem is tested, regressed or a save bug is triaged. Do NOT use it for: Designing the save setup (`plugin-dynamicsave-manager-setup`) or generic flaky-test triage (`test-flakiness`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Prepare the round-trip matrix with expected results per row.
3. Execute each row with a full PIE restart between save and load.
4. Run the version-drift row with a renamed SaveGame property.
5. Compare `ListSaveGameFiles()` output with the save folder content.
6. Attach JSON dumps and the matrix row ID to every failure report.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER mark a save test PASS without a full PIE restart between save and load.
- NEVER edit a save file by hand and then use it as evidence for a game bug.
- NEVER close a save bug without attaching the save file and its JSON dump.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the filled round-trip matrix from a 5.7.4 run with PASS/FAIL per row, save files and JSON dumps for failures, and the version-drift result.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] All eight matrix rows executed
- [ ] Full restart between save and load
- [ ] Version-drift behaviour documented
- [ ] Slot listing matches disk
- [ ] Failures carry save file and JSON dump

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `DynamicSaveSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: PIE keeps some objects alive between runs only within one session; always restart PIE, not just reload the level.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) DynamicSaveSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Saving and Loading Your Game (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.7)
- [Saving and Loading Your Game (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
