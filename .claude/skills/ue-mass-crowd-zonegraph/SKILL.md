---
name: ue-mass-crowd-zonegraph
description: "MUST use when official Mass Crowd agents are placed on ZoneGraph lanes (AZoneGraphData, UZoneGraphSubsystem, FZoneGraphLaneHandle, UMassCrowdSubsystem, UMassCrowdMemberTrait, ZoneGraph Annotations). MassTraffic is not shipped on 5.7.4 or 5.8.4."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, level-designer, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Mass / ZoneGraph / Smart Objects / StateTree plugin and engine-module trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer / world (crowds and ZoneGraph lanes). Complements `ue-mass-ai`.

# Mass Crowd on ZoneGraph lanes

Official crowd movement uses the Experimental plugins `MassCrowd`, `ZoneGraph`, and `ZoneGraphAnnotations` (`EnabledByDefault` false on both pins), typically with `MassAI` and `MassGameplay`. Enable only after sign-off, a lock, and "May I write this to [path]?".

Lane data is `AZoneGraphData` and `UZoneGraphSubsystem`, with handles `FZoneGraphLaneHandle`. Mass agents store a lane location in `FMassZoneGraphLaneLocationFragment`. Crowd membership is `UMassCrowdMemberTrait` / `UMassCrowdSubsystem`. Official Mass navigation tasks on both pins include `FMassZoneGraphPathFollowTask`, `FMassZoneGraphStandTask`, `FMassZoneGraphFindWanderTarget`, and annotation fragments such as `FMassZoneGraphAnnotationFragment`. Crowd lane bookkeeping types include `FZoneGraphCrowdLaneData` and per-lane `NumEntitiesOnLane`.

There is no official `MassTraffic` plugin or `UMassTraffic` / `AMassTraffic` type in the installed 5.7.4 or 5.8.4 trees. Traffic-like flow on streets is authored with ZoneGraph lanes plus Mass Crowd (and spawners from `ue-mass-spawning`). Do not invent a MassTraffic API.

Annotations use official `ZoneGraphAnnotations`. Confirm each annotation type in this pin's headers.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugins `MassCrowd`, `ZoneGraph`, `ZoneGraphAnnotations` (Experimental, `EnabledByDefault` false) | available | available |
| `AZoneGraphData`, `UZoneGraphSubsystem`, `FZoneGraphLaneHandle`, `FMassZoneGraphLaneLocationFragment` | available | available |
| `UMassCrowdSubsystem`, `UMassCrowdMemberTrait`, `FMassZoneGraphPathFollowTask` | available | available |
| Official `MassTraffic` plugin / `UMassTraffic` | not found | not found |

## Proof

Place a ZoneGraph, spawn crowd entities onto lanes, and run headless. Log `CCGS_MASS` with `entities` and `processor_ms`. FAIL if required agents are not on lanes (sourced lane counts such as `NumEntitiesOnLane` or equivalent gathered from official types), if `entities` is outside the written bounds, or if `processor_ms` exceeds the threshold. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Mass Crowd agents are authored on ZoneGraph lanes, or when street/traffic-like flow is requested and official MassTraffic is not available. Do NOT use it for: generic Mass-vs-BT choice (`ue-mass-ai`); representation LOD (`ue-mass-representation-lod`); city-wide population composition (`ue-mass-city-population`); inventing a MassTraffic plugin.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the ZoneGraph asset/actor, lane usage, the crowd entity config, and the entity and `processor_ms` thresholds.
3. Confirm official `MassCrowd`, `ZoneGraph`, and `ZoneGraphAnnotations` on this pin. Enable Experimental plugins only after sign-off, a lock, and "May I write this to [path]?". Do not look for `MassTraffic`.
4. Author `AZoneGraphData` lanes and crowd traits (`UMassCrowdMemberTrait`) so agents get `FMassZoneGraphLaneLocationFragment` and official path-follow/stand/wander tasks as needed.
5. Spawn via `ue-mass-spawning` and run the headless `CCGS_MASS` proof. Show that agents are associated with lanes using official counts.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent a `MassTraffic` type, plugin, or command.
- NEVER enable the Experimental crowd/ZoneGraph plugins without sign-off and a written "May I write".
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when agents are not on lanes, when counts miss the bounds, or when the log line is missing.

### 4. Definition of Done (evidence required)

- Required evidence: the ZoneGraph actor/asset, the crowd config, a sourced lane-association count, and a `CCGS_MASS` line with `entities` and `processor_ms` against pre-written thresholds.
- FAIL if required lane association is missing, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] ZoneGraph data exists in the official plugin, not a guessed format
- [ ] Crowd traits include official lane-location fragments
- [ ] MassTraffic was not invented
- [ ] Experimental plugins had sign-off
- [ ] Lane association was counted from official data
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official MassCrowd, ZoneGraph, annotations, lane fragments and path-follow tasks are present. MassTraffic is absent. Live crowd-on-lanes run was not executed in this staging pass. |
| 5.8.4 | The same official types are present. MassTraffic is still absent. Live run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort before ZoneGraph data is ready, so lane counts look like zero. That is a host failure, not empty lanes.
- 5.8.4: do not import a 5.9 or sample-only traffic plugin as if it were shipped MassTraffic. 5.9 features are not available on the pinned engines.
- Both pins: `FZoneGraphLaneHandle` is not a world transform. Agents still need `FTransformFragment`. Rebuilding lane data (`ai.mass.CrowdRebuildLaneData`) mid-proof without saying so makes `NumEntitiesOnLane` incomparable.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MassCrowd, ZoneGraph, and ZoneGraphAnnotations trees on 2026-11-17.
- `AZoneGraphData`, `UZoneGraphSubsystem`, `FMassZoneGraphLaneLocationFragment`, `UMassCrowdSubsystem` headers under those official plugins
<!-- skill-contract:end -->
