---
name: ue-mass-fragments-processors
description: "MUST use when official Mass C++ fragments, tags, traits or processors are added or changed (FMassFragment, FMassTag, FMassSharedFragment, UMassProcessor, FMassEntityQuery, FMassCommandBuffer, UMassEntityTraitBase), with headless proof."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, gameplay-programmer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Mass / ZoneGraph / Smart Objects / StateTree plugin and engine-module trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Engineer (C++ fragments, processors, traits). Complements `ue-mass-ai`.

# Mass fragments, processors and traits

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Mass Entity code lives in the engine module at `Engine/Source/Runtime/MassEntity` on both pins. On 5.8.4 there is also `Engine/Source/Runtime/Mass` (MassCore, MassEngine, MassSignals, MassDeveloper). The 5.7.4 plugin `Engine/Plugins/Runtime/MassEntity` is a deprecated stub (`DeprecatedEngineVersion` 5.5, empty `Modules`, `EnabledByDefault` false): its description says the code moved into the engine and the plugin does not need to be enabled. On 5.8.4 that plugin file is gone. Do not add a project dependency on the deprecated plugin.

Gameplay, AI and crowd features still come from official plugins that are Experimental and `EnabledByDefault` false on both pins (`MassGameplay`, `MassAI`, `MassCrowd`). Enabling them needs `technical-director` sign-off, a lock, and "May I write this to [path]?".

Data is `FMassFragment`, `FMassTag`, `FMassChunkFragment`, `FMassSharedFragment` (and `FMassConstSharedFragment` in the entity type bitsets). Logic is `UMassProcessor` with `FMassProcessorExecutionOrder` and `FMassEntityQuery`. Structural changes go through `FMassCommandBuffer`, not during query iteration. Traits are `UMassEntityTraitBase` composed in `UMassEntityConfigAsset`. Transforms use `FTransformFragment` (`MassCommonFragments.h`, a `FMassFragment` subclass). The entity manager is `FMassEntityManager` via `UMassEntitySubsystem`. These types exist on both 5.7.4 and 5.8.4.

Do not use 5.8-only command helpers such as `FMassCommandAddElementsWithSharedFragments` on 5.7.4.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Engine module `MassEntity` (`Engine/Source/Runtime/MassEntity`) | available | available |
| Engine module group `Engine/Source/Runtime/Mass` | not present as this tree | available |
| Plugin `MassEntity` | deprecated stub only (`DeprecatedEngineVersion` 5.5, empty modules) | not present |
| `FMassFragment`, `FMassTag`, `FMassChunkFragment`, `FMassSharedFragment`, `UMassProcessor`, `FMassEntityQuery`, `FMassCommandBuffer`, `UMassEntityTraitBase`, `UMassEntityConfigAsset`, `FTransformFragment`, `UMassEntitySubsystem` | available | available |

## Proof

Compile the editor target, spawn entities that use the new trait/processor, and run headless (`UnrealEditor-Cmd`, `-RenderOffScreen`, never `-nullrhi` on 5.7.4). Log:

`CCGS_MASS pin=<5.7.4|5.8.4> entities=<int> processor_ms=<float>`

Count `entities` from `AMassSpawner::GetCount()` (or a sourced manager query available in this build). Measure `processor_ms` from `STAT_Mass_Total` / `STATGROUP_Mass` or a wall-clock around the Mass phase; name the clock. FAIL if the processor never runs, if `entities` is below the written minimum or above the cap, or if `processor_ms` exceeds the threshold.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Mass C++ fragments, tags, traits or processors are implemented or changed. Do NOT use it for: choosing Mass versus Behavior Trees (`ue-mass-ai`); crowd lane setup (`ue-mass-crowd-zonegraph`); representation LOD (`ue-mass-representation-lod`); the measurement command itself (`ue-mass-perf-budgets`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the module, the fragment/tag/processor/trait names, the entity config, the minimum and maximum entity counts, and the `processor_ms` threshold.
3. Confirm Mass Entity as the engine module on this pin. Do not enable the deprecated 5.7.4 `MassEntity` plugin. Enable `MassGameplay` (and other official Mass plugins you actually need) only after sign-off, a lock, and "May I write this to [path]?".
4. Implement data as fragment/tag types and logic as `UMassProcessor` with a declared `FMassEntityQuery`. Mutate structure only via `FMassCommandBuffer`. Compose the types in a `UMassEntityTraitBase` / `UMassEntityConfigAsset`. Use only headers present on this pin.
5. Compile the editor target for this pin (non-zero UBT is FAIL). Then run the headless proof and write `CCGS_MASS` with `entities` and `processor_ms`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER mutate entities during query iteration; use `FMassCommandBuffer`.
- NEVER enable or depend on the deprecated `MassEntity` plugin stub.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when UBT failed, when the new processor did not run, or when `entities` / `processor_ms` miss the written thresholds.

### 4. Definition of Done (evidence required)

- Required evidence: UBT command and exit code 0, the type names, the headless command, and a `CCGS_MASS` line with `entities` and `processor_ms` against pre-written thresholds.
- FAIL if the build failed, if the processor did not run, if the log line is missing, or if counts or time miss the thresholds.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Fragments hold data; processors hold logic
- [ ] Structural changes go through `FMassCommandBuffer`
- [ ] Headers were confirmed on the active pin
- [ ] The deprecated `MassEntity` plugin was not enabled
- [ ] UBT on this pin exited 0
- [ ] `CCGS_MASS` includes entity count and processor time against pre-written thresholds

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Engine module `MassEntity` and the fragment/processor/trait types above are present. The `MassEntity` plugin is a deprecated empty stub. Live compile-and-run of a project processor was not executed in this staging pass. |
| 5.8.4 | Same core types, plus the `Engine/Source/Runtime/Mass` tree. 5.8-only command helpers must not be used on 5.7.4. Live run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: enabling the deprecated `MassEntity` plugin does not load the engine module. `-nullrhi` can abort before any processor runs.
- 5.8.4: new shared-fragment command types and the extra `Mass` engine tree are not a reason to copy 5.8-only headers into a 5.7 target.
- Both pins: `FTransformFragment` is the official transform fragment name (not `FMassTransformFragment`). `FMassEntityManager::DebugGetEntityCount` is a debug API; prefer `AMassSpawner::GetCount()` for the proof count unless a sourced shipping query is used.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 Mass Entity trees on 2026-11-17.
- `Engine/Source/Runtime/MassEntity/Public/` (`UMassProcessor`, `FMassEntityQuery`, `FMassEntityManager`, `STATGROUP_Mass`)
- `Engine/Plugins/Runtime/MassGameplay/Source/MassCommon/Public/MassCommonFragments.h` (`FTransformFragment`)
- `Engine/Plugins/Runtime/MassEntity/MassEntity.uplugin` on 5.7.4 only (deprecated stub)
<!-- skill-contract:end -->
