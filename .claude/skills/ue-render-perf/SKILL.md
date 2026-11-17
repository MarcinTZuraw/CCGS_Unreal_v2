---
name: ue-render-perf
description: "MUST use when a render millisecond budget is proven with a CCGS_RENDER PERF line from a sourced GPU timing (stat gpu, ShowStats CVars). No stat Lumen; stat Nanite counters are not timings; no Niagara, net or Slate numbers."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, engine-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (written time_ms vs sourced render timing). Complements `ue-lumen-gi` / `ue-sky-weather-performance` (domain-specific captures) and `ue-nianet-niagara-perf` / `ue-onlgeo-geo-perf` (other domains).

# Rendering performance budgets

Lumen Lite gather stays in `ue-lumen-gi`. Sky/fog budgets stay in `ue-sky-weather-performance`. This skill is a written millisecond budget for official render features in this batch (Lumen, Nanite, VSM, TSR, Path Tracer, or streaming VT).

Source `time_ms` from a timing that is present on this pin:

- `stat gpu` / `stat unit` (also used by `ue-lumen-gi` as a capture method — this line still needs its own `CCGS_RENDER PERF` and a written `budget_ms`)
- Official show-stats CVars: `r.Nanite.ShowStats`, `r.Shadow.Virtual.ShowStats`

`stat Lumen` has no stat group on either pin; `stat Nanite` exists (`STATGROUP_Nanite`, both pins) but reports counters, not milliseconds, so neither is a timing source. Do not use `stat Niagara`, a Slate/UMG timing, a World Partition load time, or a `NETPROFILE` / `.nprof` figure. Do not invent `stat Geometry`.

On 5.7.4 launch with `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RENDER PERF pin=<5.7.4|5.8.4> feature=<lumen|nanite|vsm|tsr|pathtracer|vt> time_ms=<float> budget_ms=<float>`

FAIL if the line is missing, if `feature` is missing, if `budget_ms` is missing, if `time_ms` exceeds `budget_ms`, or if `stat Lumen` / `stat Nanite` was invented as the only source.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, measure feature <lumen|nanite|vsm|tsr|pathtracer|vt> with stat gpu or official r.Nanite.ShowStats / r.Shadow.Virtual.ShowStats under -RenderOffScreen. Compare time_ms to written budget_ms=<N>. Emit CCGS_RENDER PERF feature=<name> time_ms=<float> budget_ms=<N> and FAIL if time_ms exceeds budget_ms or if stat Lumen / stat Nanite was invented as the only source.`
2. `Do not use stat Niagara, Slate, World Partition, or NETPROFILE timings.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a written render millisecond budget must be proven with `CCGS_RENDER PERF`. Do NOT use it for: Niagara / Geometry Script / world-load / network budgets, Lumen Lite gather (`ue-lumen-gi`), or inventing `stat Lumen` / `stat Nanite`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the render feature under test, the written `budget_ms`, and the sourced timing (`stat gpu` / `stat unit`, or `r.Nanite.ShowStats` / `r.Shadow.Virtual.ShowStats`).
3. Confirm that source on this pin. Do not invent `stat Lumen` or `stat Nanite`. Do not substitute Niagara, Slate, World Partition or `NETPROFILE` numbers.
4. Launch the host with a real RHI (5.7.4: `-RenderOffScreen`, never `-nullrhi`). Capture `time_ms` and compare it to `budget_ms`.
5. Capture `CCGS_RENDER PERF`. FAIL if `feature` or `budget_ms` is missing, if `time_ms` exceeds `budget_ms`, or if an invented `stat Lumen` / `stat Nanite` was the only source.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `stat Lumen`, and NEVER use `stat Nanite` counters as a millisecond timing.
- NEVER use `stat Niagara`, a Slate/UMG timing, a World Partition load time, or a `NETPROFILE` figure as this budget.
- NEVER report PASS when `time_ms` exceeds `budget_ms`.
- NEVER pass `-nullrhi` when measuring GPU render time.

### 4. Definition of Done (evidence required)

- Required evidence: the feature name, the timing source, `time_ms`, the written `budget_ms`, and a `CCGS_RENDER PERF pin=... feature=<lumen|nanite|vsm|tsr|pathtracer|vt> time_ms=... budget_ms=...` line.
- FAIL if the line is missing, `feature` is missing, `budget_ms` is missing, `time_ms` exceeds `budget_ms`, or `stat Lumen` / `stat Nanite` was invented as the only source.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Timing came from `stat gpu` / `stat unit` or official `r.Nanite.ShowStats` / `r.Shadow.Virtual.ShowStats`
- [ ] Written `budget_ms` is present and `time_ms` does not exceed it
- [ ] `stat Lumen` / `stat Nanite` were not invented
- [ ] Niagara / Slate / World Partition / `NETPROFILE` figures were not used
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_RENDER PERF` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `stat gpu` / `stat unit` and official ShowStats CVars are the sourced timings. `stat Lumen` / `stat Nanite` were not used as invented commands. A live budget capture was not executed in this staging pass. |
| 5.8.4 | The same sourced timings are valid. A live budget capture was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` is not an honest GPU timing.
- 5.8.4: still do not invent `stat Lumen` / `stat Nanite`.
- Both pins: `CCGS_NIANET PERF` and `CCGS_ONLGEO GEOPERF` are different sources.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `stat gpu` / `stat unit`; `r.Nanite.ShowStats`; `r.Shadow.Virtual.ShowStats`.

<!-- skill-contract:end -->
