---
name: ue-nianet-net-perf
description: "MUST use when a written network bandwidth or replication-time budget must be proven with a CCGS_NIANET NETPERF line from a sourced net timing or .nprof capture. Complements ue-nianet-network-profiler (capture) and ue-nianet-niagara-perf (FX time_ms)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, network-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (written net budget vs sourced capture). Complements `ue-nianet-network-profiler` (how to take `.nprof`) and `ue-nianet-niagara-perf` (Niagara `time_ms`).

# Network performance budgets

`.nprof` capture procedure stays in `ue-nianet-network-profiler`. Niagara millisecond budgets stay in `ue-nianet-niagara-perf`. This skill is the written network budget.

Source the number from a `.nprof` produced by `NETPROFILE`, or from another networking timing that is present on this pin (for example a sourced `FNetTrace` metric). Record either `kbps` against `budget_kbps`, or a network `time_ms` against `budget_ms`. State which unit was used.

Do not use `stat Niagara`, a Slate/UMG widget timing, or a World Partition load timing as this budget. Do not invent `UE_TRACE_CHANNEL(Networking)`. Plugin `NetworkPredictionInsights` may be an additional source when present; it is not a substitute for a missing written budget.

On 5.7.4, if an editor/PIE host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line (choose one unit and fill the matching pair; the unused pair may be 0):

`CCGS_NIANET NETPERF pin=<5.7.4|5.8.4> kbps=<float> budget_kbps=<float> time_ms=<float> budget_ms=<float>`

FAIL if the line is missing, if both budget fields are missing or zero, or if the measured value exceeds the written budget for the unit in use.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, capture a .nprof with NETPROFILE (see ue-nianet-network-profiler) and compare kbps to written budget_kbps=<N> (or time_ms to budget_ms=<N>). Emit CCGS_NIANET NETPERF kbps=<float> budget_kbps=<N> time_ms=<float> budget_ms=<N> and FAIL if the measured value exceeds the written budget or both budgets are 0.`
2. `Do not use stat Niagara, Slate, or World Partition timings. Do not invent UE_TRACE_CHANNEL(Networking).`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a written network bandwidth or replication-time budget must be proven with `CCGS_NIANET NETPERF`. Do NOT use it for: taking the `.nprof` itself (`ue-nianet-network-profiler`), Niagara FX timings (`ue-nianet-niagara-perf`), or UI/world performance hosts.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the session under test, the written budget (`budget_kbps` and/or `budget_ms`), and the sourced capture (`.nprof` via `NETPROFILE`, or another sourced net metric).
3. Confirm the capture path is official (`NETPROFILE` / `.nprof`, or a sourced `FNetTrace` metric). Do not invent `UE_TRACE_CHANNEL(Networking)`. Do not substitute `stat Niagara` or a Slate / World Partition number.
4. Run the host (5.7.4: `-RenderOffScreen`, never `-nullrhi`), collect the sourced metric, and compare it to the written budget.
5. Capture `CCGS_NIANET NETPERF`. FAIL if both budget fields are missing or zero, or if the measured value exceeds the written budget for the unit in use.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER use `stat Niagara`, a Slate/UMG timing, or a World Partition load time as this net budget.
- NEVER invent `UE_TRACE_CHANNEL(Networking)`.
- NEVER report PASS when the measured `kbps` or `time_ms` exceeds its written budget.
- NEVER pass `-nullrhi` when a PIE/editor host is used.

### 4. Definition of Done (evidence required)

- Required evidence: the capture source, the unit used, the measured value, the written budget, and a `CCGS_NIANET NETPERF pin=... kbps=... budget_kbps=... time_ms=... budget_ms=...` line.
- FAIL if the line is missing, both budget fields are missing or zero, or the measured value exceeds the written budget for the unit in use.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Metric came from `.nprof` / `NETPROFILE` or another sourced net timing (`FNetTrace` when used)
- [ ] A written `budget_kbps` or `budget_ms` is present and the measurement does not exceed it
- [ ] `stat Niagara` / Slate / World Partition figures were not used
- [ ] `UE_TRACE_CHANNEL(Networking)` was not invented
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_NIANET NETPERF` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | The budget is defined against official `NETPROFILE` / `.nprof` (and sourced `FNetTrace` if used). A live budget capture was not executed in this staging pass. |
| 5.8.4 | The same capture sources are valid on this pin. A live budget capture was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: a missing written budget is a FAIL even if a `.nprof` exists.
- Both pins: `CCGS_NIANET PERF` (Niagara) is a different line and unit source.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `NETPROFILE` / `.nprof` as documented in `ue-nianet-network-profiler`; sourced `FNetTrace` when used.

<!-- skill-contract:end -->
