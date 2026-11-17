---
name: ue-world-hlod
description: "MUST use when World Partition HLODs are built or verified and a CCGS_WORLD HLOD proof is required. Complements the HLOD mention in ue-world-partition; use UWorldPartitionHLODsBuilder, not an invented UWorldPartitionHLODBuilder."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, world-builder, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (official HLOD builder and actor counts). Complements `ue-world-partition` (which only asks that HLOD layers exist) and `ue-world-perf-budgets` (frame-time gates).

# World Partition HLOD build and actors

`ue-world-partition` tells you to define HLOD layers and run a builder. This skill is the producer proof.

Official types on both pins:

- Commandlet `UWorldPartitionBuilderCommandlet`
- Builder `UWorldPartitionHLODsBuilder` (plural) — `Engine/Source/Editor/UnrealEd/Public/WorldPartition/WorldPartitionHLODsBuilder.h`. `UWorldPartitionHLODBuilder` (singular) was not found.
- Base `UWorldPartitionBuilder`; actors `AWorldPartitionHLOD`
- Plugin `WorldPartitionHLODUtilities` — `EnabledByDefault` true, not Beta, on both pins. There is no class named `UWorldPartitionHLODUtilities`.

If the builder's `RequiresCommandletRendering()` is true, pass `-AllowCommandletRendering`. Never pass `-nullrhi`. On 5.7.4, editor hosts also use `-RenderOffScreen`.

The CVar `wp.Runtime.HLOD` exists on both pins. Use it only as sourced; do not invent neighbouring CVar names.

Proof line:

`CCGS_WORLD HLOD pin=<5.7.4|5.8.4> built=<int> actors=<int> time_s=<float>`

FAIL if the line is missing, if `built` is 0, if `actors` is 0 when HLOD layers were required, if the commandlet exit code is not 0, or if `UWorldPartitionHLODBuilder` (singular) was used.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Build HLODs for partitioned map <MAP> on pin <5.7.4|5.8.4> with UWorldPartitionBuilderCommandlet and UWorldPartitionHLODsBuilder. Never -nullrhi. Emit CCGS_WORLD HLOD built=<int> actors=<int> time_s=<float> and FAIL if built is 0 or the commandlet exits non-zero.`
2. `Verify AWorldPartitionHLOD actors exist for <MAP> after a builder run. Do not invent UWorldPartitionHLODBuilder (singular).`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when World Partition HLODs are built or verified and must emit `CCGS_WORLD HLOD`. Do NOT use it for: the World Partition overview (`ue-world-partition`), runtime cell counts (`ue-world-wp-streaming`), or written frame budgets (`ue-world-perf-budgets`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the partitioned map, the HLOD layers, and any written `time_s` cap for the builder.
3. Confirm `UWorldPartitionBuilderCommandlet`, `UWorldPartitionHLODsBuilder` and `AWorldPartitionHLOD` on this pin. Do not invent `UWorldPartitionHLODBuilder` (singular) or a `UWorldPartitionHLODUtilities` class.
4. Run the commandlet with that builder. If `RequiresCommandletRendering()` is true, pass `-AllowCommandletRendering`. Never pass `-nullrhi`. On 5.7.4 also use `-RenderOffScreen` for editor hosts.
5. Capture `CCGS_WORLD HLOD`. FAIL if the exit code is not 0, if `built` is 0, or if `actors` is 0 when HLOD layers were required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UWorldPartitionHLODBuilder` (the official type is `UWorldPartitionHLODsBuilder`).
- NEVER invent a class `UWorldPartitionHLODUtilities`; the official object is the default-on plugin of that name.
- NEVER pass `-nullrhi` or omit `-AllowCommandletRendering` when the builder requires rendering.

### 4. Definition of Done (evidence required)

- Required evidence: the commandlet line and exit code, the builder class, HLOD actor count, elapsed `time_s`, and a `CCGS_WORLD HLOD pin=... built=... actors=... time_s=...` line.
- FAIL if the line is missing, the commandlet exit code is not 0, `built` is 0, `actors` is 0 when HLOD was required, `-nullrhi` was used, or the singular builder name was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Builder is `UWorldPartitionHLODsBuilder` via `UWorldPartitionBuilderCommandlet`
- [ ] Plugin `WorldPartitionHLODUtilities` is available (default-on)
- [ ] `built>=1` and required `actors>=1`
- [ ] Rendering flags match `RequiresCommandletRendering()`; no `-nullrhi`
- [ ] 5.7.4 editor hosts used `-RenderOffScreen`
- [ ] `CCGS_WORLD HLOD` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UWorldPartitionHLODsBuilder`, `UWorldPartitionBuilderCommandlet`, `AWorldPartitionHLOD` and default-on plugin `WorldPartitionHLODUtilities` were found. `UWorldPartitionHLODBuilder` (singular) was not. A live HLOD build was not executed in this staging pass. |
| 5.8.4 | The same builder, commandlet, actor type and default-on plugin are present. A live HLOD build was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a builder that requires rendering will not produce actors under `-nullrhi`. Use `-AllowCommandletRendering` and `-RenderOffScreen`.
- 5.8.4: the same builder name applies; do not switch to a guessed 5.8-only HLOD toolset.
- Both pins: defining HLOD layers in `ue-world-partition` is not a `built` count.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Editor/UnrealEd/Public/WorldPartition/WorldPartitionHLODsBuilder.h`, `WorldPartitionBuilderCommandlet.cpp`, plugin `WorldPartitionHLODUtilities.uplugin`.

<!-- skill-contract:end -->
