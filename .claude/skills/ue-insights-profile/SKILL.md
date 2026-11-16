---
name: ue-insights-profile
description: "Profile an Unreal build with stat commands and Unreal Insights traces - capture, analyse CPU/GPU/memory/loading, compare with budgets, produce ranked fixes."
owners: [performance-analyst, engine-programmer]
argument-hint: "[system | full] [cpu|gpu|memory|loading|net]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *)
model: sonnet
---

# ue-insights-profile

**Responsible agents:** `performance-analyst`, `engine-programmer`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Target.** Profile a Development or Test **packaged** (or standalone `-game`) build; PIE numbers are not budget evidence. Budgets come from `project.yaml` (`target_framerate`, `frame_budget_ms`, `memory_ceiling_mb`, `draw_call_limit`); no budget = `NOT ASSESSED - no budget` for the comparison, measurements are still reported.
2. **Quick triage in-game:** `stat unit` (Game/Draw/GPU thread), `stat fps`, `stat game`, `stat scenerendering`, `stat memory`/`stat llm`; whichever thread is the longest is the bottleneck to chase.
3. **Capture a trace.** Launch with trace channels, e.g. `<Game>.exe -trace=cpu,gpu,frame,log,bookmark,loadtime -tracefile="Saved/TraceSessions/<name>.utrace"` (add `memory`/`memtag` for Memory Insights, `net` for networking - confirm the channel names against the installed engine's `-trace=help` / Insights docs, else `NOT SOURCEABLE`). Reproduce one scenario per trace; add bookmarks/`TRACE_BOOKMARK` or `TRACE_CPUPROFILER_EVENT_SCOPE` around suspect code (code change -> lock + review).
4. **Analyse in Unreal Insights** (the user opens the `.utrace`; agents read exported CSV/summary the user provides - do not claim to have viewed a trace you cannot open): Timing view for hitches (top inclusive/exclusive timers), GPU track for pass costs, Memory Insights for leaks/allocation hot spots, Asset Loading Insights for hitch-causing loads.
5. **Rank the findings** by milliseconds saved vs. effort: tick cost, Blueprint VM time, GC spikes (`gc.*` settings, object churn), draw calls/overdraw, shader/PSO hitches (PSO precaching), streaming hitches (`/ue-world-partition`), Niagara (`/ue-niagara-vfx`), UI (`/ue-umg-commonui`), physics (`/ue-physics-chaos`).
6. **Report** with `/perf-profile` format: baseline numbers, the budget, top 5 offenders with evidence (trace file name, timer names), proposed fix, owner. `.utrace` files stay out of git (`Saved/` is ignored).

## Optional supplied CSV evidence (no capture or execution authorization)

For an already supplied, documented single-table CSV and separately approved explicit `ccgs.perf-csv-profile` v1: `python tools/perf_csv_check.py --csv "<provided.csv>" --profile "<explicit-approved-profile.json>"`. Retain the original export, column provenance/units, scenario/build, warmup/sample count, each aggregate, actual committed budgets and the `ccgs.perf-csv-assessment` v1 JSON. The checker does not resolve project.yaml/BUDGETS; reconcile all four budgets/directions externally first. Active approved values remain unknown until established; the disabled example and synthetic profiles grant no approval. profile.approved is an assertion, not a signature.

Only the checked samples may PASS/FAIL; incomplete/missing coverage is NOT ASSESSED. ThreadGame/GPU are not total-frame duration/FPS. Raw multi-section/compressed UE exports need separately reviewed mapping/normalization; actual UE CSV schema and end-to-end runtime integration remain OPEN. Public 5.7 API/flag documentation does not certify installed 5.7.4 behavior. No PerfReportTool path or flags are inferred: manual configuration plus separately authorized runtime verification is still needed; never scan refused roots. No new capture command, runtime execution, permission or automatic build blocker is introduced. Preserve existing performance.enforce resolution and all existing build/test policies; historical verification notes below do not certify this new checker workflow.

## Output
Ranked table plus verdict against budget. Fixes are handed over with `/handoff` to the owning programmer or `technical-artist`.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- Trace channel `LoadTime` exists in engine source (ExclusiveLoadPackageTimeTracker). The lower-case token `loadtime` in the `-trace=` list is NOT separately verified; channel names are matched case-insensitively by the trace system, so verify with `-trace=help` style output of the installed binary before relying on it.
- `stat llm` is present (LowLevelMemTracker.h).

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-build-package`.
