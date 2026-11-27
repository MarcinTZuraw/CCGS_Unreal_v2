---
name: ue-pcg-partitioned-world
description: "MUST use when a PCG component is partitioned in a World Partition map (bIsComponentPartitioned, APCGPartitionActor, APCGWorldActor) or generated via UPCGWorldPartitionBuilder. Complements ue-world-partition and ue-pcg-framework."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, level-designer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the official PCG plugin trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections or third-party PCG plugins. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer / world (World Partition and partitioned PCG generation). Complements `ue-world-partition` (general WP) and `ue-pcg-framework`.

# Partitioned PCG in World Partition

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

A component is partitioned when `UPCGComponent::bIsComponentPartitioned` is true. Partition actors are `APCGPartitionActor`; the world actor is `APCGWorldActor`. A placed volume, when used, is `APCGVolume`. These types are in the official `PCG` plugin on both 5.7.4 and 5.8.4.

There is no official `PCGCommandlet`. Official batch generation on a World Partition map uses `UWorldPartitionBuilderCommandlet` with `-Builder=PCGWorldPartitionBuilder` (`UPCGWorldPartitionBuilder` in the `PCGEditor` module). `RequiresCommandletRendering()` returns true on both pins (GPU present is required for some sampling paths). The header documents this example (same wording on 5.7.4 and 5.8.4):

`ProjectName MapName -Unattended -AllowCommandletRendering -run=WorldPartitionBuilderCommandlet -Builder=PCGWorldPartitionBuilder -SCCProvider=[ProviderName] -AllowCommandletRendering -AllowSoftwareRendering -AssetGatherAll=true`

Optional switches documented in that header: `-PCGBuilderSettings=`, `-IncludeGraphNames=`, `-GenerateComponentEditingModeLoadAsPreview` (default true), `-GenerateComponentEditingModeNormal` (default false), `-GenerateComponentEditingModePreview` (default false), `-IgnoreGenerationErrors`, `-IncludeActorIDs=`, `-OneComponentAtATime`, `-IterativeCellLoading`, `-IterativeCellSize=25600`.

On 5.7.4 still do not pass `-nullrhi`. Pair rendering flags with `-RenderOffScreen` when running unattended.

After the commandlet (or a scoped headless generate from `ue-pcg-python-headless` on a partitioned component), log instance count and time. FAIL above the written thresholds or if the commandlet exits non-zero. The builder can dirty and submit packages; do not run it on a map you were not allowed to write.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `bIsComponentPartitioned`, `APCGPartitionActor`, `APCGWorldActor`, `APCGVolume` | available | available |
| `UPCGWorldPartitionBuilder`, `RequiresCommandletRendering()` returns true | available | available |
| Documented `-run=WorldPartitionBuilderCommandlet -Builder=PCGWorldPartitionBuilder` plus the optional switches above | available (header comment) | available (header comment) |
| Official class or command named `PCGCommandlet` | not found | not found |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a PCG component is partitioned in a World Partition world, when `APCGPartitionActor` / `APCGWorldActor` setup is changed, or when official generation is run through `UPCGWorldPartitionBuilder`. Do NOT use it for: general World Partition cooking that does not involve PCG (`ue-world-partition`); runtime-radius generation (`ue-pcg-runtime-generation`); the Python `UnrealEditor-Cmd` proof on a non-partitioned component (`ue-pcg-python-headless`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the World Partition map, the PCG component(s), whether `bIsComponentPartitioned` is required, the instance cap, the time threshold, and whether the builder is allowed to save packages.
3. Confirm the map is World Partition and that partition types (`APCGPartitionActor`, `APCGWorldActor`) exist on this pin. A partitioned flag on a non-WP map is a pitfall called out in the engine header; do not assume it is supported without a source citation.
4. If batch generation is required, build the documented `WorldPartitionBuilderCommandlet` command with `-Builder=PCGWorldPartitionBuilder`, `-AllowCommandletRendering` and `-AssetGatherAll=true` as in the installed header. On 5.7.4 add `-RenderOffScreen` and NEVER `-nullrhi`. Narrow the run with documented switches (`-IncludeGraphNames`, `-IncludeActorIDs`, `-IterativeCellLoading`) when the map is large.
5. Take a lock and "May I write this to [path]?" before a commandlet that can submit dirty packages. Then run it. Record exit code, instance count and duration. If only a single partitioned component needs proof and the builder is not approved, use `ue-pcg-python-headless` on that component and say so.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent a `PCGCommandlet` or drop `-AllowCommandletRendering` when `RequiresCommandletRendering()` is true.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER run the builder against a map or package you were not allowed to modify.
- NEVER report PASS when the commandlet exits non-zero, when the `CCGS_PCG_GEN` or equivalent log is missing, or when instances or time exceed the written thresholds.

### 4. Definition of Done (evidence required)

- Required evidence: the exact commandlet or headless command, exit code 0, proof that the component was partitioned (`bIsComponentPartitioned` or presence of `APCGPartitionActor`), and instance count plus time against the pre-written thresholds.
- FAIL if the process exits non-zero, if partitioning was required and is not in evidence, or if instances or time exceed the thresholds.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] The map is World Partition on the active pin
- [ ] `bIsComponentPartitioned` and partition actor types were confirmed, not assumed
- [ ] The builder command matches the installed header, including rendering flags
- [ ] 5.7.4 did not use `-nullrhi`
- [ ] Package writes were approved before the commandlet ran
- [ ] Instance cap and time threshold were set before the run

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `bIsComponentPartitioned`, `APCGPartitionActor`, `APCGWorldActor`, `UPCGWorldPartitionBuilder` and the documented commandlet line are present. `RequiresCommandletRendering()` is true. Live commandlet run was not executed in this staging pass. |
| 5.8.4 | The same types, header command and `RequiresCommandletRendering()` are present. Live commandlet run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: omitting rendering flags or passing `-nullrhi` can fail a builder that requires commandlet rendering. Default editing-mode switches generate LoadAsPreview components only; Normal/Preview modes stay off unless those documented flags are passed.
- 5.8.4: the same default editing-mode filters apply. Iterative cell loading changes which actors are in memory; do not compare instance counts from a full-world run with an iterative run without saying so.
- Both pins: `UPCGWorldPartitionBuilderHelper::AddAssetToSubmitAllowList` is for assets the builder may save. It is not a generate call. There is no `PCGCommandlet`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 PCG trees on 2026-11-17.
- `Engine/Plugins/PCG/Source/PCGEditor/Private/WorldPartitionBuilder/PCGWorldPartitionBuilder.h` (example command line and optional switches)
- `Engine/Plugins/PCG/Source/PCG/Public/PCGComponent.h` (`bIsComponentPartitioned`)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine?application_version=5.8
<!-- skill-contract:end -->
