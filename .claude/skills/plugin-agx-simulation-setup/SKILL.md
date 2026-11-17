---
name: plugin-agx-simulation-setup
description: "Use when AGX Dynamics for Unreal runs a level: UAGX_Simulation settings (time step, threads, gravity, AMOR), UAGX_RigidBodyComponent and shapes, StepOnce/WriteAGXArchive for repro, Win64 only, licence kept off the repo."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, gameplay-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin AGXUnreal (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [AGXUnreal]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming]
  content_kinds: [cpp, config]
  engine_574: "plugin installed (2.2.1); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.4.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["AGX Dynamics", "UAGX_Simulation", "AGX rigid body", "time step", "AGX licence", "agx archive"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `AGXUnreal`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# AGX Dynamics: simulation subsystem, rigid bodies, stepping and licence handling

AGX replaces Chaos for the bodies it owns: it steps its own solver from a game-instance subsystem. Getting the step, the body setup and the licence right is the base for every other AGX workflow.

## What the plugin contains (read-only analysis)

- `UAGX_Simulation` (`UGameInstanceSubsystem`): `SetNumThreads`, `SetNumPpgsIterations`, `SetUniformGravity`/`SetPointGravity`/`SetGravityModel`, `SetEnableAMOR`, `StepOnce`, `WriteAGXArchive`, `StartWebDebugging`/`StopWebDebugging`, `GetStatistics`.
- `UAGX_RigidBodyComponent`: `GetMass`/`CalculateMass`, `AddForceAtWorldLocation`, `AddTorqueWorld`, `SetVelocity`/`GetVelocity`, `GetMotionControl`, `MoveTo_Rotator`; shapes in `Shapes/AGX_BoxShapeComponent.h` etc.; materials `UAGX_ShapeMaterial`, `UAGX_ContactMaterial`.
- Win64 only (all modules allow-list `Win64`). The native AGX Dynamics runtime needs a licence from Algoryx; the licence file and activation keys are machine secrets and never go into the repository.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | AGX Dynamics for Unreal 2.2.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | AGX Dynamics for Unreal 2.4.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AGXDynam2589d5538494V11/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `AGX_TerrainWheelComponent`/`AGX_TerrainWheelSettings`, `AGX_WireLinkComponent`, `AGX_RealInterval_FL` and OpenPLX IMU/lidar output-view libraries, and replaces `AGX_SensorEnvironment` with `AGX_SensorEnvironmentSubsystem`. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A simulator or vehicle game uses AGX instead of Chaos for some actors.
- AGX bodies behave differently between runs or machines.

## When not to use

Chaos physics (`ue-physics-chaos`, `disc-physics-tuning`), terrain/excavation (`plugin-agx-terrain-shovels`), wires (`plugin-agx-wires-cables`).

## Workflow

1. Confirm Win64 target and a valid AGX licence on the machine (outside git); record plugin version per pin.
2. Set simulation settings once (time step, threads, PPGS iterations, gravity) in project settings and keep them in the evidence.
3. Build bodies from `UAGX_RigidBodyComponent` with AGX shape components; assign shape and contact materials instead of tuning friction per actor.
4. For bug reports, write an AGX archive with `WriteAGXArchive` at the failing frame and attach it.
5. Run a fixed scenario twice and compare body positions to check determinism on the same machine.

## Verify

- Settings record, archive path, and two-run position comparison log.

## Gotchas found in the plugin

- Mixing Chaos and AGX bodies on one interaction gives no contact between them.
- Changing the time step changes the whole behaviour; tune after fixing it.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- AGX for Unreal documentation linked from the plugin descriptor (`DocsURL`, version 2.2.1)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10/` (read-only; never copied into the project)

## Related skills

- `ue-physics-chaos`
- `disc-physics-tuning`
- `plugin-agx-terrain-shovels`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when AGX Dynamics simulates bodies in a level. Do NOT use it for: Chaos physics (`ue-physics-chaos`, `disc-physics-tuning`), terrain/excavation (`plugin-agx-terrain-shovels`), wires (`plugin-agx-wires-cables`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Confirm Win64 target and a valid AGX licence on the machine (outside git).
3. Set simulation settings once (time step, threads, PPGS iterations, gravity) in project settings and keep them in the evidence.
4. Build bodies from `UAGX_RigidBodyComponent` with AGX shape components.
5. For bug reports, write an AGX archive with `WriteAGXArchive` at the failing frame and attach it.
6. Run a fixed scenario twice and compare body positions to check determinism on the same machine.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); AGX Dynamics for Unreal is installed for both pins (2.2.1 on 5.7.4, 2.4.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER commit AGX licence files or activation data.
- NEVER target non-Win64 platforms with this plugin.
- NEVER tune friction per actor when a contact material exists.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the settings record, the AGX archive or run log, and the determinism comparison on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Licence off repo
- [ ] Win64 only
- [ ] Settings fixed
- [ ] Materials used
- [ ] Archive for repro
- [ ] Determinism checked

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | AGX Dynamics for Unreal 2.2.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | AGX Dynamics for Unreal 2.4.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AGXDynam2589d5538494V11/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `AGX_TerrainWheelComponent`/`AGX_TerrainWheelSettings`, `AGX_WireLinkComponent`, `AGX_RealInterval_FL` and OpenPLX IMU/lidar output-view libraries, and replaces `AGX_SensorEnvironment` with `AGX_SensorEnvironmentSubsystem`. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: AGX 2.2.1: `AGX_SensorEnvironment` is an actor (5.8 build uses a subsystem).
- 5.8.4: AGX 2.4.0: re-check settings after upgrade; sensor environment moved to `AGX_SensorEnvironmentSubsystem`.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) AGXUnreal tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- AGX for Unreal documentation linked from the plugin descriptor (`DocsURL`, version 2.2.1)
<!-- skill-contract:end -->
