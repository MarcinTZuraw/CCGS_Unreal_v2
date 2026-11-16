---
name: ue-umg-commonui
description: "UMG and CommonUI workflow - activatable widget stacks, input routing and focus, styling, event-driven binding (MVVM), UI performance checks."
owners: [ue-umg-specialist, ui-programmer]
argument-hint: "[audit|setup] [screen-or-widget]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit
model: sonnet
---

# ue-umg-commonui

**Responsible agents:** `ue-umg-specialist`, `ui-programmer`, `accessibility-specialist`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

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
