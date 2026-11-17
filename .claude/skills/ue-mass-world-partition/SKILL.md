---
name: ue-mass-world-partition
description: "MUST use when official Mass representation or LOD is tied to World Partition streaming (UMassRepresentationSubsystem with IsCollisionLoaded, WorldPartitionGridNameContainingCollision, UMassLODSubsystem streaming sources). No UMassWorldPartition type."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, world-builder, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Mass / ZoneGraph / Smart Objects / StateTree plugin and engine-module trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine Programmer (Mass hooks into World Partition). Complements `ue-world-partition`. Official Mass types only.

# Mass and World Partition streaming

There is no official type named `UMassWorldPartition`, `AMassWorldPartition`, or a dedicated Mass World Partition plugin in the 5.7.4 or 5.8.4 trees. The official tie is inside existing Mass subsystems:

- `UMassRepresentationSubsystem` consults `UWorldPartitionSubsystem` and `IsCollisionLoaded` when deciding whether collision/representation work may run for an entity.
- `FMassRepresentationParameters::WorldPartitionGridNameContainingCollision` names the World Partition grid that holds collision for representation.
- `UMassLODSubsystem` uses `UWorldPartition` and `FWorldPartitionStreamingSource` so Mass LOD can follow streaming sources.

World Partition authoring, grid setup, and streaming-source placement belong to `ue-world-partition`. This skill only covers the Mass-side hooks above. Do not invent a Mass streaming actor.

When a cell is unloaded, official `AMassSpawner` paths such as `UnloadConfig` / `DoDespawning` (confirmed on both pins) may be part of a written unload plan. Confirm each call on this pin before using it. `DEBUG_Spawn` / `DEBUG_Clear` are `WITH_EDITOR` only and are not a packaged unload path.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UMassRepresentationSubsystem` + `UWorldPartitionSubsystem` / `IsCollisionLoaded` | available | available |
| `FMassRepresentationParameters::WorldPartitionGridNameContainingCollision` | available | available |
| `UMassLODSubsystem` + `UWorldPartition` / `FWorldPartitionStreamingSource` | available | available |
| `UMassWorldPartition` / dedicated Mass World Partition module | not found | not found |

## Proof

In a World Partition map, spawn Mass entities in a written loaded cell, run headless, and log `CCGS_MASS` with `entities` and `processor_ms`. Then stream the cell according to the written plan and record the official count again. FAIL if entities remain when the written unload expected zero (or the reverse), if `entities` is outside the bounds for that stream state, or if `processor_ms` exceeds the threshold. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Mass representation or LOD must follow World Partition streaming (loaded collision, named grids, streaming sources). Do NOT use it for: World Partition authoring itself (`ue-world-partition`); representation LOD types without a streaming plan (`ue-mass-representation-lod`); city composition without streaming (`ue-mass-city-population`); inventing `UMassWorldPartition`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the World Partition map, the grid or cell under test, the Mass representation/LOD config, the stream-in and stream-out expected counts, and the `processor_ms` threshold.
3. Confirm the official hooks on this pin (`UMassRepresentationSubsystem` / `IsCollisionLoaded`, `WorldPartitionGridNameContainingCollision`, `UMassLODSubsystem` streaming sources). Do not invent a Mass World Partition type.
4. Write the load and unload plan (which cell, which spawner, which official unload call). Keep WP authoring in `ue-world-partition`.
5. Run the headless `CCGS_MASS` proof in the loaded state and again after the written stream change. Compare both counts to the plan.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent `UMassWorldPartition` or a dedicated Mass World Partition plugin.
- NEVER use `DEBUG_Spawn` / `DEBUG_Clear` as a packaged streaming path (`WITH_EDITOR` only).
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when loaded/unloaded counts miss the written plan or when a `CCGS_MASS` line is missing for a required state.

### 4. Definition of Done (evidence required)

- Required evidence: the World Partition map and cell under test, the load/unload plan, and a `CCGS_MASS` line with `entities` and `processor_ms` for each required stream state against pre-written thresholds.
- FAIL if a required stream state's count misses the plan, if time exceeds the threshold, or if a required log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Official representation/LOD hooks were used, not an invented Mass WP class
- [ ] `WorldPartitionGridNameContainingCollision` was confirmed when collision gating was in scope
- [ ] Streaming sources used `UMassLODSubsystem` / `FWorldPartitionStreamingSource`
- [ ] Editor-only `DEBUG_*` spawn helpers were not used as the unload path
- [ ] Counts were recorded for both written stream states
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official Mass representation and LOD World Partition hooks listed above are present. No `UMassWorldPartition` type. Live stream-in/out Mass run was not executed in this staging pass. |
| 5.8.4 | The same official hooks are present. No `UMassWorldPartition` type. Live run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can leave World Partition cells in an unexpected load state, so Mass counts look like a streaming bug. That is a host failure.
- 5.8.4: do not take a 5.9 Mass streaming helper as present on this pin. 5.9 features are not available on the pinned engines.
- Both pins: `IsCollisionLoaded` is not the same as "the visual cell is loaded". Proving representation against a collision-unloaded cell without writing that distinction invalidates the proof. `UnloadConfig` on a spawner is not automatic when a cell unloads unless the written plan calls it.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MassGameplay trees on 2026-11-17 (no dedicated Mass World Partition module).
- `UMassRepresentationSubsystem` (uses `UWorldPartitionSubsystem`, `IsCollisionLoaded`)
- `FMassRepresentationParameters::WorldPartitionGridNameContainingCollision`
- `UMassLODSubsystem` (uses `UWorldPartition`, `FWorldPartitionStreamingSource`)
<!-- skill-contract:end -->
