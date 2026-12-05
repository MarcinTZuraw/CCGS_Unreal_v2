# Performance budgets (Unreal Engine 5.7 / 5.8) — PRO standard

Owner: `technical-director` (decision), `performance-analyst` + `unreal-specialist` (measurement), `producer` (gate). **This document does not impose target numbers** — they depend on platform and genre; the user records them in `/setup-engine` (`project.yaml` → `performance.*`, or `.claude/docs/technical-preferences.md`, Performance Budgets section). This document defines *what* must have a budget and *how* to measure it. The same standard applies to the Godot variant; only the measurement tools differ.

## 1. What must have a budget
| Category | Where to record it | How to measure in UE 5.7 |
|---|---|---|
| Target FPS and frame budget (ms) | `performance.target_framerate`, `performance.frame_budget_ms` (ms = 1000 / FPS: 30 → 33.3; 60 → 16.7; 120 → 8.3) | console: `stat unit` (Frame/Game/Draw/GPU), `stat fps`; Unreal Insights (Frame/CPU/GPU channels) |
| Game thread and render thread | technical-preferences | `stat unit`, `stat game`; Insights → Timing, "Game Thread"/"Render Thread" space |
| GPU | technical-preferences | `stat gpu`, `ProfileGPU`; Insights |
| Draw calls and scene complexity | `performance.draw_call_limit` | `stat scenerendering`, `stat rhi`; `viewmode` views (Shader/Light complexity) |
| Memory (RAM) | `performance.memory_ceiling_mb` | `stat memory`, `memreport -full`; Insights → Memory (Memory channel) / LLM (`-llm`) |
| GPU memory / textures | technical-preferences | `stat rhi`, `listtextures`, `memreport` |
| Streaming and world loading | technical-preferences | `stat streaming`; load times in a functional test; World Partition: `/ue-world-partition` |
| Physics (Chaos), AI/Mass, navigation | technical-preferences | `stat physics`, `stat chaos`; Insights; skills `/ue-physics-chaos`, `/ue-mass-ai` |
| Hitches and shader/PSO compilation | technical-preferences | Insights (hitch), `stat unit`; PSO precache/bundled PSO cache at package time |
| Build size (pak/IoStore) | technical-preferences + `/launch-checklist` | size of `.pak`/`.utoc`/`.ucas` after `/ue-build-package`, recorded in CI |
| Startup time and map load time | technical-preferences | own measurement in an automated test (`/ue-automation-tests`) or Insights |

Verification status: `UnrealInsights.exe` and `BuildGraph`/UAT options were confirmed in the UE 5.7.4 install (source read, 2026-10-18). Console command names `stat ...` come from documentation/practice and **were not checked** in this install — confirm them in the editor console (`stat` + suggestions) before you put them in a procedure; `/ue-insights-profile` is for that (NOT SOURCEABLE instead of guessing).

## 2. Rules
1. A budget without a measurement is a wish: every budget has a test or a report (result of `/perf-profile`, `/ue-insights-profile`, a file in `tests/performance/` or `production/qa/`).
2. Measure on the **target hardware** of the weakest supported platform, on a Development/Test build (not in the editor), the same map/scenario between measurements. An in-editor measurement (PIE) is only a rough guide.
3. Overrun: `performance.enforce` (`warn` → CONCERNS, `block` → Blocker from the Polish gate; `.claude/skills/gate-check/references/3-run-gate-check.md`). Before the Pre-Production gate, budgets MUST be set (otherwise `/gate-check` reports NOT ASSESSED).
4. Regressions: compare frame p95, hitches, and peak memory with the previous result; record the results (owner: `performance-analyst`).
5. A budget change is a `technical-director` decision plus a journal entry (`--kind decision`) and an ADR if it affects architecture.
6. Assets (textures, meshes, Nanite/Lumen, Niagara VFX) have per-category budgets recorded in the asset specification (`/asset-spec`) and checked in `/asset-audit`.
