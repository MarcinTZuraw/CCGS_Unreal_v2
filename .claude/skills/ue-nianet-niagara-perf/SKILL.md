---
name: ue-nianet-niagara-perf
description: "MUST use when a written Niagara millisecond budget is proven with CCGS_NIANET PERF from stat Niagara or another sourced timing. Complements ue-nianet-niagara-scalability and ue-niagara-vfx."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, qa-lead, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (written time_ms vs source). Complements `ue-nianet-niagara-scalability` (quality level / active counts) and `ue-niagara-vfx` (`stat Niagara` in its audit).

# Niagara performance budgets

`ue-niagara-vfx` mentions `stat Niagara` and `fx.Niagara.Debug.Hud` in an audit checklist. `ue-nianet-niagara-scalability` records quality level and active systems. This skill is the written millisecond budget.

Source the timing from `stat Niagara` (or another Niagara timing that is present on this pin). Record `time_ms` and `budget_ms`. Do not treat a widget Slate/UMG timing, a World Partition load timing, or a `NETPROFILE` / replication-bytes figure as this budget.

Plugin `NiagaraInsights` is 5.8-only (`EnabledByDefault` true on 5.8.4, absent on 5.7.4). It may be used as an additional 5.8 source but must never be required on 5.7.4.

On 5.7.4 launch with `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_NIANET PERF pin=<5.7.4|5.8.4> systems=<int> time_ms=<float> budget_ms=<float>`

FAIL if the line is missing, if `systems` is 0, if `budget_ms` is missing, or if `time_ms` exceeds `budget_ms`.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, measure systems <NS_LIST> with stat Niagara under -RenderOffScreen. Compare time_ms to written budget_ms=<N>. Emit CCGS_NIANET PERF systems=<int> time_ms=<float> budget_ms=<N> and FAIL if time_ms exceeds budget_ms or systems is 0.`
2. `Do not use Slate, World Partition, or NETPROFILE timings. Do not require NiagaraInsights on 5.7.4.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a written Niagara millisecond budget must be proven with `CCGS_NIANET PERF`. Do NOT use it for: quality-level / Effect Type proofs (`ue-nianet-niagara-scalability`), UI widget timings, world-load timings, or network `.nprof` captures (`ue-nianet-network-profiler`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the Niagara systems under test, the written `budget_ms`, and the timing source (`stat Niagara` or another sourced Niagara timer on this pin).
3. Confirm `stat Niagara` (and optional `fx.Niagara.Debug.Hud`) on this pin. Do not require `NiagaraInsights` on 5.7.4. Do not substitute a Slate, World Partition, or `NETPROFILE` figure.
4. Launch the host with a real RHI (5.7.4: `-RenderOffScreen`, never `-nullrhi`). Capture `time_ms` from the Niagara source and compare it to `budget_ms`.
5. Capture `CCGS_NIANET PERF`. FAIL if `systems` is 0, if `budget_ms` is missing, or if `time_ms` exceeds `budget_ms`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER use a Slate/UMG, World Partition, or `NETPROFILE` number as this Niagara budget.
- NEVER require plugin `NiagaraInsights` on 5.7.4 (5.8-only).
- NEVER report PASS when `time_ms` exceeds `budget_ms`.
- NEVER pass `-nullrhi` when measuring Niagara GPU time.

### 4. Definition of Done (evidence required)

- Required evidence: the system paths, the timing source, `time_ms`, the written `budget_ms`, and a `CCGS_NIANET PERF pin=... systems=... time_ms=... budget_ms=...` line.
- FAIL if the line is missing, `systems` is 0, `budget_ms` is missing, or `time_ms` exceeds `budget_ms`.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Timing came from `stat Niagara` (or another sourced Niagara timer)
- [ ] Written `budget_ms` is present and `time_ms` does not exceed it
- [ ] `systems>=1`
- [ ] Slate / World Partition / `NETPROFILE` figures were not used
- [ ] `NiagaraInsights` was not required on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_NIANET PERF` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `stat Niagara` and `fx.Niagara.Debug.Hud` are the sourced timings on this pin. Plugin `NiagaraInsights` is absent. A live budget capture was not executed in this staging pass. |
| 5.8.4 | `stat Niagara` remains valid. Plugin `NiagaraInsights` exists and may be an additional 5.8 source, but it is not required for this proof and must not be required on 5.7.4. A live budget capture was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` under-reports GPU Niagara time.
- 5.8.4: `NiagaraInsights` is optional, not a substitute for a missing `budget_ms`.
- Both pins: `CCGS_NIANET SCALE` active counts are not `time_ms`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- Niagara `stat Niagara` / `fx.Niagara.Debug.Hud`; plugin `NiagaraInsights` only on 5.8.4.

<!-- skill-contract:end -->
