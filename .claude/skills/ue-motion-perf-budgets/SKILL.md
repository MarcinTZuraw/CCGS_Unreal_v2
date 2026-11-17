---
name: ue-motion-perf-budgets
description: "MUST use when animation tick or Pose Search cost is gated with the Animation Budget Allocator (IAnimationBudgetAllocator, USkeletalMeshComponentBudgeted, a.Budget.BudgetMs) with a CCGS_MOTION PERF line. Some a.Budget.* CVars are pin-specific."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, engine-programmer, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (the official animation and movement plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance analysis (official animation budget allocator and written time gates). Complements `ue-frame-budget-gates`, `ue-csv-profiler` and `ue-motion-pose-search-db`.

# Animation and motion-matching performance budgets

Frame-time capture and CSV compare stay in `ue-frame-budget-gates` and `ue-csv-profiler`. This skill is the animation budget gate: official allocator types and written millisecond thresholds.

On both pins the official plugin is `AnimationBudgetAllocator` (`Engine/Plugins/Runtime/AnimationBudgetAllocator/AnimationBudgetAllocator.uplugin`): `EnabledByDefault` false, not beta. Enable it only after sign-off, a lock, and "May I write this to [path]?". Official types: `IAnimationBudgetAllocator` and `USkeletalMeshComponentBudgeted`. Shared CVars include `a.Budget.Enabled` and `a.Budget.BudgetMs` (`AnimationBudgetAllocatorCVars.cpp`).

Pin-specific CVars — do not require on the other pin:

- 5.7.4 only: `a.Budget.GBudgetPressureBeforeEmergencyReducedWork`
- 5.8.4 only: `a.Budget.BudgetPressureBeforeEmergencyReducedWork` (no `G` prefix), plus several debug CVars such as `a.Budget.MaintainReduceWorkWhenOffScreen`

Do not invent a `stat anim` token unless it is sourced on this pin. Log `skel_ticked`, `budget_ms` and `time_ms` from cited types and the host clock. Pose Search query cost may be included when `ue-motion-pose-search-db` is also in scope, but the gate is still this proof line.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

The host must print:

`CCGS_MOTION PERF pin=<5.7.4|5.8.4> skel_ticked=<int> budget_ms=<float> time_ms=<float>`

FAIL if the line is missing, if the plugin was not enabled when required, or if `time_ms` exceeds `budget_ms` (or the written cap).

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `AnimationBudgetAllocator` (`EnabledByDefault` false); `IAnimationBudgetAllocator`, `USkeletalMeshComponentBudgeted` | available | available |
| `a.Budget.Enabled`, `a.Budget.BudgetMs` | available | available |
| `a.Budget.GBudgetPressureBeforeEmergencyReducedWork` | available (5.7-only) | absent |
| `a.Budget.BudgetPressureBeforeEmergencyReducedWork` | absent | available (5.8-only) |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when animation tick or Pose Search cost must be gated with `CCGS_MOTION PERF` and official `a.Budget.BudgetMs` / allocator types. Do NOT use it for: general frame gates (`ue-frame-budget-gates`); Insights captures (`ue-insights-headless-capture`); database authoring (`ue-motion-pose-search-db`); requiring pin-foreign `a.Budget.*` CVars.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the written `budget_ms` cap, the skeletal components under test, whether the allocator plugin must be enabled, and whether Pose Search cost is also in scope.
3. Confirm plugin `AnimationBudgetAllocator` and the official types on this pin. Use shared CVars `a.Budget.Enabled` and `a.Budget.BudgetMs` only, unless a pin-specific CVar is confirmed for this pin alone.
4. Run the load on the host. On 5.7.4 use `-RenderOffScreen`. Do not invent a stat command. Do not require 5.8-only budget CVars on 5.7.4, or the 5.7-only `G`-prefixed CVar on 5.8.4.
5. Capture `CCGS_MOTION PERF` and compare `time_ms` to `budget_ms`. FAIL if `time_ms` exceeds the cap.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_MOTION PERF` line is missing or when a written FAIL threshold is crossed.
- NEVER require `a.Budget.GBudgetPressureBeforeEmergencyReducedWork` on 5.8.4, or `a.Budget.BudgetPressureBeforeEmergencyReducedWork` on 5.7.4.
- NEVER invent a `stat` token that is not sourced on this pin.
- NEVER treat a CSV or Insights capture as a substitute for the `CCGS_MOTION PERF` line.
- NEVER pass `-nullrhi` on 5.7.4.

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state, `a.Budget.BudgetMs` (or the written cap), the launch command, and a `CCGS_MOTION PERF pin=... skel_ticked=... budget_ms=... time_ms=...` line compared to the cap.
- FAIL if the line is missing, if `time_ms` exceeds `budget_ms` or the written cap, if a pin-foreign CVar was required, or if the allocator plugin was required but disabled.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `AnimationBudgetAllocator` is enabled when the brief requires it
- [ ] Cap came from `a.Budget.BudgetMs` or a written budget
- [ ] Components used `USkeletalMeshComponentBudgeted` when the allocator is in scope
- [ ] No pin-foreign `a.Budget.*` CVar was required
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_MOTION PERF` `time_ms` is under the cap

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | The allocator plugin is present and off by default. `IAnimationBudgetAllocator`, `USkeletalMeshComponentBudgeted`, `a.Budget.Enabled` and `a.Budget.BudgetMs` were found. The 5.8-renamed pressure CVar is absent. A live budgeted run was not executed in this staging pass. |
| 5.8.4 | The same plugin and shared CVars are present. The pressure CVar name on this pin is `a.Budget.BudgetPressureBeforeEmergencyReducedWork` (no `G`). A live budgeted run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: do not call the 5.8 pressure CVar (no `G`). `-nullrhi` can hide tick cost.
- 5.8.4: do not call `a.Budget.GBudgetPressureBeforeEmergencyReducedWork` — that name is 5.7-only.
- Both pins: this gate is not a substitute for `ue-frame-budget-gates` on whole-frame budget, and not a substitute for indexing a Pose Search database.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Runtime/AnimationBudgetAllocator/AnimationBudgetAllocator.uplugin`, `IAnimationBudgetAllocator.h`, `SkeletalMeshComponentBudgeted.h`, `AnimationBudgetAllocatorCVars.cpp`.
<!-- skill-contract:end -->
