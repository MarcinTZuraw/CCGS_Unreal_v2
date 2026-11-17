---
name: ue-onlgeo-geo-perf
description: "MUST use when a Geometry Script or Modeling Tools millisecond budget is proven with CCGS_ONLGEO GEOPERF from a sourced timing of mesh operations. No invented stat Geometry; no Niagara, Slate, WP or NETPROFILE numbers."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, tools-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (OnlineSubsystem, Online Services, OnlineServicesEOS, Geometry Scripting, Modeling Tools Editor Mode, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (written time_ms vs sourced geometry operation timing). Complements `ue-onlgeo-mesh-boolean-remesh` (operations) and `ue-nianet-niagara-perf` / `ue-world-perf-budgets` (other domain budgets).

# Geometry Script / Modeling Tools performance budgets

Boolean/remesh procedure stays in `ue-onlgeo-mesh-boolean-remesh`. This skill is the written millisecond budget for official Geometry Script or Modeling Tools work.

`stat Geometry` and `STAT_Geometry` were not found in either official tree. Do not invent them.

Source `time_ms` from a timed official operation on this pin, for example `ApplyMeshBoolean`, `ApplyUniformRemesh`, a primitive `Append*` plus `CopyMeshToStaticMesh`, or a sourced MeshModelingToolset cycle stat such as a `DECLARE_CYCLE_STAT` / `STATGROUP_*` already present in that plugin. Record the source name in the evidence. Compare to a written `budget_ms`.

Do not use `stat Niagara`, a Slate/UMG timing, a World Partition load time, or a `NETPROFILE` / `.nprof` figure. Those belong in other perf skills.

On 5.7.4 launch with `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_ONLGEO GEOPERF pin=<5.7.4|5.8.4> ops=<int> time_ms=<float> budget_ms=<float>`

FAIL if the line is missing, if `ops` is 0, if `budget_ms` is missing, if `time_ms` exceeds `budget_ms`, or if `stat Geometry` was invented as the source.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, time official Geometry Script operations (ApplyMeshBoolean, ApplyUniformRemesh, or CopyMeshToStaticMesh) under -RenderOffScreen. Compare time_ms to written budget_ms=<N>. Emit CCGS_ONLGEO GEOPERF ops=<int> time_ms=<float> budget_ms=<N> and FAIL if time_ms exceeds budget_ms, ops is 0, or stat Geometry was invented.`
2. `Do not use stat Niagara, Slate, World Partition, or NETPROFILE timings.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a written Geometry Script or Modeling Tools millisecond budget must be proven with `CCGS_ONLGEO GEOPERF`. Do NOT use it for: Niagara budgets (`ue-nianet-niagara-perf`), world-load budgets, network `.nprof` budgets, or inventing `stat Geometry`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the official geometry operations under test, the written `budget_ms`, and the timing source (timed `ApplyMeshBoolean` / `ApplyUniformRemesh` / asset copy, or a sourced MeshModelingToolset cycle stat). Do not use `stat Geometry`.
3. Confirm the operations exist on this pin. Treat `stat Geometry` / `STAT_Geometry` as absent. Do not substitute Niagara, Slate, World Partition or `NETPROFILE` numbers.
4. Launch the host with a real RHI (5.7.4: `-RenderOffScreen`, never `-nullrhi`). Capture `time_ms` from the sourced geometry timing and compare it to `budget_ms`.
5. Capture `CCGS_ONLGEO GEOPERF`. FAIL if `ops` is 0, if `budget_ms` is missing, if `time_ms` exceeds `budget_ms`, or if `stat Geometry` was invented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_ONLGEO` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `stat Geometry` or `STAT_Geometry`.
- NEVER use `stat Niagara`, a Slate/UMG timing, a World Partition load time, or a `NETPROFILE` figure as this budget.
- NEVER report PASS when `time_ms` exceeds `budget_ms`.
- NEVER pass `-nullrhi` when measuring editor mesh operations.

### 4. Definition of Done (evidence required)

- Required evidence: the official operations, the timing source name, `time_ms`, the written `budget_ms`, and a `CCGS_ONLGEO GEOPERF pin=... ops=... time_ms=... budget_ms=...` line.
- FAIL if the line is missing, `ops` is 0, `budget_ms` is missing, `time_ms` exceeds `budget_ms`, or `stat Geometry` was invented as the source.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Timing came from a sourced Geometry Script or Modeling Tools operation (not `stat Geometry`)
- [ ] Written `budget_ms` is present and `time_ms` does not exceed it
- [ ] `ops>=1`
- [ ] Niagara / Slate / World Partition / `NETPROFILE` figures were not used
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_ONLGEO GEOPERF` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `stat Geometry` was not found. Timing must use a sourced Geometry Script operation or a sourced MeshModelingToolset cycle stat. A live budget capture was not executed in this staging pass. |
| 5.8.4 | `stat Geometry` remains absent. The same official operations and Modeling Tools cycle stats may be used. A live budget capture was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` is not an honest mesh-edit timing.
- 5.8.4: still do not invent `stat Geometry`.
- Both pins: `CCGS_NIANET PERF` and world/UI perf lines are different sources and must not be reused.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- Official Geometry Script operations (`ApplyMeshBoolean`, `ApplyUniformRemesh`, `CopyMeshToStaticMesh`); sourced `DECLARE_CYCLE_STAT` groups in MeshModelingToolset when used. Not `stat Geometry`.

<!-- skill-contract:end -->
