---
name: ue-physics-chaos
description: "Chaos physics and collision workflow - channels/profiles, traces and overlaps, hit events, substepping and async physics, destruction/cloth/vehicle caveats. MUST use when Chaos physics and collision are set up."
owners: [engine-programmer, gameplay-programmer]
argument-hint: "[system | feature]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *), Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *)
model: sonnet
---

# ue-physics-chaos

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

**Responsible agents:** `engine-programmer`, `gameplay-programmer`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Physics" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-in-unreal-engine?application_version=5.7)). `ChaosVD` (Chaos Visual Debugger) present, Beta, enabled by default. 130 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `ECC_GameTraceChannel50`, `FSceneQueryCommonParams`, `ICollisionQueryFilterCallback` (example/project names or absent on this pin) - never use them as engine API here. |
| UE 5.8.4 | Epic page "Physics" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-in-unreal-engine?application_version=5.8)). `ChaosVD` Beta, enabled by default. 130 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Chaos physics and collision are set up.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read `docs/engine-reference/unreal/modules/physics.md` (Chaos is the default solver in the pinned version; any plugin-based feature such as Mover, ...
3. Collision setup. Project-level Object Channels and Trace Channels declared once (`Config/DefaultEngine.ini` `[/Script/Engine.CollisionProfile]`), ...
4. Hit and overlap events. Hit events need "Simulation Generates Hit Events" and a blocking response; overlap events need "Generate Overlap Events" on ...
5. Simulation settings. Physical materials for friction/restitution/surface type (audio/VFX hooks); substepping and async physics are project settings ...
6. Destruction, cloth, vehicles. Geometry Collection destruction needs LOD/lifetime limits and a debris budget; cloth cost scales with particle count ...
7. Debug and measure. Collision view modes, `show collision`, Chaos Visual Debugger recordings, `stat physics`/`stat chaos`-style counters (confirm ...
8. Multiplayer. Replicated physics uses the engine's physics replication path and server authority; hand details to `/ue-replication-audit`.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER create collision channels without documenting them.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: `UnrealEditor-Cmd <Project>.uproject -ExecCmds="Automation RunTests <Project>.Physics;Quit" -unattended -ReportExportPath=<dir>` with the report showing those tests passed and the Chaos Visual Debugger recording of the test scene.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Channels and profiles are documented
- [ ] Traces use the right channel
- [ ] Physics cost is measured

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Physics" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-in-unreal-engine?application_version=5.7)). `ChaosVD` (Chaos Visual Debugger) present, Beta, enabled by default. 130 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `ECC_GameTraceChannel50`, `FSceneQueryCommonParams`, `ICollisionQueryFilterCallback` (example/project names or absent on this pin) - never use them as engine API here. |
| 5.8.4 | Epic page "Physics" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-in-unreal-engine?application_version=5.8)). `ChaosVD` Beta, enabled by default. 130 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: NEVER call `ECC_GameTraceChannel50`, `FSceneQueryCommonParams`, `ICollisionQueryFilterCallback` as engine API on this pin (not in the 5.7.4 tree; example or project names, or missing).
- 5.8.4: the 5.8-only items above are available here; after an engine update re-run `python tools/ue_api_anchor_check.py --skill ue-physics-chaos` before relying on them.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-in-unreal-engine?application_version=5.8
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `docs/engine-reference/unreal/modules/physics.md`
- Repository: `tools/team.py`
<!-- skill-contract:end -->
