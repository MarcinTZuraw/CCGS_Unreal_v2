---
name: ue-mass-spawning
description: "MUST use when official Mass entities are spawned or despawned from a configured spawner (AMassSpawner DoSpawning/DoDespawning/GetCount, UMassEntityConfigAsset, UMassSpawnerSubsystem, ai.mass.scalability.SpawnDensityMultiplier)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, world-builder, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Mass / ZoneGraph / Smart Objects / StateTree plugin and engine-module trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer (entity configs and spawners). Complements `ue-mass-ai`.

# Mass spawning

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Place `AMassSpawner` in the level and point it at official `UMassEntityConfigAsset` traits. Runtime API on both pins: `DoSpawning`, `DoDespawning`, `ClearTemplates`, `UnloadConfig`, `ScaleSpawningCount`, `GetCount`, `GetSpawningCountScale`. Editor-only `DEBUG_Spawn` / `DEBUG_Clear` are `WITH_EDITOR` and are not the headless proof. The spawner subsystem is `UMassSpawnerSubsystem`.

Density can be scaled with `ScaleSpawningCount` and with the official cvar `ai.mass.scalability.SpawnDensityMultiplier` (present on both pins). Other official spawn-related cvars on both pins include `ai.mass.ForceSpawn`, `ai.mass.ForceDespawn`, and `ai.mass.ResetSpawning`. Confirm the exact spelling before use; do not invent names.

`AMassSpawner` is an actor (`hidecategories` includes Partition in the header): on a World Partition map, spawners themselves stream with the level — follow `ue-mass-world-partition` when the map is partitioned.

There is no official `MassTraffic` plugin in the installed 5.7.4 or 5.8.4 trees. Do not invent traffic spawners from that name.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `AMassSpawner` `DoSpawning`, `DoDespawning`, `GetCount`, `ScaleSpawningCount` | available | available |
| `UMassEntityConfigAsset`, `UMassSpawnerSubsystem` | available | available |
| `ai.mass.scalability.SpawnDensityMultiplier`, `ai.mass.ForceSpawn`, `ai.mass.ForceDespawn`, `ai.mass.ResetSpawning` | available | available |
| Official plugin or module named `MassTraffic` | not found | not found |

## Proof

Write a required entity minimum and a cap before launch. Run `UnrealEditor-Cmd` with `-RenderOffScreen` (never `-nullrhi` on 5.7.4), call `DoSpawning`, and log `CCGS_MASS` with `entities` from `GetCount()` and `processor_ms`. FAIL if `entities` is below the minimum or above the cap, if spawning did not run, or if the log line is missing.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## Execution pack: modules, Blueprint, data, Python, engine tests, genres (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Plugin modules (`MassGameplay`) | `MassActors`, `MassCommon`, `MassEQS`, `MassGameplayDebug`, `MassGameplayEditor`, `MassGameplayExternalTraits`, `MassGameplayTestSuite`, `MassLOD`, `MassMovement`, `MassMovementEditor`, `MassReplication`, `MassRepresentation`, `MassSimulation`, `MassSmartObjects`, `MassSpawner`, `MassSignals` | same without `MassSignals` (moved to engine module `Engine/Source/Runtime/Mass/MassSignals`), plus `MassCharacterTrajectory` | `Engine/Plugins/Runtime/MassGameplay/Source/*/*.Build.cs` |
| Config data | `UMassEntityConfigAsset::Config` (`FMassEntityConfig`: `Parent`, `Traits`) | same | `MassSpawner/Public/MassEntityConfigAsset.h` |
| Spawner data (`AMassSpawner`) | `Count`, `EntityTypes`, `SpawnDataGenerators`, `SpawningCountScale` | same | `MassSpawner/Public/MassSpawner.h` |
| Blueprint on `AMassSpawner` | `DoSpawning`, `DoDespawning`, `ScaleSpawningCount`, `GetCount`, `GetSpawningCountScale`, `ClearTemplates`, `UnloadConfig`, `DEBUG_Spawn`, `DEBUG_Clear` | same | `MassSpawner.h` |
| Engine automation tests | 5 `System.Mass.EntityTemplate.*` (`Empty`, `Trivial`, `Composition`, `Modification`, `BatchSetMissingFragment`) | the same plus 11 `System.Mass.CharacterTrajectory.*` | `MassGameplayTestSuite` |

A project `Build.cs` that names `MassSignals` must find it on both pins; on 5.8.4 it is an engine module, so the name stays the same but the plugin no longer provides it.

Python audit (read-only). This needs `PythonScriptPlugin`, which is on the `engine_plugins` allowlist for both pins (`Q-ARCHITECTURE-002`) but must be enabled in the project `.uproject`; without it the step is "not applicable" and the same values are read in the editor. Run through `python tools/ue_run.py python --script <file>`; confirm every property name with `dir()` on the pin.

```python
import unreal
pin = unreal.SystemLibrary.get_engine_version()
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for a in reg.get_assets_by_class(unreal.TopLevelAssetPath("/Script/MassSpawner", "MassEntityConfigAsset")):
    cfg = a.get_asset().get_editor_property("config")
    parent = cfg.get_editor_property("parent")
    unreal.log("CCGS_MASS_CONFIG pin={} config={} traits={} parent={}".format(
        pin, a.package_name, len(cfg.get_editor_property("traits")), parent.get_name() if parent else "NONE"))
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
spawners = [x for x in actors if isinstance(x, unreal.MassSpawner)]
unreal.log("CCGS_MASS_SPAWNERS pin={} spawners={} counts={}".format(pin, len(spawners), [s.get_editor_property("count") for s in spawners]))
```

FAIL when a config used by a spawner has `traits=0` and no parent.

Engine tests on the pin: `python tools/ue_run.py test --filter System.Mass.EntityTemplate` (5 on both pins) and, on 5.8.4 only, `--filter System.Mass.CharacterTrajectory` (11). The wider filter `System.Mass` also runs the engine suite `MassEntityTestSuite` (`Engine/Source/Developer/MassEntityTestSuite`), so its count is not the plugin's. The project test is a PIE run that spawns the design count and logs it with the spawn time against `ue-mass-perf-budgets`.

Genre profile (from `.claude/docs/genres/genres.json`): `strategy`, system "Units, pathfinding and crowds"; `ue-mass-ai` also serves `sim_management` "Simulated agents with needs".

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Mass spawners or entity-config spawning counts are set up, scaled, or proven. Do NOT use it for: writing new C++ processors (`ue-mass-fragments-processors`); street/lane layout (`ue-mass-city-population`, `ue-mass-crowd-zonegraph`); MetaHuman Crowd pipeline (`ue-metahuman-crowds`, 5.8.4 only).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the spawner(s), the entity config asset(s), the density scale, and the entity minimum and cap.
3. Confirm official `MassGameplay` (Experimental, off by default) on this pin. Enable only after sign-off, a lock, and "May I write this to [path]?".
4. Configure `AMassSpawner` with existing `UMassEntityConfigAsset` assets. Use `ScaleSpawningCount` and/or `ai.mass.scalability.SpawnDensityMultiplier` only after writing the intended counts.
5. Run headless `DoSpawning` (not `DEBUG_Spawn`). Log `CCGS_MASS` with `entities` from `GetCount()` and `processor_ms`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent a `MassTraffic` spawner.
- NEVER treat editor-only `DEBUG_Spawn` as the headless proof.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when `GetCount()` is outside the written bounds or the log line is missing.

### 4. Definition of Done (evidence required)

- Required evidence: the spawner and config names, the headless command, `GetCount()` / `CCGS_MASS` `entities`, `processor_ms`, and the pre-written min/max.
- FAIL if spawning did not run, if `entities` is outside the bounds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Each spawner references an official `UMassEntityConfigAsset`
- [ ] Counts were scaled with a written `ScaleSpawningCount` or sourced cvar
- [ ] `GetCount()` is the reported entity number
- [ ] Headless used `DoSpawning`, not `DEBUG_Spawn`
- [ ] Entity min/max were written before launch
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] Engine tests `System.Mass.EntityTemplate` (and `System.Mass.CharacterTrajectory` on 5.8.4) were run on the active pin with the expected counts
- [ ] Every config used by a spawner shows traits or a parent in the Python audit or editor

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `AMassSpawner`, `UMassSpawnerSubsystem`, `UMassEntityConfigAsset`, and the density cvars above are present. Live spawn run was not executed in this staging pass. |
| 5.8.4 | The same official spawn API is present. Live spawn run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort before `BeginPlay` spawning. `DEBUG_Spawn` will not exist in a non-editor target.
- 5.8.4: do not use 5.8-only `UMassCreatedBySpawnerTrait` / `FMassCreatedBySpawner` on a 5.7 config.
- Both pins: `ScaleSpawningCount` multiplies configured counts; stacking it with `SpawnDensityMultiplier` without writing both values makes `GetCount()` incomparable. A spawner that has not streamed in on a World Partition map reports zero — that is a streaming issue (`ue-mass-world-partition`), not a failed trait.
- 5.7.4: the `System.Mass.CharacterTrajectory.*` tests and the `MassCharacterTrajectory` module do not exist.
- 5.8.4: `MassSignals` is no longer a module of the `MassGameplay` plugin; it is an engine module under `Engine/Source/Runtime/Mass`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MassGameplay / MassCrowd trees on 2026-11-17.
- `Engine/Plugins/Runtime/MassGameplay/Source/MassSpawner/Public/MassSpawner.h`
- Official cvars in Mass AI / Mass Crowd sources: `ai.mass.scalability.SpawnDensityMultiplier`, `ai.mass.ForceSpawn`, `ai.mass.ForceDespawn`, `ai.mass.ResetSpawning`
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Runtime/MassGameplay/Source/MassSpawner/Public/MassEntityConfigAsset.h`, `MassSpawner.h`, `Source/MassGameplayTestSuite`; 5.8.4 `Engine/Source/Runtime/Mass/MassSignals/MassSignals.Build.cs`; repository `.claude/docs/genres/genres.json`.
<!-- skill-contract:end -->
