---
name: ue-umg-commonui
description: "UMG and CommonUI workflow - activatable widget stacks, input routing and focus, styling, event-driven binding (MVVM), UI performance checks. MUST use when UI is built with UMG and CommonUI."
owners: [ue-umg-specialist, ui-programmer]
argument-hint: "[audit|setup] [screen-or-widget]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit
model: sonnet
---

# ue-umg-commonui

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

**Responsible agents:** `ue-umg-specialist`, `ui-programmer`, `accessibility-specialist`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Common UI" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/common-ui-plugin-for-advanced-user-interfaces-in-unreal-engine?application_version=5.7)). `CommonUI` plugin present, Beta, off by default. 8 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| UE 5.8.4 | Epic page "Common UI" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/common-ui-plugin-for-advanced-user-interfaces-in-unreal-engine?application_version=5.8)). `CommonUI` present, off by default, no longer flagged Beta in its `.uplugin` file. 8 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Pre-flight.** Read `docs/engine-reference/unreal/plugins/common-ui.md` and `modules/ui.md`. Confirm `CommonUI`, `UMG`, `Slate`, `SlateCore` modules and that the CommonUI plugin is on the project's plugin allowlist.
2. **Layout architecture.** One root layout widget with layers (e.g. Game HUD, Game Menu, Menu, Modal) each a `UCommonActivatableWidgetStack`; screens derive from `UCommonActivatableWidget`; pushing and popping goes through one UI subsystem/manager, never `AddToViewport` scattered around gameplay code. Soft class references for screens (`TSoftClassPtr`), loaded asynchronously.
3. **Input and focus.** Per-screen `GetDesiredFocusTarget()`, `bIsBackHandler`/back action, `RegisterUIActionBinding` with Common Input Action data table rows (never hard-coded keys); gamepad-first navigation order verified; the active input type (keyboard/gamepad) drives glyphs via `CommonInputSubsystem`. Cross-check with `/ue-enhanced-input` for context priorities.
4. **Data flow.** Prefer event-driven updates (delegates, view models via the MVVM plugin if enabled for the pinned version - confirm in the reference) over per-frame function bindings; no game-logic in widget Blueprints; all player-visible text is `FText` with localization keys (`/localize`).
5. **Styling.** Styles through `UCommonButtonStyle`/text styles and shared style assets; no per-widget hard-coded colours or fonts; reuse existing styles.
6. **Performance audit.** Widget Tick frequency off unless needed; `InvalidationBox`/`RetainerBox` only with measurement; collapse vs hidden (hidden still lays out); large lists use `ListView`/`TileView` with entry widgets, not hundreds of children; `stat slate`, `stat game`, Widget Reflector, Slate invalidation debugging in PIE. Budgets from `project.yaml` performance keys; deep profiling via `/ue-insights-profile`.
7. **Accessibility/UX.** Text scaling, contrast, remapping and focus visibility checked against `design/ux/` specs; escalate design questions to `ux-designer`.

## Output
Per-screen table (screen, stack, focus target, bindings, tick/perf notes, issues) and verdict. Implementation in `setup` mode is proposed first and written only after "May I write this to [paths]?".

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- CommonUI and the MVVM plugin (`ModelViewViewModel`) are Beta in 5.7; mark view-model based designs as Beta risk in the verdict. `ModelViewViewModel.uplugin` exists in the install.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-enhanced-input`.

## UE 5.7.4 vs 5.8.4 (from Epic release notes; not verified against a 5.8 install)

- 5.8 renames Slate `EWindowType::GameWindow` usage to `EWindowType::Normal` and "OnlyGameWindow" CVars to "OnlyProjectContent"; a `.Build.cs` depending on `SlateRHIRenderer` may also need `SlateBaseRenderer`.
- Details and sources: docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UI is built with UMG and CommonUI.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Pre-flight. Read `docs/engine-reference/unreal/plugins/common-ui.md` and `modules/ui.md`. Confirm `CommonUI`, `UMG`, `Slate`, `SlateCore` modules and ...
3. Layout architecture. One root layout widget with layers (e.g. Game HUD, Game Menu, Menu, Modal) each a `UCommonActivatableWidgetStack`; screens ...
4. Input and focus. Per-screen `GetDesiredFocusTarget()`, `bIsBackHandler`/back action, `RegisterUIActionBinding` with Common Input Action data table ...
5. Data flow. Prefer event-driven updates (delegates, view models via the MVVM plugin if enabled for the pinned version - confirm in the reference) over ...
6. Styling. Styles through `UCommonButtonStyle`/text styles and shared style assets; no per-widget hard-coded colours or fonts; reuse existing styles.
7. Performance audit. Widget Tick frequency off unless needed; `InvalidationBox`/`RetainerBox` only with measurement; collapse vs hidden (hidden still ...
8. Accessibility/UX. Text scaling, contrast, remapping and focus visibility checked against `design/ux/` specs; escalate design questions to ...
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER bind UI to gameplay with per-frame property bindings where events suffice.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets and a PIE capture of input routing between two activatable widgets with gamepad and mouse.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Input routing works for gamepad
- [ ] Widgets are pooled or reused
- [ ] UI cost is measured

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Common UI" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/common-ui-plugin-for-advanced-user-interfaces-in-unreal-engine?application_version=5.7)). `CommonUI` plugin present, Beta, off by default. 8 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| 5.8.4 | Epic page "Common UI" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/common-ui-plugin-for-advanced-user-interfaces-in-unreal-engine?application_version=5.8)). `CommonUI` present, off by default, no longer flagged Beta in its `.uplugin` file. 8 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.8.4: `CommonUI` present, off by default, no longer flagged Beta in its `.uplugin` file.
- 5.7.4: no 5.7.4-only pitfall was found in the pin check; anything described only for 5.8 is NOT available on 5.7.4.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/common-ui-plugin-for-advanced-user-interfaces-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/common-ui-plugin-for-advanced-user-interfaces-in-unreal-engine?application_version=5.8
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `docs/engine-reference/unreal/plugins/common-ui.md`
- Repository: `tools/team.py`
<!-- skill-contract:end -->
