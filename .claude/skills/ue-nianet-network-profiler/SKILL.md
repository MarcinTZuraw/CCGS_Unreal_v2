---
name: ue-nianet-network-profiler
description: "MUST use when a network profiler capture is taken with the NETPROFILE console command and a CCGS_NIANET NPROF line is required. Complements ue-insights-profile; never invent a UE_TRACE_CHANNEL(Networking) channel."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, performance-analyst, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Niagara, Iris, NetworkPrediction, ReplicationGraph, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Networking / performance (official FNetworkProfiler exec command). Complements `ue-insights-profile` and staging `ue-insights-headless-capture` (Trace/Insights captures).

# Network profiler (.nprof via NETPROFILE)

Unreal Insights traces stay in `ue-insights-profile` / `ue-insights-headless-capture`. This skill is the classic network profiler.

The official console command is `NETPROFILE` (registered in `UnrealEngine.cpp` via `FNetworkProfiler::Exec`). Subcommands present in that exec path include `ENABLE`, `DISABLE`, `AUTOSTOP` and `TIME=`. Captures write `.nprof` files. CVar `Net.ProfilerUseComparisonTracking` is official.

Do not invent a Trace channel named `UE_TRACE_CHANNEL(Networking)`; that identifier was not found. If a Trace/Insights net view is needed, use only sourced identifiers such as `FNetTrace` or the `NetworkPredictionInsights` plugin, and still produce the `.nprof` (or clearly record why `NETPROFILE` could not run). A Trace capture alone is not this proof.

On 5.7.4, if an editor/PIE host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_NIANET NPROF pin=<5.7.4|5.8.4> files=<int> command=NETPROFILE`

FAIL if the line is missing, if `files` is 0, if the command used was not `NETPROFILE`, or if an unsourced `UE_TRACE_CHANNEL(Networking)` was treated as the capture.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run NETPROFILE ENABLE, exercise the networked session, then NETPROFILE DISABLE (or AUTOSTOP / TIME=). Confirm a .nprof file was written. Emit CCGS_NIANET NPROF files=<int> command=NETPROFILE and FAIL if files is 0. Do not invent UE_TRACE_CHANNEL(Networking). Do not substitute a .utrace Insights capture.`
2. `Optional: record Net.ProfilerUseComparisonTracking. Insights traces stay in ue-insights-profile.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a network profiler capture must be taken with `NETPROFILE` and must emit `CCGS_NIANET NPROF`. Do NOT use it for: Unreal Insights / Trace captures (`ue-insights-profile`, `ue-insights-headless-capture`) or Niagara / UI millisecond budgets.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the map or PIE session, the `NETPROFILE` subcommand (`ENABLE` / `DISABLE` / `AUTOSTOP` / `TIME=`), and the expected `.nprof` output path.
3. Confirm `NETPROFILE` is the official command (`FNetworkProfiler::Exec` in `UnrealEngine.cpp`) and that `Net.ProfilerUseComparisonTracking` exists. Treat `UE_TRACE_CHANNEL(Networking)` as absent. Do not substitute a generic Insights `.utrace` for this proof.
4. On the host (5.7.4: `-RenderOffScreen`, never `-nullrhi`), run `NETPROFILE` and write the `.nprof`. Stop the capture cleanly (`DISABLE` or `AUTOSTOP` / `TIME=`).
5. Capture `CCGS_NIANET NPROF`. FAIL if `files` is 0, if the command was not `NETPROFILE`, or if an unsourced Networking Trace channel was used as the capture.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_NIANET` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UE_TRACE_CHANNEL(Networking)` as the capture path.
- NEVER treat a `.utrace` Insights file as this `.nprof` proof.
- NEVER use a lowercase-only unsourced command in place of official `NETPROFILE`.
- NEVER pass `-nullrhi` when a PIE/editor host is used.

### 4. Definition of Done (evidence required)

- Required evidence: the `NETPROFILE` subcommands used, the `.nprof` path(s), file count, and a `CCGS_NIANET NPROF pin=... files=... command=NETPROFILE` line.
- FAIL if the line is missing, `files` is 0, the command was not `NETPROFILE`, or an unsourced `UE_TRACE_CHANNEL(Networking)` was treated as the capture.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Capture used official `NETPROFILE` (`ENABLE` / `DISABLE` / `AUTOSTOP` / `TIME=`)
- [ ] At least one `.nprof` file was written (`files>=1`)
- [ ] A `.utrace` Insights capture was not substituted
- [ ] `UE_TRACE_CHANNEL(Networking)` was not invented
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_NIANET NPROF` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `NETPROFILE` is registered through `FNetworkProfiler::Exec`. CVar `Net.ProfilerUseComparisonTracking` was found. `UE_TRACE_CHANNEL(Networking)` was not found. A live `.nprof` capture was not executed in this staging pass. |
| 5.8.4 | The same `NETPROFILE` exec path and CVar are present. `UE_TRACE_CHANNEL(Networking)` was not found. A live `.nprof` capture was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the command spelling is `NETPROFILE`, not an invented lowercase alias used as the proof token.
- Both pins: `NetworkPredictionInsights` is a different plugin and is not a substitute for `.nprof`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Private/UnrealEngine.cpp` (`TEXT("NETPROFILE")`, `FNetworkProfiler::Exec`); `.nprof` output.

<!-- skill-contract:end -->
