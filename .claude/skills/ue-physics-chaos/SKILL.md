---
name: ue-physics-chaos
description: "Chaos physics and collision workflow - channels/profiles, traces and overlaps, hit events, substepping and async physics, destruction/cloth/vehicle caveats, Chaos Visual Debugger and cost control."
owners: [engine-programmer, gameplay-programmer]
argument-hint: "[system | feature]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *)
model: sonnet
---

# ue-physics-chaos

**Responsible agents:** `engine-programmer`, `gameplay-programmer`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Read** `docs/engine-reference/unreal/modules/physics.md` (Chaos is the default solver in the pinned version; any plugin-based feature such as Mover, Chaos Vehicles or Geometry Collection is checked against `PLUGINS.md` and the allowlist first).
2. **Collision setup.** Project-level Object Channels and Trace Channels declared once (`Config/DefaultEngine.ini` `[/Script/Engine.CollisionProfile]`), named profiles per actor type; no per-instance ad-hoc responses. Queries use the right channel (`LineTraceSingleByChannel`/sweeps/overlaps) with `FCollisionQueryParams` (`bTraceComplex=false`, ignored actors set); complex collision as simple is a perf finding.
3. **Hit and overlap events.** Hit events need "Simulation Generates Hit Events" and a blocking response; overlap events need "Generate Overlap Events" on both sides; handlers are cheap and never spawn/destroy synchronously inside the physics callback without deferral.
4. **Simulation settings.** Physical materials for friction/restitution/surface type (audio/VFX hooks); substepping and async physics are project settings with a performance and determinism cost - enable only with a measured reason; physics-driven gameplay must not depend on frame rate.
5. **Destruction, cloth, vehicles.** Geometry Collection destruction needs LOD/lifetime limits and a debris budget; cloth cost scales with particle count and LOD; vehicles/Mover are version-sensitive - verify status in the reference before design (`NOT SOURCEABLE` otherwise).
6. **Debug and measure.** Collision view modes, `show collision`, Chaos Visual Debugger recordings, `stat physics`/`stat chaos`-style counters (confirm names in the reference); scene-query counts and solver time per frame go into `/ue-insights-profile`.
7. **Multiplayer.** Replicated physics uses the engine's physics replication path and server authority; hand details to `/ue-replication-audit`.

## Output
Collision matrix (channel x profile responses), findings with `file:line`, measurements vs budget, verdict.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- Mover / ChaosMover are Experimental in 5.7; do not recommend them for shipping work without the user's explicit acceptance of that risk. Chaos Visual Debugger plugin (`ChaosVD`) exists in the install.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-replication-audit`.

## UE 5.7.4 vs 5.8.4 (from Epic release notes; not verified against a 5.8 install)

- 5.8 points PhysicsMover users to the ChaosMover plugin and adds Chaos Modular Vehicles; check `engine.version` before recommending either.
- Details and sources: docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md

## Merged references (quodsoler, MIT)

The former `ue-cpp-physics-collision` skill (quodsoler/unreal-engine-skills `ue-physics-collision`, MIT, Copyright (c) 2025 quodsoler) was merged here so this topic has one canonical skill. Its C++ guidance and per-pin availability table are in [references/quodsoler-ue-physics-collision.md](references/quodsoler-ue-physics-collision.md); the files it pointed to are next to it:

- [references/collision-channel-setup.md](references/collision-channel-setup.md)
- [references/trace-patterns.md](references/trace-patterns.md)
