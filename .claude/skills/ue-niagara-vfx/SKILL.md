---
name: ue-niagara-vfx
description: "Niagara VFX integration and budget audit - system selection from existing assets, user parameters, scalability/effect types, pooling, spawning from C++, GPU vs CPU, profiling. MUST use when Niagara VFX integration and budgets are audited."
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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Niagara VFX integration and budgets are audited.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Existing assets first. List `NS_*`/`NE_*` systems and emitters under `Content/` (Glob). Pick one that fits; if none fits, log a gap (`/gap-fill`) - ...
3. Budget. Read performance keys in `project.yaml` (`frame_budget_ms`, `memory_ceiling_mb`) and any VFX budget in `design/art/`; if no VFX budget ...
4. Scalability. Every system has an Effect Type with cull distance, significance/max-instance limits and per-quality overrides; fixed bounds set for GPU ...
5. Spawning code. `UNiagaraFunctionLibrary::SpawnSystemAtLocation` / `SpawnSystemAttached` (or `UNiagaraComponent`) with pooling method set to ...
6. CPU vs GPU. GPU for large particle counts, CPU when gameplay reads particle data or needs collision queries; Data Interfaces and Data Channels ...
7. Measure. In a Development/Test build: `stat niagara`, `fx.Niagara.Debug.Hud` / Niagara Debugger, GPU time via `ProfileGPU`; deep captures via ...
8. Report: table effect, asset path, effect type, spawn site (`file:line`), measured cost, verdict. Coordinate audio cues in the same effect with ...
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER approve VFX that exceed the effect budget.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the VFX budget audit and cost captures.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every system has an effect type
- [ ] Pooling is used for frequent effects
- [ ] Cost per effect is measured

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | No per-pin difference is recorded in this skill: NOT ASSESSED until checked. |
| 5.8.4 | Same: check before use. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: before using any engine identifier from this skill, run `python tools/ue_api_anchor_check.py --skill ue-niagara-vfx` against the active pin; a missing identifier MUST NOT be used.
- Docs for one pin do not prove the other: open the Epic page with `?application_version=` set to the active pin.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `tools/team.py`
<!-- skill-contract:end -->
