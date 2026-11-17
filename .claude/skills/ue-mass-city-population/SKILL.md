---
name: ue-mass-city-population
description: "MUST use when a city or street layout is populated with official Mass Crowd entities on ZoneGraph lanes (spawners, lane networks, representation budgets). Complements ue-mass-crowd-zonegraph and ue-mass-spawning. No MassTraffic plugin on these pins."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, systems-designer, level-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Mass / ZoneGraph / Smart Objects / StateTree plugin and engine-module trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer / world (city population composition). Complements `ue-mass-crowd-zonegraph` and `ue-pcg-landscape-splines`.

# City population with official Mass

This skill is the composition pass: how many entity configs, which ZoneGraph networks, which spawners, and which representation budget fill a street layout. Lane authoring details stay in `ue-mass-crowd-zonegraph`. Spawner API details stay in `ue-mass-spawning`. Numeric processor-time gates stay in `ue-mass-perf-budgets`. Street layout generation from splines or PCG stays in `ue-pcg-landscape-splines` (and related PCG skills). Do not re-author those workflows here.

There is no official `MassTraffic` plugin on 5.7.4 or 5.8.4. Vehicle- or traffic-like density is still Mass Crowd on ZoneGraph lanes, not a missing traffic module.

MetaHuman Crowd (Experimental, `EnabledByDefault` false, 5.8.4 only) is covered by `ue-metahuman-crowds`. On 5.8.4 you may point a city cell at that pipeline after sign-off. On 5.7.4 that plugin does not exist; use official Mass visualization/ISM from `ue-mass-representation-lod`.

Write a composition table before spawning: cell or street name, entity config, spawner, intended count (or `ScaleSpawningCount`), ZoneGraph used, and representation type. Then run one headless proof for the composed scene.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `AMassSpawner`, `AZoneGraphData`, `UMassCrowdMemberTrait`, official representation types | available | available |
| Official `MassTraffic` plugin | not found | not found |
| `MetaHumanCrowd` plugin (use `ue-metahuman-crowds`, do not duplicate) | not available | available (Experimental, not default) |

## Proof

Run the composed city (or a representative block) headless and log `CCGS_MASS` with `entities` (sum of official `AMassSpawner::GetCount()` or the equivalent written method) and `processor_ms`. FAIL if the composed count is outside the written per-cell or total bounds, if required ZoneGraph networks have no associated agents, or if `processor_ms` exceeds the threshold. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a city or street layout is being populated with official Mass Crowd (composition of spawners, ZoneGraph, and budgets). Do NOT use it for: authoring a single ZoneGraph (`ue-mass-crowd-zonegraph`); PCG street layout itself (`ue-pcg-landscape-splines`); the MetaHuman Crowd asset pipeline (`ue-metahuman-crowds`); the processor-time budget skill (`ue-mass-perf-budgets`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the street/cell layout, the composition table (configs, spawners, counts, ZoneGraphs, representation), and the total entity / `processor_ms` thresholds.
3. Confirm official Mass Crowd and ZoneGraph plugins on this pin. Do not invent MassTraffic. On 5.7.4 do not enable or require MetaHuman Crowd.
4. Fill the composition table and spawn only through official `AMassSpawner` / `UMassSpawnerSubsystem` APIs (see `ue-mass-spawning`).
5. Run the headless `CCGS_MASS` proof on the composed scene (or a named representative block) and compare against the table.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent a MassTraffic plugin or treat MetaHuman Crowd as available on 5.7.4.
- NEVER duplicate the MetaHuman Crowd pipeline here; point to `ue-metahuman-crowds` on 5.8.4.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the composed counts miss the table or when the log line is missing.

### 4. Definition of Done (evidence required)

- Required evidence: the composition table, the street/cell layout reference, and a `CCGS_MASS` line with `entities` and `processor_ms` against pre-written thresholds.
- FAIL if composed counts miss the table, if required networks have no agents, if time misses the threshold, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Composition table lists config, spawner, count, ZoneGraph, and representation per cell
- [ ] Street layout work was delegated to the PCG/spline skill when it was a layout task
- [ ] MassTraffic was not invented
- [ ] MetaHuman Crowd was used only on 5.8.4 via `ue-metahuman-crowds`
- [ ] Total `GetCount()` was compared to the table
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official Mass Crowd, ZoneGraph, spawners, and representation types are present. MetaHuman Crowd is absent. Live city-population run was not executed in this staging pass. |
| 5.8.4 | The same official types plus optional MetaHuman Crowd (Experimental, see `ue-metahuman-crowds`). Live run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: requiring a MetaHuman Crowd config will fail the pin. `-nullrhi` can hide an entire cell's ISM population.
- 5.8.4: enabling MetaHuman Crowd without sign-off, or treating it as a drop-in for every street cell, mixes two pipelines in one proof.
- Both pins: summing editor placement counts instead of `AMassSpawner::GetCount()` (or the written official method) makes the composition table incomparable after `ScaleSpawningCount`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MassCrowd / ZoneGraph / MassGameplay trees on 2026-11-17. MetaHuman Crowd availability is 5.8.4 only (see `ue-metahuman-crowds`).
- `AMassSpawner`, `AZoneGraphData`, `UMassCrowdMemberTrait` headers
<!-- skill-contract:end -->
