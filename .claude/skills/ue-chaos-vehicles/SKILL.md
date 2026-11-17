---
name: ue-chaos-vehicles
description: "MUST use when official Chaos Vehicles are set up or proven (AWheeledVehiclePawn, UChaosWheeledVehicleMovementComponent, SetThrottleInput, GetForwardSpeed). Modular Vehicle is Experimental; AModularVehicleSkeletalPawn is 5.8-only."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, systems-designer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Chaos, Geometry Collection, Field System, Chaos Vehicles, Chaos Cloth, Chaos Flesh, Chaos Caching, PhysicsControl and engine PhysicsAsset trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay Programmer (Chaos Vehicles). Complements `ue-physics-chaos`. Does not replace `ue-mover`.

# Chaos Vehicles

The wheeled vehicle path on both pins is the Experimental plugin `ChaosVehiclesPlugin` (`EnabledByDefault` false). The pawn is `AWheeledVehiclePawn`. There is no official type named `AChaosWheeledVehiclePawn` in these trees. Movement is `UChaosVehicleMovementComponent` (throttle, brake, steering, park/sleep, gears, `GetForwardSpeed` / `GetForwardSpeedMPH`) and the wheeled specialisation `UChaosWheeledVehicleMovementComponent` (`GetNumWheels`, `GetWheelState`, `SetABSEnabled`, `SetTractionControlEnabled`, wheel radius and friction setters). Enable the Experimental plugin only after sign-off, a lock, and "May I write this to [path]?".

Chaos Modular Vehicle is a separate Experimental plugin on both pins (`ChaosModularVehicle`; no `EnabledByDefault` field — treat as not default). Official types on both pins include `AModularVehicleClusterPawn`, `AModularVehicleClusterActor`, and `UModularVehicleBaseComponent` (`SetInputAxis1D`, `SetGearInput`, `GetCurrentGear`, `AddComponentToSimulation`). `AModularVehicleSkeletalPawn` is 5.8.4 only (header absent on 5.7.4) and is forbidden on 5.7.4. There is no official `AModularVehiclePawn` or `UChaosModularVehicleComponent` name in these trees.

`ChaosMover` is a different Experimental plugin and belongs to `ue-mover`, not this skill. Do not treat Mover as a vehicle pawn.

5.8.4 only cvars such as `p.ModularVehicle.ApplyWheelForceToGroundBody.Enabled` must not be passed on 5.7.4. Confirm every cvar in this pin before using it.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `ChaosVehiclesPlugin` (Experimental, `EnabledByDefault` false); `AWheeledVehiclePawn`, `UChaosVehicleMovementComponent`, `UChaosWheeledVehicleMovementComponent` | available | available |
| `AChaosWheeledVehiclePawn` | not found | not found |
| Plugin `ChaosModularVehicle` (Experimental, default field absent); `AModularVehicleClusterPawn`, `UModularVehicleBaseComponent` | available | available |
| `AModularVehicleSkeletalPawn` | not available | available (5.8-only) |

## Proof

Spawn the written vehicle, apply official inputs (`SetThrottleInput` or modular `SetInputAxis1D`), run headless, and log `CCGS_CHAOS pin=<5.7.4|5.8.4> bodies=<int> time_ms=<float>`. `bodies` is the official vehicle or wheel count from the written source (`GetNumWheels` when wheeled, or a written pawn/component tally). FAIL if the vehicle never reports motion or input state from official getters (`GetForwardSpeed`, `GetThrottleInput`, or the written equivalent), if counts or `time_ms` miss the thresholds, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Chaos Vehicles or Chaos Modular Vehicles are configured, driven, or proven. Do NOT use it for: Chaos Mover (`ue-mover`); general collision channels (`ue-physics-chaos`); inventing `AChaosWheeledVehiclePawn`; using `AModularVehicleSkeletalPawn` on 5.7.4.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: wheeled vs modular path, the pawn and movement component, the input plan, and the `bodies` / `time_ms` thresholds.
3. Confirm the Experimental plugin on this pin (`ChaosVehiclesPlugin` and/or `ChaosModularVehicle`). Enable only after sign-off, a lock, and "May I write this to [path]?". On 5.7.4 do not use `AModularVehicleSkeletalPawn`.
4. Drive the vehicle with official input setters. Record official speed or input getters and the official wheel/pawn count.
5. Run the headless `CCGS_CHAOS` proof. Do not pass 5.8-only modular cvars on 5.7.4.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent `AChaosWheeledVehiclePawn`, `AModularVehiclePawn`, or `UChaosModularVehicleComponent`.
- NEVER use `AModularVehicleSkeletalPawn` or `p.ModularVehicle.ApplyWheelForceToGroundBody.Enabled` on 5.7.4.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when official speed/input evidence is missing or when the `CCGS_CHAOS` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the pawn and movement component, official input/speed evidence, and a `CCGS_CHAOS` line with `bodies` and `time_ms` against pre-written thresholds.
- FAIL if official motion or input evidence is missing, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Wheeled path uses `AWheeledVehiclePawn` and official Chaos vehicle movement types
- [ ] Modular path uses `AModularVehicleClusterPawn` / `UModularVehicleBaseComponent` when chosen
- [ ] Experimental plugins had sign-off
- [ ] 5.8-only skeletal modular pawn was not used on 5.7.4
- [ ] Speed or input was read from official getters
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official wheeled Chaos Vehicle types and modular cluster pawn / base component are present. `AModularVehicleSkeletalPawn` is absent. A live vehicle run was not executed in this staging pass. |
| 5.8.4 | The same official types plus `AModularVehicleSkeletalPawn`. A live vehicle run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can leave the pawn asleep so `GetForwardSpeed` stays zero. That is a host failure. Do not reference `AModularVehicleSkeletalPawn`.
- 5.8.4: `AModularVehicleSkeletalPawn` is not a drop-in for `AModularVehicleClusterPawn`. Mixing the two in one proof without writing which pawn was used invalidates the count.
- Both pins: `SetParked` or `SetSleeping` left on from a previous PIE session makes a good input plan look like a movement bug. `ChaosMover` is out of scope.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 ChaosVehiclesPlugin and ChaosModularVehicle trees on 2026-11-17.
- `WheeledVehiclePawn.h`, `ChaosVehicleMovementComponent.h`, `ChaosWheeledVehicleMovementComponent.h`, `ModularVehicleBaseComponent.h`, `ModularVehicleClusterPawn.h`
<!-- skill-contract:end -->
