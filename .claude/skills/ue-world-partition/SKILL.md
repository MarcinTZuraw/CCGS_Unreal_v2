---
name: ue-world-partition
description: "World Partition setup and audit - grid and streaming config, spatial loading flags, Data Layers, HLOD, One File Per Actor and team workflow, builders and commandlets."
owners: [level-designer, engine-programmer, technical-artist]
argument-hint: "[map-name] [audit|convert|hlod]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *)
model: sonnet
---

# ue-world-partition

**Responsible agents:** `world-builder`, `level-designer`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Is it needed?** Small or interior maps stay as non-partitioned levels. Open-world or large maps (roughly beyond a few km of play space or heavy actor counts) use World Partition. Record the decision and reason; a map's conversion is an ADR-level change (`/architecture-decision`) and needs `technical-director` agreement.
2. **Config audit.** Runtime grid(s): cell size and loading range match the longest gameplay sight line and the streaming budget; actors that must always exist are not spatially loaded; small decorative actors rely on HLOD/instancing; streaming sources (player controller, plus extra `UWorldPartitionStreamingSourceComponent` for cinematics/fast travel) are defined.
3. **Data Layers.** Editor-only layers for working sets, Runtime layers for gameplay states (day/night, quest phases) with explicit activation owners in code; no hidden dependency from always-loaded content to layer content.
4. **HLOD.** HLOD layers defined; build with the `WorldPartitionBuilderCommandlet` (HLOD builder) from the installed editor - run in the background, `/ue-build-package` rules for paths; without an editor install report `NOT ASSESSED - builder not run`.
5. **One File Per Actor and teamwork.** OFPA means each actor is its own file: several agents/people may edit one map concurrently, but every touched actor file must be checked out/locked: lock the actor folder prefix with `python tools/locks.py acquire "Content/Maps/<Map>/__ExternalActors__/" --owner <agent> --task <id>` and use VCS exclusive checkout for binaries (`/ue-source-control`).
6. **Navigation and AI.** Navmesh streaming (runtime generation, nav invokers where applicable) and Mass/AI spawners checked for streaming safety (`/ue-mass-ai`).
7. **Verify.** In PIE: `wp.Runtime.ToggleDrawRuntimeHash2D` (confirm exact console variable in the engine reference) and World Partition editor window; test fast travel and a cold start from an unloaded cell.

## Output
Per-map table (partitioned?, grid, HLOD built?, layers, open issues), verdict, tasks per owner. Level layout decisions stay with `level-designer`; streaming/tech config with `world-builder` plus `lead-programmer` review.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- `HLODsBuilder` exists (WorldPartitionHLODsBuilder.cpp).
- OFPA + Git LFS: thousands of external-actor files make `git status`/checkout slow (each file = LFS pointer + index entry). Prefer Perforce for large OFPA worlds, or lock per actor file; source: https://usourcecontrol.com/guides/one-file-per-actor-source-control (secondary).

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-source-control`.

## UE 5.7.4 vs 5.8.4 (from Epic release notes; not verified against a 5.8 install)

- 5.8 adds World Partition / World Streaming Insights (experimental), HLOD build for a selected region and Mesh Terrain (experimental, WP/OFPA aware); 5.7 has the Custom HLOD actor class and reworked HLOD layers. Do not prescribe 5.8-only tools in a 5.7 project.
- Details and sources: docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md
