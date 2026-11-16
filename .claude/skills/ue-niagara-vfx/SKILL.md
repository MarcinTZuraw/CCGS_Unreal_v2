---
name: ue-niagara-vfx
description: "Niagara VFX integration and budget audit - system selection from existing assets, user parameters, scalability/effect types, pooling, spawning from C++, GPU vs CPU, profiling."
owners: [technical-artist, performance-analyst]
argument-hint: "[system-or-effect]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit
model: sonnet
---

# ue-niagara-vfx

**Responsible agents:** `technical-artist`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Existing assets first.** List `NS_*`/`NE_*` systems and emitters under `Content/` (Glob). Pick one that fits; if none fits, log a gap (`/gap-fill`) - do not author new Niagara assets here.
2. **Budget.** Read performance keys in `project.yaml` (`frame_budget_ms`, `memory_ceiling_mb`) and any VFX budget in `design/art/`; if no VFX budget exists, say `NOT ASSESSED - no VFX budget` rather than assuming one.
3. **Scalability.** Every system has an Effect Type with cull distance, significance/max-instance limits and per-quality overrides; fixed bounds set for GPU emitters; fire-and-forget effects have a lifetime.
4. **Spawning code.** `UNiagaraFunctionLibrary::SpawnSystemAtLocation` / `SpawnSystemAttached` (or `UNiagaraComponent`) with pooling method set to auto-release for transient effects; `SetVariable*` calls use the exact User parameter names (`User.` namespace) - verify the names against the asset or log `NOT ASSESSED`; never spawn per tick; `bAutoDestroy`/pool release handled.
5. **CPU vs GPU.** GPU for large particle counts, CPU when gameplay reads particle data or needs collision queries; Data Interfaces and Data Channels documented where used.
6. **Measure.** In a Development/Test build: `stat niagara`, `fx.Niagara.Debug.Hud` / Niagara Debugger, GPU time via `ProfileGPU`; deep captures via `/ue-insights-profile`. Record numbers against the budget.
7. **Report:** table effect, asset path, effect type, spawn site (`file:line`), measured cost, verdict. Coordinate audio cues in the same effect with `sound-designer`.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- The class name `UNiagaraFunctionLibrary` was NOT FOUND under that spelling in the searched path; the stock API is in the Niagara plugin - confirm the header before citing it, else `NOT SOURCEABLE`.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-insights-profile`.
