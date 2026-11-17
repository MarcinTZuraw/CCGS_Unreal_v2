---
name: ue-mass-perf-budgets
description: "MUST use when official Mass entity-count and processor-time budgets are set or proven (AMassSpawner::GetCount, STATGROUP_Mass / STAT_Mass_Total or a named wall-clock, mass.FullyParallel, optional MassInsights)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, engine-programmer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Mass / ZoneGraph / Smart Objects / StateTree plugin and engine-module trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance Analyst (Mass entity count and processor time). Complements other `ue-mass-*` skills that emit `CCGS_MASS`.

# Mass entity and processor budgets

Write the budget before the run: minimum and maximum `entities`, and a maximum `processor_ms`. Count entities with official `AMassSpawner::GetCount()` (sum every spawner in the written set). `FMassEntityManager::DebugGetEntityCount` is a debug API; do not use it as the only packaged proof. `FMassExecutionContext::GetNumEntities` is the per-processor chunk count, not the world total.

Processor time must come from an official Mass stat or a named wall-clock around a written processor set. On both pins the Mass stat group is `STATGROUP_Mass` (`DECLARE_STATS_GROUP` with `TEXT("Mass")`) and `STAT_Mass_Total` is the official total when present in this pin's headers. Confirm the exact stat name in this pin before logging it. If the official total is not readable in the headless host, use a named wall-clock and write the scope (which processors, which frame window). Do not invent a millisecond field.

Shared cvars confirmed on both pins include `mass.FullyParallel`, `mass.SimulationTickingEnabled`, and `mass.EntityCompaction`. Confirm each cvar in this pin before changing it. Crowd scalability cvars such as `ai.mass.scalability.SpawnDensityMultiplier`, `ai.mass.ForceSpawn`, `ai.mass.ForceDespawn`, and `ai.mass.ResetSpawning` also exist on both pins; they change counts and must be recorded when used.

`MassInsights` is Beta and `EnabledByDefault` true on both pins. It is optional for inspection, not a substitute for the `CCGS_MASS` line.

5.8.4 only (forbidden on 5.7.4): `mass.EntityBuilder.ForceDeferredCommit`, `mass.debug.BreakOnFailedAgentCheck`, `mass.debug.ServerPIEDebugDrawMode`. Do not put those in a 5.7.4 command line.

The log line format is:

`CCGS_MASS pin=<5.7.4|5.8.4> entities=<int> processor_ms=<float>`

FAIL when `entities` is below the minimum or above the maximum, when `processor_ms` is above the cap, or when the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `AMassSpawner::GetCount`, `FMassExecutionContext::GetNumEntities`, `STATGROUP_Mass` / `STAT_Mass_Total` | available | available |
| `mass.FullyParallel`, `mass.SimulationTickingEnabled`, `mass.EntityCompaction` | available | available |
| `MassInsights` (Beta, `EnabledByDefault` true) | available | available |
| `mass.EntityBuilder.ForceDeferredCommit` | not available | available (5.8-only) |

## Proof

Run the written scene headless, emit one `CCGS_MASS` line, and compare `entities` and `processor_ms` to the pre-written budget. FAIL on a missing line or a missed bound. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Mass entity-count or processor-time budgets are written, measured, or gated. Do NOT use it for: choosing Mass versus Behavior Tree (`ue-mass-ai`); authoring representation LOD (`ue-mass-representation-lod`); writing a new processor (`ue-mass-fragments-processors`); city composition tables (`ue-mass-city-population`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the scene or spawners under test, the min/max `entities` budget, the `processor_ms` cap, and the official time source (stat name or named wall-clock scope).
3. Confirm `AMassSpawner::GetCount` and the chosen stat or wall-clock on this pin. Do not use `DebugGetEntityCount` as the only packaged count. Do not use 5.8-only cvars on 5.7.4.
4. Run the headless host (5.7.4: `-RenderOffScreen`, never `-nullrhi`) and capture a `CCGS_MASS` line with `pin`, `entities`, and `processor_ms`.
5. Compare the line to the written budget. Record any cvars that were changed (`mass.FullyParallel`, density multipliers, and so on).
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER treat `DebugGetEntityCount` or `GetNumEntities` as the world total when `GetCount()` is the written method.
- NEVER pass 5.8-only cvars (`mass.EntityBuilder.ForceDeferredCommit` and the 5.8 debug cvars listed above) on 5.7.4.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_MASS` line is missing or when `entities` / `processor_ms` miss the written budget.

### 4. Definition of Done (evidence required)

- Required evidence: the written min/max `entities` and `processor_ms` cap, the official count and time source, and a `CCGS_MASS pin=... entities=... processor_ms=...` line compared to those bounds.
- FAIL if the line is missing, if `entities` is outside min/max, or if `processor_ms` exceeds the cap.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Budget was written before the run
- [ ] Entities came from `AMassSpawner::GetCount()` (sum of the written spawners)
- [ ] Time came from a confirmed `STATGROUP_Mass` / `STAT_Mass_Total` or a named wall-clock
- [ ] 5.8-only cvars were not used on 5.7.4
- [ ] Changed Mass cvars were recorded
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official `GetCount`, `STATGROUP_Mass` / `STAT_Mass_Total`, and the shared Mass cvars listed above are present. 5.8-only cvars are absent. A live budgeted Mass run was not executed in this staging pass. |
| 5.8.4 | The same official counters plus the 5.8-only cvars listed above. A live budgeted Mass run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort before processors tick, so `processor_ms` is missing and looks like a budget failure. That is a host failure. Do not pass `mass.EntityBuilder.ForceDeferredCommit`.
- 5.8.4: enabling `mass.EntityBuilder.ForceDeferredCommit` mid-proof without writing it down makes entity counts incomparable to a 5.7 run.
- Both pins: `FMassExecutionContext::GetNumEntities` is the current chunk, not the world. Summing it once per processor double-counts. MassInsights charts are not a substitute for the `CCGS_MASS` line.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MassEntity / MassGameplay trees on 2026-11-17.
- `AMassSpawner::GetCount`, `STATGROUP_Mass` / `STAT_Mass_Total`, `mass.FullyParallel`, `mass.SimulationTickingEnabled`
<!-- skill-contract:end -->
