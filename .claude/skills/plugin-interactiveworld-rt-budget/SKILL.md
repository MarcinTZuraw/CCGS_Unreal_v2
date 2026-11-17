---
name: plugin-interactiveworld-rt-budget
description: "Budget InteractiveWorld render targets and draw passes: RTSize/format memory math, SleepTime, draw-on-movement, culling, per-board cost table. Use when interactive surfaces must fit a frame or VRAM budget."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, technical-artist, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin InteractiveWorld (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [InteractiveWorld]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [performance-analyst, technical-artist, qa]
  content_kinds: [texture, material, cpp]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["render target memory", "RTSize", "SleepTime", "interactive snow cost", "GPU budget"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `InteractiveWorld`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/InteractiveWorld`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# InteractiveWorld: render-target memory and GPU budget for interactive surfaces

The plugin trades GPU time and VRAM for interactivity. Its knobs (`RTSize`, `SleepTime`, brush draw rules, culling) map directly to cost, which makes it a good case study for a budget table. This skill is plugin-specific; the generic profiling method lives in the profiling skills and is not repeated here.

## What the plugin contains (read-only analysis)

- `Source/InteractiveWorld/Public/WorldDrawingBoard.h`: `RTSize` default 1024x1024, `SleepTime` (board shuts off after this long without draws; negative = never sleep), `GetTimeFromLastDraw`, `GetIsSimulating`.
- `Private/WorldDrawingBoard.cpp`: when `SleepTime <= 0` on activation the board shuts off immediately; otherwise a timer calls `ShutOff` after `SleepTime`.
- Render targets shipped per board type (names): snow has three (`RT_Snow`, `RT_Snow_Save`, `RT_Snow_Simu`), water has four (`RT_WaterHeight0..2`, `RT_WaterHeightfieldNormal`), mud and foliage two each, fluid two, plus `RT_Capture`.
- `UInteractiveWorldBPLibrary::ResizeRenderTarget2D` calls `ResizeTarget` at runtime (a reallocation).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `InteractiveWorld` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- Interactive surfaces are planned for a target platform and need a VRAM/GPU estimate.
- A level with interactive snow misses its frame budget.

## When not to use

General profiling method (`perf-profile`, `ue-insights-profile`) or visual setup (`plugin-interactiveworld-drawing-boards`).

## Workflow

1. Fill a cost table per board: number of RTs x width x height x bytes per pixel of the chosen format (for example RGBA16F = 8 bytes; 1024x1024 = 8 MiB each); sum per level.
2. Set `SleepTime` to a positive value for every board so empty areas stop simulating; avoid negative values (never sleep) except for always-visible water.
3. Prefer `bDrawOnMovement` over `bDrawEveryFrame`; count brushes that are drawing per frame in the worst-case scene.
4. Set `BrushCullDistance` to the distance where marks stop being visible.
5. Never resize targets during gameplay (`ResizeRenderTarget2D` reallocates); pick sizes per quality level at load.
6. Measure: GPU time of board passes with `ProfileGPU` and VRAM with `stat RHI`/`memreport`, in the worst-case scene, and compare with the table.

## Verify

- `ProfileGPU` capture filtered to the canvas draw passes in the worst-case scene.
- `memreport -full` render-target section before and after the boards wake up.

## Gotchas found in the plugin

- A negative `SleepTime` keeps a board simulating forever.
- Water uses four targets; it is the most expensive board type.
- Runtime resize reallocates and can hitch.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/InteractiveWorld/` (read-only; never copied into the project)

## Related skills

- `plugin-interactiveworld-drawing-boards`
- `plugin-interactiveworld-brushes-volumes`
- `perf-profile`
- `ue-insights-profile`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the GPU or VRAM cost of InteractiveWorld drawing boards must be estimated, measured or reduced. Do NOT use it for: General profiling method (`perf-profile`, `ue-insights-profile`) or visual setup (`plugin-interactiveworld-drawing-boards`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Build the per-board cost table (RT count, size, format, bytes) and the level total.
3. Set and justify `SleepTime`, draw rules and `BrushCullDistance` per board.
4. Define per-quality-level RT sizes chosen at load, not resized in play.
5. Measure worst-case GPU time of the board passes and VRAM in a test map on 5.7.4.
6. Compare measured vs table and write the delta and the decision.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER resize interaction render targets during gameplay.
- NEVER accept a board without a filled cost table line.
- NEVER leave `SleepTime` negative on boards outside always-visible areas.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the cost table, a 5.7.4 `ProfileGPU` capture and a `memreport` excerpt of the worst-case scene, and the measured-vs-table delta.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Cost table filled per board and per level
- [ ] SleepTime positive and justified
- [ ] RT sizes chosen per quality level at load
- [ ] GPU time and VRAM measured in the worst case
- [ ] Delta to the table explained

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `InteractiveWorld` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: render-target formats and their byte sizes depend on the RT asset settings; read them from each RT asset, not from the name.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) InteractiveWorld tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
