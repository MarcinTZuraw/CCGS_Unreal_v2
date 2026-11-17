---
name: plugin-agx-wires-cables
description: "Use when ropes, winches or cables are simulated with AGX: UAGX_WireComponent route nodes and winches (motor/brake force ranges, pulled-in length), tension readout, UAGX_CableComponent properties, render iterators and collision groups."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, gameplay-programmer, technical-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin AGXUnreal (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [AGXUnreal]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (2.2.1); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.4.0); workflow NOT ASSESSED until run"
  trigger_keywords: ["AGX wire", "winch", "AGX cable", "UAGX_WireComponent", "UAGX_CableComponent", "tension"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `AGXUnreal`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# AGX Dynamics: wires, winches and cables

AGX wires are lumped-element ropes that stay stable under high tension; winches drive them. Cables are bendable/twistable bodies. Both need limits on forces and node counts.

## What the plugin contains (read-only analysis)

- `UAGX_WireComponent`: winch attach/detach (`AttachOwnedBeginWinch`, `AttachBeginWinchToComponent`, ...), `GetTension`, `GetRestLength`, `GetMass`, render iterators `GetRenderBeginIterator`/`GetRenderNodeLocations`, `AddCollisionGroup`.
- Winch (`AGX_WireWinch.h`): `SetTargetSpeed`, `SetMotorEnabled`, `SetMotorForceRange`, `SetBrakeEnabled`, `SetBrakeForceRange`, `SetPulledInLength`; `UAGX_CableComponent`: `SetCableProperties`, node editing, `SetRenderMaterial`; 5.8 build adds `AGX_WireLinkComponent`.
- Win64 only (all modules allow-list `Win64`). The native AGX Dynamics runtime needs a licence from Algoryx; the licence file and activation keys are machine secrets and never go into the repository.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | AGX Dynamics for Unreal 2.2.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | AGX Dynamics for Unreal 2.4.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AGXDynam2589d5538494V11/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `AGX_TerrainWheelComponent`/`AGX_TerrainWheelSettings`, `AGX_WireLinkComponent`, `AGX_RealInterval_FL` and OpenPLX IMU/lidar output-view libraries, and replaces `AGX_SensorEnvironment` with `AGX_SensorEnvironmentSubsystem`. Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A crane, tow rope or tether is needed.

## When not to use

cosmetic cable meshes without physics (Cable Component in engine), Chaos cloth (`ue-chaos-cloth`).

## Workflow

1. Route the wire with route nodes and attach winches at the ends; set rest length.
2. Set winch motor and brake force ranges from the machine spec, not trial values.
3. Read `GetTension` in a test and fail when it exceeds the design limit.
4. Put wires in collision groups so they ignore their own machine.
5. Profile node count versus frame time.

## Verify

- Test log with tension values against the limit and frame time.

## Gotchas found in the plugin

- Unlimited motor force makes simulations explode.
- Self-collision with the machine causes jitter.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10/` (read-only; never copied into the project)

## Related skills

- `plugin-agx-simulation-setup`
- `ue-chaos-cloth`
- `disc-physics-tuning`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when AGX wires, winches or cables are simulated. Do NOT use it for: cosmetic cable meshes without physics (Cable Component in engine), Chaos cloth (`ue-chaos-cloth`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Route the wire with route nodes and attach winches at the ends.
3. Set winch motor and brake force ranges from the machine spec, not trial values.
4. Read `GetTension` in a test and fail when it exceeds the design limit.
5. Put wires in collision groups so they ignore their own machine.
6. Profile node count versus frame time.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); AGX Dynamics for Unreal is installed for both pins (2.2.1 on 5.7.4, 2.4.0 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER leave winch force ranges unlimited.
- NEVER read tension only visually.
- NEVER use `AGX_WireLinkComponent` on 5.7.4.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: tension test log on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Route set
- [ ] Force ranges
- [ ] Tension check
- [ ] Collision groups
- [ ] Profile

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | AGX Dynamics for Unreal 2.2.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/AGXDynam6a5c2edb3025V10/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | AGX Dynamics for Unreal 2.4.0 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/AGXDynam2589d5538494V11/`. Header comparison with 5.7 (2026-11-17): 5.8 adds `AGX_TerrainWheelComponent`/`AGX_TerrainWheelSettings`, `AGX_WireLinkComponent`, `AGX_RealInterval_FL` and OpenPLX IMU/lidar output-view libraries, and replaces `AGX_SensorEnvironment` with `AGX_SensorEnvironmentSubsystem`. Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no `AGX_WireLinkComponent` in 2.2.1.
- 5.8.4: `AGX_WireLinkComponent` exists in 2.4.0.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) AGXUnreal tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
