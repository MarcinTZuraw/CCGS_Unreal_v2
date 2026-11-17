---
name: ue-render-nanite-debug
description: "MUST use when official Nanite debug views or ShowStats must be captured and a CCGS_RENDER NANITEDBG line is required. Complements ue-render-nanite-meshes; do not use it to enable Nanite on meshes or to author foliage."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, engine-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (official Nanite visualize / ShowStats CVars). Complements `ue-render-nanite-meshes` (enablement) and `ue-nanite-foliage`.

# Nanite debug views and stats

Mesh enablement stays in `ue-render-nanite-meshes`. This skill proves official Nanite visualization or stats.

Official CVars on both pins:

- `r.Nanite.Visualize`
- `r.Nanite.VisualizeOverview`
- Related visualize helpers (optional): `r.Nanite.Visualize.Composite`, `r.Nanite.Visualize.OverdrawScale`, `r.Nanite.Visualize.ComplexityScale`
- `r.Nanite.ShowStats`

Capture at least one visualize or ShowStats read-back on a host with a real RHI. `stat Nanite` exists on both pins (`STATGROUP_Nanite`, counters declared in `Runtime/Renderer/Private`, e.g. `NaniteCullRaster.cpp`) but shows counters only; the proof is `r.Nanite.ShowStats` / `r.Nanite.Visualize`. Do not invent unsourced visualize mode names; record the numeric or official mode actually used.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RENDER NANITEDBG pin=<5.7.4|5.8.4> visualize=<int> showstats=<0|1>`

FAIL if the line is missing, if `visualize + showstats` is 0, or if an unsourced `stat Nanite` command was invented as the only source.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, set r.Nanite.Visualize or r.Nanite.VisualizeOverview and/or r.Nanite.ShowStats under -RenderOffScreen. Emit CCGS_RENDER NANITEDBG visualize=<int> showstats=<0|1> and FAIL if the sum is 0. Do not invent stat Nanite.`
2. `Mesh enablement stays in ue-render-nanite-meshes.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Nanite debug views or ShowStats must be captured and emit `CCGS_RENDER NANITEDBG`. Do NOT use it for: enabling Nanite on static meshes (`ue-render-nanite-meshes`) or Nanite foliage (`ue-nanite-foliage`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether `r.Nanite.Visualize` / `VisualizeOverview` or `r.Nanite.ShowStats` is required, and the official mode value if visualize is used.
3. Confirm those CVars on this pin. Do not invent `stat Nanite` as the capture path. Do not invent unsourced visualize mode names.
4. Launch a host with a real RHI (5.7.4: `-RenderOffScreen`, never `-nullrhi`), set the CVars, and capture the view or stats.
5. Capture `CCGS_RENDER NANITEDBG`. FAIL if `visualize + showstats` is 0 or an unsourced `stat Nanite` was the only source.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER use `stat Nanite` counters as the only proof; the proof is `r.Nanite.Visualize` / `r.Nanite.ShowStats`.
- NEVER invent unsourced Nanite visualize mode names.
- NEVER treat mesh enablement alone as a debug-view proof.
- NEVER pass `-nullrhi` when capturing Nanite visualize or stats.

### 4. Definition of Done (evidence required)

- Required evidence: the official visualize/ShowStats CVars and values, a capture path, and a `CCGS_RENDER NANITEDBG pin=... visualize=... showstats=<0|1>` line.
- FAIL if the line is missing, `visualize + showstats` is 0, or an unsourced `stat Nanite` command was invented as the only source.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Capture used `r.Nanite.Visualize` / `VisualizeOverview` and/or `r.Nanite.ShowStats`
- [ ] `visualize+showstats>=1`
- [ ] `stat Nanite` was not invented
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_RENDER NANITEDBG` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `r.Nanite.Visualize`, `r.Nanite.VisualizeOverview` and `r.Nanite.ShowStats` are present. A live debug capture was not executed in this staging pass. |
| 5.8.4 | The same Nanite debug CVars are present. A live debug capture was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `-nullrhi` will not produce an honest visualize capture.
- Both pins: written millisecond budgets belong in `ue-render-perf`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `r.Nanite.Visualize`, `r.Nanite.VisualizeOverview`, `r.Nanite.ShowStats`.

<!-- skill-contract:end -->
