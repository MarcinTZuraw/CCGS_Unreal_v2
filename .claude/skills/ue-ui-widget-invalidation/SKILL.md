---
name: ue-ui-widget-invalidation
description: "MUST use when an UMG InvalidationBox, RetainerBox, or widget tick-frequency change must be proven with a CCGS_UI INVALIDATION line. Complements the high-level perf notes in ue-umg-commonui; written ms budgets stay in ue-ui-perf-budgets."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, performance-analyst, ue-umg-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UMG, Slate, SlateCore, CommonUI, ModelViewViewModel, localization commandlets, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** UI programming (invalidation cache, retainer renders, tick frequency). Complements `ue-umg-commonui` (audit-only mention of these boxes) and leaves numeric frame budgets to `ue-ui-perf-budgets`.

# UMG widget invalidation and retainer boxes

`ue-umg-commonui` allows `UInvalidationBox` / `URetainerBox` only with measurement. This skill is that measurement on the widget itself.

Official types on both pins:

- `UInvalidationBox` wrapping `SInvalidationPanel`. Use `GetCanCache()` / `SetCanCache(bool)`. Direct writes to `bCanCache` are deprecated since 5.2. `InvalidateCache()` is deprecated since 4.27 and is not a proof.
- `URetainerBox` wrapping `SRetainerWidget`. Use `IsRetainRendering()` / `SetRetainRendering()`. Construction-time rules include `RenderOnInvalidation` and `RenderOnPhase` (with a phase index). A retainer paints children to a render target; it needs a real RHI.
- Lists: `UListView`, `UTileView`, `UTreeView` instead of one widget per row.
- Tick: `EWidgetTickFrequency` on the user widget. Do not leave a screen ticking every frame without a written reason.

Verified console variables on both pins (`SlateCoreClasses.cpp`): `Slate.EnableGlobalInvalidation`, `Slate.InvalidationDebugging`. Do not invent `stat UMG` — that token was not found as a command string. `STATGROUP_Slate` exists; written millisecond budgets belong in `ue-ui-perf-budgets`.

5.8-only experimental toolsets `UMGToolSet` and `SlateInspectorToolset` are forbidden as a requirement on 5.7.4.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`. A retainer or invalidation proof with `-nullrhi` is not honest.

Proof line:

`CCGS_UI INVALIDATION pin=<5.7.4|5.8.4> cached=<0|1> retain=<0|1> ticking=<int>`

FAIL if the line is missing, if `cached` is 0 when an invalidation box was required, if `retain` is 0 when a retainer was required, or if `ticking` is above the written cap.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `UInvalidationBox`, `URetainerBox`, `EWidgetTickFrequency` | available | available |
| `Slate.EnableGlobalInvalidation`, `Slate.InvalidationDebugging` | available | available |
| `UMGToolSet`, `SlateInspectorToolset` | absent | available, experimental |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an UMG `UInvalidationBox`, `URetainerBox`, or widget tick-frequency change must emit `CCGS_UI INVALIDATION`. Do NOT use it for: written UI frame budgets (`ue-ui-perf-budgets`), or the CommonUI overview audit (`ue-umg-commonui`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the widget tree, whether an invalidation box or retainer is required, the written ticking-widget cap, and the CVars that may be toggled.
3. Confirm `UInvalidationBox` / `URetainerBox` on this pin. Use `GetCanCache` / `SetCanCache` and `IsRetainRendering` / `SetRetainRendering`. Do not call deprecated `InvalidateCache` as evidence, and do not invent `stat UMG`.
4. Apply the boxes and set `EWidgetTickFrequency` off where a tick is not required. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi` (a retainer needs a real RHI). Optional: record `Slate.EnableGlobalInvalidation`.
5. Capture `CCGS_UI INVALIDATION`. FAIL if a required box is not caching or retaining, or if `ticking` exceeds the written cap.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_UI` line is missing or when a written FAIL threshold is crossed.
- NEVER invent the console command `stat UMG`; it was not found in either official tree.
- NEVER treat deprecated `InvalidateCache()` as evidence that caching is on.
- NEVER require `UMGToolSet` or `SlateInspectorToolset` on 5.7.4 (5.8-only experimental plugins).
- NEVER pass `-nullrhi` for a retainer or invalidation proof on either pin.

### 4. Definition of Done (evidence required)

- Required evidence: the widget path, `GetCanCache` / `IsRetainRendering` values, the ticking-widget count versus the written cap, the host flags, and a `CCGS_UI INVALIDATION pin=... cached=... retain=... ticking=...` line.
- FAIL if the line is missing, a required box is not caching or retaining, `ticking` exceeds the written cap, `-nullrhi` was used, or `stat UMG` was treated as evidence.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Required `UInvalidationBox` has `GetCanCache()==true`
- [ ] Required `URetainerBox` has retain rendering on
- [ ] Deprecated `InvalidateCache` was not used as proof
- [ ] `ticking` is at or under the written cap
- [ ] Host used a real RHI; 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_UI INVALIDATION` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UInvalidationBox`, `URetainerBox`, `EWidgetTickFrequency`, `Slate.EnableGlobalInvalidation` and `Slate.InvalidationDebugging` were found. `stat UMG` was not. A live invalidation pass was not executed in this staging pass. |
| 5.8.4 | The same UMG types and Slate CVars are present. `UMGToolSet` and `SlateInspectorToolset` exist as 5.8-only experimental plugins and must not be required on 5.7.4. A live invalidation pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a retainer under `-nullrhi` has no render target worth measuring. Do not call 5.8-only inspector toolsets.
- 5.8.4: `UMGToolSet` / `SlateInspectorToolset` are experimental and off by default; they are optional, not a substitute for `GetCanCache`.
- Both pins: this line is not a frame-time budget; hand `time_ms` / `budget_ms` to `ue-ui-perf-budgets`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/UMG/Public/Components/InvalidationBox.h`, `RetainerBox.h`, `Engine/Source/Runtime/SlateCore/Private/SlateCoreClasses.cpp`.

<!-- skill-contract:end -->
