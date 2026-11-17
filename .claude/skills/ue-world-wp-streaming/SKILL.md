---
name: ue-world-wp-streaming
description: "MUST use when World Partition runtime streaming (cells, streaming sources, loading range) must emit a CCGS_WORLD STREAM proof. Complements ue-world-partition; do not use for Mass representation streaming or PCG partitioned components."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, world-builder, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine / world (runtime cells and streaming sources). Complements `ue-world-partition` (setup/audit overview), `ue-mass-world-partition` (Mass vs cells), and `ue-pcg-partitioned-world`.

# World Partition runtime streaming proof

`ue-world-partition` audits grid size, OFPA and team workflow. This skill is the runtime proof: a partitioned map loads and unloads cells against a written cap, driven by official streaming sources.

Official types on both pins (Engine World Partition, not a separate plugin):

- `UWorldPartition`, `UWorldPartitionSubsystem`
- `FWorldPartitionStreamingSource`, `UWorldPartitionStreamingPolicy`
- `UWorldPartitionRuntimeHash`, `UWorldPartitionRuntimeSpatialHash`, `IWorldPartitionCell`

Verified `wp.Runtime.*` console variables on both pins (from `WorldPartition.cpp` / `HLODActor.cpp`) include `wp.Runtime.EnableSimulationStreamingSource`, `wp.Runtime.EnableServerStreaming`, `wp.Runtime.EnableServerStreamingOut`, `wp.Runtime.UseMakingVisibleTransactionRequests`, `wp.Runtime.UseMakingInvisibleTransactionRequests`, and `wp.Runtime.HLOD`. Do not invent `wp.Runtime.EnableStreaming` — that token was not found.

`LoadingRangeScale` exists on both pins as a World Partition identifier (`WorldPartitionStreamingSource.cpp`). The identifier `DynamicLoadingRange` was found only in 5.8.4 `WorldPartitionRuntimeHash.cpp` — it is 5.8-only and forbidden as a requirement on 5.7.4.

This skill does not prove Mass fragments (`ue-mass-world-partition`), PCG component partitioning, or HLOD builds (`ue-world-hlod`).

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`. A streaming count under `-nullrhi` is not an honest cell state.

Proof line:

`CCGS_WORLD STREAM pin=<5.7.4|5.8.4> cells=<int> loaded=<int> sources=<int>`

FAIL if the line is missing, if `loaded` is 0, if `sources` is 0, or if `loaded` exceeds the written cap.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Prove World Partition streaming for map <MAP> on pin <5.7.4|5.8.4>. Launch with -RenderOffScreen (never -nullrhi). Emit CCGS_WORLD STREAM cells=<int> loaded=<int> sources=<int> and FAIL if loaded is 0 or above the written cap.`
2. `Audit wp.Runtime CVars actually used on <MAP>. Only sourced names from WorldPartition.cpp. Do not invent wp.Runtime.EnableStreaming. On 5.7.4 do not require DynamicLoadingRange.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when World Partition runtime streaming must emit `CCGS_WORLD STREAM`. Do NOT use it for: the World Partition setup audit (`ue-world-partition`), Mass representation vs cells (`ue-mass-world-partition`), PCG partitioned components (`ue-pcg-partitioned-world`), or HLOD builds (`ue-world-hlod`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the partitioned map, the written loaded-cell cap, and the expected streaming-source count.
3. Confirm `UWorldPartition` / `UWorldPartitionSubsystem` / `FWorldPartitionStreamingSource` on this pin. Do not invent `wp.Runtime.EnableStreaming`. On 5.7.4 treat `DynamicLoadingRange` as absent.
4. Launch the map with a real RHI (5.7.4: `-RenderOffScreen`, never `-nullrhi`), let streaming sources register, and count cells vs the written cap.
5. Capture `CCGS_WORLD STREAM`. FAIL if `loaded` is 0, if `sources` is 0, or if `loaded` exceeds the written cap.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent the CVar `wp.Runtime.EnableStreaming`; use the sourced `wp.Runtime.*` names only.
- NEVER require `DynamicLoadingRange` on 5.7.4; that identifier is 5.8-only.
- NEVER treat a Mass or PCG cell count as this proof line.
- NEVER pass `-nullrhi` on either pin for a streaming proof.

### 4. Definition of Done (evidence required)

- Required evidence: the map path, the written loaded-cell cap, host flags, cell and source counts, and a `CCGS_WORLD STREAM pin=... cells=... loaded=... sources=...` line.
- FAIL if the line is missing, `loaded` is 0, `sources` is 0, `loaded` exceeds the written cap, `-nullrhi` was used, or a 5.8-only identifier was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Map is World Partitioned (`UWorldPartition`)
- [ ] At least one `FWorldPartitionStreamingSource` is registered (`sources>=1`)
- [ ] `loaded` is at least 1 and at or under the written cap
- [ ] `wp.Runtime.EnableStreaming` was not invented
- [ ] 5.7.4 used `-RenderOffScreen`; no `-nullrhi`
- [ ] `CCGS_WORLD STREAM` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UWorldPartition`, `UWorldPartitionSubsystem`, `FWorldPartitionStreamingSource` and sourced `wp.Runtime.*` CVars were found. `wp.Runtime.EnableStreaming` was not. `DynamicLoadingRange` is absent. A live streaming run was not executed in this staging pass. |
| 5.8.4 | The same runtime types and CVars are present. The identifier `DynamicLoadingRange` exists in `WorldPartitionRuntimeHash.cpp` and must not be required on 5.7.4. A live streaming run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can leave cells in a misleading load state. Do not call `DynamicLoadingRange`.
- 5.8.4: if you use `DynamicLoadingRange`, write that it is 5.8-only and keep a 5.7.4 path without it.
- Both pins: an audit in `ue-world-partition` is not a `CCGS_WORLD STREAM` count.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Private/WorldPartition/WorldPartition.cpp`, `WorldPartitionStreamingSource.cpp`, `WorldPartitionRuntimeHash.cpp` (5.8 `DynamicLoadingRange`).

<!-- skill-contract:end -->
