---
name: ue-mass-spawning
description: "MUST use when official Mass entities are spawned or despawned from a configured spawner (AMassSpawner DoSpawning/DoDespawning/GetCount, UMassEntityConfigAsset, UMassSpawnerSubsystem, ai.mass.scalability.SpawnDensityMultiplier)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, world-builder, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Mass / ZoneGraph / Smart Objects / StateTree plugin and engine-module trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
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

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `AMassSpawner`, `UMassSpawnerSubsystem`, `UMassEntityConfigAsset`, and the density cvars above are present. Live spawn run was not executed in this staging pass. |
| 5.8.4 | The same official spawn API is present. Live spawn run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort before `BeginPlay` spawning. `DEBUG_Spawn` will not exist in a non-editor target.
- 5.8.4: do not use 5.8-only `UMassCreatedBySpawnerTrait` / `FMassCreatedBySpawner` on a 5.7 config.
- Both pins: `ScaleSpawningCount` multiplies configured counts; stacking it with `SpawnDensityMultiplier` without writing both values makes `GetCount()` incomparable. A spawner that has not streamed in on a World Partition map reports zero — that is a streaming issue (`ue-mass-world-partition`), not a failed trait.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MassGameplay / MassCrowd trees on 2026-11-17.
- `Engine/Plugins/Runtime/MassGameplay/Source/MassSpawner/Public/MassSpawner.h`
- Official cvars in Mass AI / Mass Crowd sources: `ai.mass.scalability.SpawnDensityMultiplier`, `ai.mass.ForceSpawn`, `ai.mass.ForceDespawn`, `ai.mass.ResetSpawning`
<!-- skill-contract:end -->
