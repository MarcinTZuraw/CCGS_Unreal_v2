---
name: plugin-converttools-sav-json-inspection
description: "Use the ConvertTools editor window to convert USaveGame .sav files to JSON and back for debugging; what converts (FJsonObjectConverter, FObjectRecord), class lookup, port fix. Use when QA or programmers must read or patch a save file."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-tester, tools-programmer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin ConvertTools (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [ConvertTools]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [qa, tools-programmer]
  content_kinds: [cpp, config]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: [".sav to json", "save inspection", "FObjectRecord", "SavJsonConverter", "debug save file"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `ConvertTools`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/ConvertTools`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# ConvertTools (SavJsonConverter): inspecting and editing .sav files as JSON for debugging

ConvertTools adds an editor tab that turns a `.sav` file into JSON (and JSON back into `.sav`) using engine reflection. For QA this makes save bugs readable and diffable. The 5.7 port needed a fix for a removed engine API, and nested objects only round-trip through the plugin's own `FObjectRecord` convention.

## What the plugin contains (read-only analysis)

- Descriptor `SavJsonConverter.uplugin`: modules `ConvertTools` (Runtime; Win64, Mac, Android, IOS) and `ConvertToolsEditor` (Editor, PostEngineInit; Win64, Mac).
- `Source/ConvertToolsEditor/Private/ConvertToolsEditor.cpp`: a "Converter" pull-down in the Level Editor menu bar opens the nomad tab "Sav Json Convert Editor Tool"; file dialogs default to `Saved/SaveGames/`.
- `Source/ConvertTools/Private/ConvertToolsPropertyRuleBPLibrary.cpp`: values go through `FJsonObjectConverter::UPropertyToJsonValue`; structs of type `FObjectRecord` (`ObjectClass`, `ObjectName`, `ObjectData` bytes, see `Public/SaveGameData.h`) are expanded by deserialising the object with an `ArIsSaveGame` proxy archive.
- 5.7 port patch (`port_wtyczek` diff): `FindObject<UClass>(ANY_PACKAGE, ...)` replaced by `FindFirstObject<UClass>(..., EFindFirstObjectOptions::None)` in the JSON-to-sav path and the property library.
- `Public/Test/TestSaveData.h`: a test save class with arrays, maps, structs, `FDateTime` and nested objects (used by the "Create Test Sav Data" button).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `ConvertTools` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. ConvertTools needed the `FindObject(ANY_PACKAGE)` -> `FindFirstObject` change to build on 5.7. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A save bug needs the save content in readable form.
- QA needs to craft an edge-case save (max values, empty arrays) for a test.

## When not to use

Designing saves (`ue-cpp-savegames`) or DynamicSaveSystem round-trip tests (`plugin-dynamicsave-qa-roundtrip`).

## Workflow

1. Open Converter > "Open Sav Json Converter Editor Tool" in the editor with the game module loaded (the save class must be findable).
2. Convert the `.sav` to JSON, store both files with the bug, and diff two JSON dumps (before/after) with a text diff tool.
3. Read nested objects only where the save stores them as `FObjectRecord`; other `UObject` pointers come out as plain references, not data.
4. Class names are resolved by short name (`FindFirstObject`): if two classes share a short name the converter may pick the wrong one - rename or check the log.
5. When crafting a test save, edit the JSON, convert back, and mark the file as hand-made in the test case; never present it as a player save.
6. Use the tool only in the editor; the JSON conversion code is inside `WITH_EDITOR`.

## Verify

- Round-trip check: sav -> JSON -> sav -> JSON; the two JSON files must be identical.
- Load the converted-back save in PIE and confirm the game reads it.

## Gotchas found in the plugin

- Short-name class lookup can resolve the wrong class.
- Only `FObjectRecord` structs carry object data; other object pointers are not expanded.
- Editor-only: do not plan runtime JSON export with this plugin.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Saving and Loading Your Game (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.7)
- [Saving and Loading Your Game (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/ConvertTools/` (read-only; never copied into the project)

## Related skills

- `plugin-dynamicsave-qa-roundtrip`
- `plugin-dynamicsave-manager-setup`
- `ue-cpp-savegames`
- `bug-report`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a .sav file must be read, diffed or crafted as JSON with the ConvertTools editor window. Do NOT use it for: Designing saves (`ue-cpp-savegames`) or DynamicSaveSystem round-trip tests (`plugin-dynamicsave-qa-roundtrip`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Load the editor with the game module so the save class resolves, then open the converter tab.
3. Convert the target `.sav` to JSON and keep both files with the case.
4. Diff JSON dumps and note which fields are FObjectRecord-expanded and which are references only.
5. For crafted saves: edit JSON, convert back, label the file as hand-made in the test case.
6. Record any class-resolution warning (short-name lookup).
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER use a hand-edited save as evidence of a player bug.
- NEVER expect plain `UObject*` save fields to round-trip with data.
- NEVER ship the converter module or its code in P.P.; write an own debug tool if needed.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the original .sav and its JSON, the sav->JSON->sav->JSON identity diff on 5.7.4, and the PIE load log of the converted-back file.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Both .sav and JSON stored with the case
- [ ] Identity round-trip diff is empty
- [ ] Hand-made saves are labelled
- [ ] Class resolution warnings checked
- [ ] Converted save loads in PIE

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `ConvertTools` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. ConvertTools needed the `FindObject(ANY_PACKAGE)` -> `FindFirstObject` change to build on 5.7. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `ANY_PACKAGE` lookups no longer compile; any own tool must use `FindFirstObject` or full object paths.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) ConvertTools tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Saving and Loading Your Game (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.7)
- [Saving and Loading Your Game (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
