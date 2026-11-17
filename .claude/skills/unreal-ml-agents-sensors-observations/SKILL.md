---
name: unreal-ml-agents-sensors-observations
description: "Design UnrealMLAgents observations with what exists: VectorSensor Add*Observation calls and URaySensorComponent (distance + first actor tag per ray). No camera, grid or stacking sensor exists. Use when agent observations are designed or debugged."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, gameplay-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "adapted from the project owner's own UnrealMLAgents skill text; every identifier checked in UnrealMLAgents 1.0.0 source (Apache-2.0) and the upstream trainer; not ported to 5.7"
license: "wlasny_PP"
metadata:
  source_plugins: [UnrealMLAgents]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [ai-programmer]
  content_kinds: [cpp, blueprint]
  engine_574: "nie sprawdzone: not ported or installed for 5.7.4 (analysed from the 5.5 build)"
  engine_584: "nie sprawdzone: not ported to 5.8.4"
  trigger_keywords: ["UnrealMLAgents", "URaySensorComponent", "VectorSensor", "observations", "raycast sensor", "proprioception"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `UnrealMLAgents`, read-only analysis of `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# UnrealMLAgents: sensors and observations (vector observations and the ray sensor only)

The plugin has exactly two observation sources: vector observations the agent writes in `CollectObservations`, and a ray sensor. Camera (RGB), grid, lidar point clouds and observation stacking from Unity ML-Agents are not implemented. Proprioception, ground probes and "multimodal" input are therefore built from these two pieces. Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## What the plugin contains (read-only analysis)

- `Source/UnrealMLAgents/Public/UnrealMLAgents/Sensors/VectorSensor.h`: `AddFloatObservation`, `AddIntObservation`, `AddVectorObservation`, `AddVector2DObservation`, `AddFloatArrayObservation`, `AddQuatObservation`, `AddBoolObservation`, `AddOneHotObservation`; size comes from `FBrainParameters::VectorObservationSize`.
- `Sensors/RayPerceptionSensorComponent.h` (`URaySensorComponent : USensorComponent`): `SensorName`, `RayLength`, `RaysPerDirection`, `MaxRayDegrees`, `StartOffset` (added to Z), `RayAxis` (X/Y/Z), `YawOffset`, `PitchAngle`, `bDebugLine`; rays = 2 x `RaysPerDirection` + 1, angles `90 + (i - RaysPerDirection) x MaxRayDegrees / RaysPerDirection`.
- `Private/Sensors/RayPerceptionSensor.cpp`: `LineTraceSingleByChannel` on `ECC_Visibility`, owner ignored; per ray two floats: hit distance in raw centimetres (ray length on a miss) and `Atof(Actor->Tags[0])` of the hit actor (-1 on a miss); observation size = rays x 2.
- Enum `EBuiltInSensorType` lists `StackingSensor`, and `FBrainParameters::NumStackedVectorObservations` exists, but no code in `Private/` uses either - stacking is not implemented. No camera or render-target sensor class exists.
- Keep attribution: any snippet derived from the plugin keeps the Apache-2.0 notice of both `LICENSE` (Stephane Capponi and contributors) and `LICENSE.unity` (Unity Technologies, ML-Agents); the README points to a `NOTICE.md` that is NOT present in the installed folder - fetch it from the upstream repository before redistributing.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | NOT installed for 5.7.4: the plugin exists only in the UE 5.5 Marketplace folder (`<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`, `EngineVersion` 5.5.0, module `UnrealMLAgents` Runtime, `PlatformAllowList` Win64 only) and is absent from the 5.7 port status list, so nothing here was built, loaded or run on 5.7.4 - status "nie sprawdzone (nie przeniesiona na 5.7)". A port must also relink the prebuilt gRPC, protobuf, abseil and re2 static libraries under `Source/ThirdParty` with the 5.7.4 toolchain. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- Observations for an UnrealMLAgents agent are chosen, sized or debugged.
- A trained behaviour fails because observations differ between runs.

## When not to use

Rewards and curricula (`unreal-ml-agents-behavior-training`), arena reset (`unreal-ml-agents-environment-setup`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## Workflow

1. List the observation vector explicitly (index, meaning, unit, range) and set `VectorObservationSize` to the exact count; a mismatch shifts every value the trainer sees.
2. Proprioception: write own state with `AddVectorObservation` (local velocity), `AddQuatObservation` (orientation), `AddFloatObservation` (normalised health or speed); convert to the agent's local frame and scale to about -1..1 yourself - nothing normalises for you.
3. Ray sensor: compute rays = 2 x `RaysPerDirection` + 1 and observations = rays x 2; note that angle 90 is the centre ray, which with `RayAxis` X points along local +Y, so set `YawOffset` to -90 if the fan must face the actor's forward (+X); confirm with `bDebugLine`.
4. Ground probe: add a second `URaySensorComponent` with `PitchAngle` -90 and `RaysPerDirection` 0 (one ray) for height above ground; divide distances by `RayLength` in own post-processing if the trainer expects 0..1.
5. Tag every actor the rays can hit: the first actor tag must be a number string ("1", "2"...) because the sensor converts `Tags[0]` with `Atof`; an actor without tags crashes the sensor (index out of range).
6. "Multimodal": combine the vector sensor and one or more ray sensors only; for RGB camera input this plugin has no sensor - say so and escalate rather than faking one.
7. Measure the cost: ray count x agents x decisions per second line traces; profile with `stat game` and reference the profiling skills for budgets.

## Prompt templates (adapted, identifiers verified)

| Role | Prompt focus | Output that can be checked |
|---|---|---|
| ai-programmer | "Give the agent 7 forward rays over 120 degrees, 1500 cm." | `URaySensorComponent` RaysPerDirection 3, MaxRayDegrees 60, RayLength 1500, YawOffset -90 (if forward must be +X); observation size 14 in the trainer spec print |
| ai-programmer | "Proprioception: local velocity and up-vector." | `AddVectorObservation` x2 in `CollectObservations`, values scaled to -1..1; `VectorObservationSize` 6 |
| technical-artist | "Visualise what the agent sees." | `bDebugLine` on (green hit, red miss) captured in a PIE screenshot |

Not in the plugin (from the original recipe): RGB or depth camera sensor and camera resolution, lidar point clouds beyond rays, stacked vectors (`NumStackedVectorObservations` unused), Academy sensor configuration (sensors are components on the agent actor), C# `CollectObservations()` (here a Blueprint/C++ event on `UAgent`).

Trainer side (verified in the upstream repository, commit 6e09c8d of 2025-09-17, not in the installed plugin folder): Python packages `ueagents` and `ueagents_envs` 1.0.0, Python >=3.10.1 and <=3.10.12, `torch==2.4.1`, `grpcio==1.66.2`, `protobuf==3.20.3`, `onnx==1.15.0`; CLI `ue-agents-learn <config.yaml>` with `--run-id`, `--resume`, `--initialize-from`, `--force`, `--env`, `--base-port`, `--num-envs`, `--no-graphics` (adds `-nullrhi`), `--results-dir`, `--seed`, `--inference`, `--time-scale`, `--target-frame-rate`, `--capture-frame-rate`; the env launcher passes `-mlAgentPort <port>`. NOT installed on this PC (default Python 3.14; no ueagents/torch in `pip list`); nothing was installed.

## Verify

- Debug lines show the fan facing the intended direction in PIE.
- A one-step log or trainer spec print shows the observation size equal to the table total.

## Gotchas found in the plugin

- Hit actors without tags crash in `GetActorTag` (`Tags[0]` on an empty array).
- Non-numeric tags become 0.0 through `Atof`, so "Wall" and "Enemy" look identical.
- Ray distances are raw centimetres, not 0..1.
- The centre ray is at 90 degrees, not 0.
- Stacking settings exist in the struct but do nothing.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [UnrealMLAgents upstream repository (Apache-2.0)](https://github.com/AlanLaboratory/UnrealMLAgents)
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1/` (read-only; never copied into the project)

## Related skills

- `unreal-ml-agents-environment-setup`
- `ue-insights-headless-capture`
- `ue-learning-agents-vs-unrealmlagents`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when observations or sensors for an UnrealMLAgents agent are designed, sized or debugged. Do NOT use it for: Rewards and curricula (`unreal-ml-agents-behavior-training`), arena reset (`unreal-ml-agents-environment-setup`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the observation table (index, meaning, unit, range) and match `VectorObservationSize` to it.
3. Implement proprioception in local space with own scaling.
4. Configure the ray fan, verify direction with debug lines, and record rays x 2 observation size.
5. Give every hittable actor a numeric first tag.
6. Measure line-trace cost per frame at the planned agent count.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER promise RGB camera, grid, lidar point-cloud or stacked observations from this plugin; they are not implemented.
- NEVER let rays hit untagged actors (crash) or rely on text tags (all become 0).
- NEVER change the observation layout of a trained behaviour without retraining.
- NEVER claim 5.7.4 or 5.8.4 behaviour before the plugin is ported and run there.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the observation table, a PIE screenshot or log of the ray fan, the trainer-side observation-spec print showing the same size, and a `stat game` capture at the planned agent count.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Observation table matches VectorObservationSize
- [ ] Ray fan direction verified with debug lines
- [ ] All hittable actors have numeric first tags
- [ ] Observations scaled in own code
- [ ] Missing sensor types reported, not faked

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | NOT installed for 5.7.4: the plugin exists only in the UE 5.5 Marketplace folder (`<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`, `EngineVersion` 5.5.0, module `UnrealMLAgents` Runtime, `PlatformAllowList` Win64 only) and is absent from the 5.7 port status list, so nothing here was built, loaded or run on 5.7.4 - status "nie sprawdzone (nie przeniesiona na 5.7)". A port must also relink the prebuilt gRPC, protobuf, abseil and re2 static libraries under `Source/ThirdParty` with the 5.7.4 toolchain. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the analysed snapshot is the 5.5.0 build; before any 5.7.4 use the plugin must be ported (API fixes plus third-party library relink) and every step re-run.
- 5.8.4: nothing is built for 5.8.4; port and re-run every step there; UE 5.8 also needs Windows SDK 10.0.22621 or newer.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) UnrealMLAgents tagged `Apache-2.0`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [UnrealMLAgents upstream repository (Apache-2.0)](https://github.com/AlanLaboratory/UnrealMLAgents)
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
