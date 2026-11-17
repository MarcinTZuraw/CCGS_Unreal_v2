---
name: ue-ui-perf-budgets
description: "MUST use when a written UMG/Slate UI frame or widget-count budget must be proven with a CCGS_UI PERF line. Complements ue-ui-widget-invalidation and ue-insights-profile; do not invent stat UMG."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, ui-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UMG, Slate, SlateCore, CommonUI, ModelViewViewModel, localization commandlets, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (written UI time and widget-count gates). Complements `ue-ui-widget-invalidation` (box/tick configuration), `ue-insights-profile` (generic Insights), and `ue-frame-budget-gates` (game-thread budgets).

# UI performance budgets for UMG and Slate

Invalidation and retainer setup stays in `ue-ui-widget-invalidation`. This skill is the written budget: a host with a real RHI records UI time and widget count against caps that existed before the run.

Verified on both pins:

- CVars `Slate.EnableGlobalInvalidation` and `Slate.InvalidationDebugging` (`SlateCoreClasses.cpp`)
- `STATGROUP_Slate` in UMG/Slate sources. Plugin `SlateInsights` (`Engine/Plugins/Slate/SlateInsights/`, off by default) can trace `WidgetCount`; enable it only after sign-off.
- Retainer / invalidation boxes still need a real RHI.

Do not invent `stat UMG` or `stat Slate` as command strings; those tokens were not found. If a `stat` command is used, it must be sourced from the installed engine on this pin or the result is NOT SOURCEABLE. Do not use this skill as a substitute for `ue-frame-budget-gates`.

5.8-only experimental `SlateInspectorToolset` / `UMGToolSet` must not be required on 5.7.4.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`. Write `budget_ms` and the widget-count cap before the run.

Proof line:

`CCGS_UI PERF pin=<5.7.4|5.8.4> time_ms=<float> widgets=<int> budget_ms=<float>`

FAIL if the line is missing, if `time_ms` is greater than `budget_ms`, if `widgets` is above the written cap, or if `-nullrhi` was used.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `Slate.EnableGlobalInvalidation`, `STATGROUP_Slate` | available | available |
| Plugin `SlateInsights` (off by default) | available | available |
| `stat UMG` / `stat Slate` as command strings | not found | not found |
| `SlateInspectorToolset`, `UMGToolSet` | absent | experimental, optional |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a written UMG/Slate UI frame or widget-count budget must emit `CCGS_UI PERF`. Do NOT use it for: configuring `UInvalidationBox` / `URetainerBox` (`ue-ui-widget-invalidation`), or generic process Insights (`ue-insights-profile`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the screen or HUD under test, the written `budget_ms`, and the written widget-count cap. Stop with NOT ASSESSED if either cap is missing.
3. Confirm `Slate.EnableGlobalInvalidation` and `STATGROUP_Slate` on this pin. Do not invent `stat UMG`. `SlateInsights` is optional and off by default. Do not require `SlateInspectorToolset` on 5.7.4.
4. Run the host with a real RHI. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`. Record `time_ms` and `widgets` against the pre-written caps.
5. Capture `CCGS_UI PERF`. FAIL if `time_ms` is greater than `budget_ms`, if `widgets` is above the cap, or if `-nullrhi` was used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_UI` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `stat UMG` or `stat Slate` as console commands; those strings were not found in either official tree.
- NEVER pass `-nullrhi` on either pin; a UI budget needs a real RHI, and 5.7.4 must use `-RenderOffScreen`.
- NEVER require 5.8-only `SlateInspectorToolset` or `UMGToolSet` on 5.7.4.
- NEVER treat this gate as a substitute for `ue-frame-budget-gates` on the game thread.

### 4. Definition of Done (evidence required)

- Required evidence: the pre-written `budget_ms` and widget-count cap, the host command (RHI flags visible), the measured `time_ms` and `widgets`, and a `CCGS_UI PERF pin=... time_ms=... widgets=... budget_ms=...` line.
- FAIL if the line is missing, `budget_ms` or the widget cap was not written first, `time_ms` is greater than `budget_ms`, `widgets` is above the cap, `-nullrhi` was used, or an unsourced `stat` command was treated as evidence.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Written `budget_ms` and widget-count cap existed before the run
- [ ] Host used a real RHI (no `-nullrhi`); 5.7.4 used `-RenderOffScreen`
- [ ] No unsourced `stat UMG` / `stat Slate` command was treated as evidence
- [ ] `time_ms` is at or under `budget_ms`
- [ ] `widgets` is at or under the written cap
- [ ] `CCGS_UI PERF` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `Slate.EnableGlobalInvalidation`, `STATGROUP_Slate` and plugin `SlateInsights` were found. `stat UMG` as a command string was not. A live budgeted UI run was not executed in this staging pass. |
| 5.8.4 | The same Slate CVars and `SlateInsights` are present. `SlateInspectorToolset` / `UMGToolSet` exist as 5.8-only experimental plugins and must not be required on 5.7.4. A live budgeted UI run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` yields no honest `time_ms`. Do not call 5.8-only inspector toolsets.
- 5.8.4: optional inspector toolsets are experimental and off by default; they are not a budget.
- Both pins: this gate is not a substitute for `ue-ui-widget-invalidation` (box setup) or for `ue-frame-budget-gates`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/SlateCore/Private/SlateCoreClasses.cpp`, `STATGROUP_Slate` in UMG headers, `Engine/Plugins/Slate/SlateInsights/`.

<!-- skill-contract:end -->
