---
name: ue-pcg-runtime-generation
description: "MUST use when a PCG component uses GenerateAtRuntime, generation radii, UPCGGenSourceComponent, or pcg.RuntimeGeneration.* cvars (enable, pooling, ISM componentless primitives). Complements ue-pcg-partitioned-world and ue-pcg-python-headless."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, engine-programmer, world-builder]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the official PCG plugin trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections or third-party PCG plugins. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer / engineer (runtime generation policy). Complements `ue-pcg-partitioned-world` (editor/commandlet partitioning) and `ue-pcg-framework`.

# Runtime PCG generation

`EPCGComponentGenerationTrigger` on both pins has three values: `GenerateOnLoad`, `GenerateOnDemand`, and `GenerateAtRuntime`. Only `GenerateAtRuntime` is scheduled by the runtime generation scheduler (`UPCGComponent::IsManagedByRuntimeGenSystem()` is true in that case). Calling `Generate` or `GenerateLocal` with an OnDemand trigger is not a runtime-generation proof.

Runtime radii live in `FPCGRuntimeGenerationRadii` on the component (override via the `bOverrideGenerationRadii` path in `PCGComponent.h`). A generation source can be `UPCGGenSourceComponent`. The scheduler is gated by `pcg.RuntimeGeneration.Enable`. CVars present on both 5.7.4 and 5.8.4 include:

`pcg.RuntimeGeneration.Enable`, `EnableChangeDetection`, `EnableDebugging`, `EnableDebugOverlay`, `EnablePooling`, `EnableWorldStreamingQueries`, `BasePoolSize`, `FlushActorPool`, `FramesBeforeFirstGenerate`, `GlobalRadiusMultiplier`, `HideActorsFromOutliner`, `NumGeneratingComponents`, `Refresh`, `DisableDynamicTracking`, `Server.Mode`, `ISM.ComponentlessPrimitives`, plus the two ChangeDetection max-delta cvars.

5.8.4-only (forbidden on 5.7.4): `pcg.RuntimeGeneration.EnableActorComponentlessGeneration`, `TimeBetweenRuntimeGenSchedulerTicks`, `ISM.UseRawDataForGPUAnalysis`, `ISM.CullingCellBoundsDebugDraw`.

Changing cvars or GenerationTrigger needs a lock and "May I write this to [path]?".

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `EPCGComponentGenerationTrigger::GenerateAtRuntime`, `FPCGRuntimeGenerationRadii`, `UPCGGenSourceComponent` | available | available |
| `pcg.RuntimeGeneration.Enable` and the shared list above | available | available |
| `pcg.RuntimeGeneration.EnableActorComponentlessGeneration`, `TimeBetweenRuntimeGenSchedulerTicks` | not available | available (5.8-only) |

## Proof

The proof must exercise the `GenerateAtRuntime` path (scheduler enabled, a gen source in range, radii written down). Log `CCGS_PCG_GEN` with instance count and `time_ms` (or an equivalent scheduler duration). FAIL above the written thresholds, if the scheduler never runs, or if the only generate was OnDemand/OnLoad. If a true runtime path cannot be driven automatically on this pin, the result is NOT ASSESSED, not PASS. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a PCG component is set to `GenerateAtRuntime`, when runtime generation radii or `UPCGGenSourceComponent` are authored, or when `pcg.RuntimeGeneration.*` cvars are changed. Do NOT use it for: editor or commandlet generation of partitioned components (`ue-pcg-partitioned-world`); OnDemand/OnLoad generate proof (`ue-pcg-python-headless`); mesh instancing details (`ue-pcg-mesh-instancing`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the component, the required trigger (`GenerateAtRuntime`), radii, gen source, the cvars that may change, the instance cap, and the time threshold.
3. Confirm `GenerationTrigger` is `GenerateAtRuntime` and that `FPCGRuntimeGenerationRadii` / `UPCGGenSourceComponent` exist on this pin. Write the radii that will be used.
4. Confirm every cvar on the active pin. Do not set a 5.8-only cvar on 5.7.4. Take a lock and "May I write this to [path]?" before changing project defaults or cvar config.
5. Drive a run in which the runtime scheduler actually generates (enable `pcg.RuntimeGeneration.Enable`, place a gen source inside the radii). Do not substitute `GenerateLocal` with `GenerateOnDemand`. If that path cannot be automated, stop with NOT ASSESSED.
6. Log `CCGS_PCG_GEN` (instances, `time_ms`). FAIL above the pre-written thresholds or if zero instances were required and none appeared.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER treat an OnDemand or OnLoad `Generate` / `GenerateLocal` call as runtime-generation proof.
- NEVER set `pcg.RuntimeGeneration.EnableActorComponentlessGeneration` or other 5.8-only cvars on 5.7.4.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the scheduler did not run, when the log line is missing, or when instances or time exceed the written thresholds.

### 4. Definition of Done (evidence required)

- Required evidence: the component's `GenerationTrigger` value, the radii and gen source used, `pcg.RuntimeGeneration.Enable` state, and a `CCGS_PCG_GEN` line with instances and `time_ms` from a `GenerateAtRuntime` run.
- FAIL if the scheduler never generated, if the log line is missing, or if instances or time exceed the thresholds.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `GenerationTrigger` is `GenerateAtRuntime`, not OnDemand or OnLoad
- [ ] Radii and gen source were recorded before the run
- [ ] Every cvar used exists on this pin
- [ ] `pcg.RuntimeGeneration.Enable` was on during the proof
- [ ] The log is from the runtime scheduler path
- [ ] Instance cap and time threshold were set beforehand

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Trigger enum, `FPCGRuntimeGenerationRadii`, `UPCGGenSourceComponent`, and the shared `pcg.RuntimeGeneration.*` cvars are present. The four 5.8-only cvars listed above are absent. Live runtime-scheduler generate was not run in this staging pass. |
| 5.8.4 | The same runtime types plus the 5.8-only cvars are present. Live runtime-scheduler generate was not run in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `EnableActorComponentlessGeneration` and `TimeBetweenRuntimeGenSchedulerTicks` do not exist; do not copy a 5.8 config verbatim. `-nullrhi` can abort a headless host before the scheduler ticks.
- 5.8.4: actor-componentless generation is a separate cvar from `ISM.ComponentlessPrimitives`. Do not flip either without measuring instance accounting.
- Both pins: `FramesBeforeFirstGenerate` delays the first tick. A log captured too early looks like a failed generate. Pooling (`EnablePooling`, `BasePoolSize`) can reuse actors; count live instances, not cumulative spawns, unless the cap is defined that way.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 PCG trees on 2026-11-17.
- `Engine/Plugins/PCG/Source/PCG/Public/PCGComponent.h` (`EPCGComponentGenerationTrigger`, radii properties)
- `Engine/Plugins/PCG/Source/PCG/Private/RuntimeGen/PCGRuntimeGenScheduler.cpp` (cvar names)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview?application_version=5.8
<!-- skill-contract:end -->
