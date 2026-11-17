---
name: ue-chaos-perf-budgets
description: "MUST use when official Chaos physics budgets are written or proven (STATGROUP_Chaos, STATGROUP_ChaosSolver, STATGROUP_GeometryCollection, STATGROUP_ChaosVehicle, STATGROUP_ChaosCloth, body counts, optional ChaosInsights / ChaosVD)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, engine-programmer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Chaos, Geometry Collection, Field System, Chaos Vehicles, Chaos Cloth, Chaos Flesh, Chaos Caching, PhysicsControl and engine PhysicsAsset trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance Analyst (Chaos entity/body count and solver time). Complements other `ue-chaos-*` skills that emit `CCGS_CHAOS`.

# Chaos physics performance budgets

Write the budget before the run: minimum and maximum `bodies`, and a maximum `time_ms`. `bodies` is the official count for the written domain (Physics Asset bodies, Geometry Collection pieces/components, vehicles/wheels, cloth components, Flesh components — use the source named in the matching `ue-chaos-*` skill). Do not invent a global `GetChaosBodyCount`.

Processor or solver time must come from a confirmed Chaos stat group or a named wall-clock around a written window. Stat groups confirmed on both pins include `STATGROUP_Chaos` (`TEXT("Chaos")`), `STATGROUP_ChaosSolver`, `STATGROUP_ChaosEngine`, `STATGROUP_GeometryCollection`, `STATGROUP_ChaosVehicle`, `STATGROUP_ChaosVehicleManager`, `STATGROUP_ChaosCloth`, `STATGROUP_ChaosClothAsset`, `STATGROUP_ChaosFlesh`, and `STATGROUP_ChaosModularVehicle`. Confirm the exact stat name in this pin before logging it.

`ChaosInsights` and `ChaosVD` are Beta and `EnabledByDefault` true on both pins. They are optional inspection tools, not a substitute for the `CCGS_CHAOS` line.

Confirm every cvar in this pin before changing it. 5.8.4 only (forbidden on 5.7.4) include `p.Chaos.Solver.PartitionManager.ParallelSolve`, `p.Chaos.Cloth.EnableBuoyancy`, `p.GeometryCollection.LinearVelocityUpdateTolerance`, and the plugin `ChaosRigidPhysicsAsync`. The 5.8-only engine modules `ChaosSpatialPartitions` and `RigidPhysics` are also absent on 5.7.4.

The log line format is:

`CCGS_CHAOS pin=<5.7.4|5.8.4> bodies=<int> time_ms=<float>`

FAIL when `bodies` is below the minimum or above the maximum, when `time_ms` is above the cap, or when the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `STATGROUP_Chaos`, `STATGROUP_ChaosSolver`, `STATGROUP_GeometryCollection`, `STATGROUP_ChaosVehicle`, `STATGROUP_ChaosCloth`, `STATGROUP_ChaosFlesh` | available | available |
| `ChaosInsights`, `ChaosVD` (Beta, `EnabledByDefault` true) | available | available |
| `p.Chaos.Solver.PartitionManager.ParallelSolve`, plugin `ChaosRigidPhysicsAsync` | not available | available (5.8-only) |

## Proof

Run the written scene headless, emit one `CCGS_CHAOS` line, and compare `bodies` and `time_ms` to the pre-written budget. FAIL on a missing line or a missed bound. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Chaos body-count or solver-time budgets are written, measured, or gated. Do NOT use it for: collision channel setup (`ue-physics-chaos`); authoring a Geometry Collection (`ue-chaos-destruction`); writing a vehicle input plan (`ue-chaos-vehicles`); treating ChaosInsights charts as the proof line.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the scene and domain under test, the min/max `bodies` budget, the `time_ms` cap, and the official time source (stat group name or named wall-clock scope).
3. Confirm the chosen stat group and count source on this pin. Do not use 5.8-only solver or cloth cvars on 5.7.4. Do not require `ChaosRigidPhysicsAsync` on 5.7.4.
4. Run the headless host (5.7.4: `-RenderOffScreen`, never `-nullrhi`) and capture a `CCGS_CHAOS` line with `pin`, `bodies`, and `time_ms`.
5. Compare the line to the written budget. Record any Chaos cvars that were changed.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent a global `GetChaosBodyCount`.
- NEVER pass 5.8-only cvars (`p.Chaos.Solver.PartitionManager.ParallelSolve`, `p.Chaos.Cloth.EnableBuoyancy`, and others listed above) or enable `ChaosRigidPhysicsAsync` on 5.7.4.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_CHAOS` line is missing or when `bodies` / `time_ms` miss the written budget.

### 4. Definition of Done (evidence required)

- Required evidence: the written min/max `bodies` and `time_ms` cap, the official count and time source, and a `CCGS_CHAOS pin=... bodies=... time_ms=...` line compared to those bounds.
- FAIL if the line is missing, if `bodies` is outside min/max, or if `time_ms` exceeds the cap.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Budget was written before the run
- [ ] Body count came from a written official domain source
- [ ] Time came from a confirmed `STATGROUP_Chaos*` / `STATGROUP_GeometryCollection` or a named wall-clock
- [ ] 5.8-only cvars and `ChaosRigidPhysicsAsync` were not used on 5.7.4
- [ ] Changed Chaos cvars were recorded
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official Chaos / GeometryCollection / Vehicle / Cloth / Flesh stat groups listed above are present. `ChaosInsights` and `ChaosVD` are Beta and on by default. 5.8-only partition-manager cvars and `ChaosRigidPhysicsAsync` are absent. A live budgeted Chaos run was not executed in this staging pass. |
| 5.8.4 | The same official stat groups plus the 5.8-only cvars and `ChaosRigidPhysicsAsync` plugin. A live budgeted Chaos run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort before the solver ticks, so `time_ms` is missing and looks like a budget failure. That is a host failure. Do not pass `p.Chaos.Solver.PartitionManager.ParallelSolve`.
- 5.8.4: enabling partition-manager parallel solve mid-proof without writing it down makes `time_ms` incomparable to a 5.7 run.
- Both pins: ChaosInsights session screenshots are not a substitute for the `CCGS_CHAOS` line. Mixing cloth particle counts with Geometry Collection cluster counts in one `bodies` field without naming the domain invalidates the budget.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 Chaos, GeometryCollectionEngine, ChaosVehicles, ChaosCloth, and ChaosFlesh trees on 2026-11-17.
- `STATGROUP_Chaos`, `STATGROUP_ChaosSolver`, `STATGROUP_GeometryCollection`, `STATGROUP_ChaosVehicle`, `STATGROUP_ChaosCloth`, `STATGROUP_ChaosFlesh`
<!-- skill-contract:end -->
