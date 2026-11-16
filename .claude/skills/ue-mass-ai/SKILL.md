---
name: ue-mass-ai
description: "Choose and set up Unreal game AI technology - Behavior Trees/EQS/Perception for few smart agents, StateTree, Mass Entity for crowds - with fragment/processor design and safety rules."
owners: [ai-programmer, engine-programmer]
argument-hint: "[agent-count / feature]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit
model: sonnet
---

# ue-mass-ai

**Responsible agents:** `ai-programmer`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Choose by scale and fidelity.** Roughly: tens of high-fidelity agents -> Behavior Tree + Blackboard + AIPerception + EQS + NavMesh (or StateTree for new work); hundreds to thousands of simple agents (crowds, traffic, swarms) -> Mass Entity (+ MassAI/MassCrowd/ZoneGraph, Smart Objects); hybrid: Mass for the crowd, promote nearby entities to full actors. Write the decision and the agent-count assumption down (`/architecture-decision`).
2. **Plugin status gate.** Mass and StateTree plugin maturity differs per engine version: check `docs/engine-reference/unreal/PLUGINS.md`; an experimental/beta plugin is a risk to log for `technical-director`, and it needs allowlist approval.
3. **Mass design.** Fragments hold data only (`FMassFragment`, `FMassTag`, shared and chunk fragments for per-archetype data); Processors hold logic (`UMassProcessor`, declared `ExecutionOrder`/`ExecuteBefore`/`ExecuteAfter`, processing phase, queries `FMassEntityQuery` with declared read/write access); traits in Entity Config assets compose archetypes; Observers react to add/remove; structural changes (add/remove fragments, destroy entities) only through deferred commands from the execution context, never inside iteration; simulation LOD and representation LOD defined for distance.
4. **Classic AI design.** One Blackboard schema per archetype; BT tasks short and abortable, services throttled; Perception stimuli sources registered; EQS queries have cost caps; NavMesh settings documented; Smart Objects claimed/released symmetrically.
5. **Debug and test.** Gameplay Debugger (apostrophe), `mass.*` debug commands (confirm names against the reference), visual logger; a deterministic automation test for decision logic (`/ue-automation-tests`); profile with `/ue-insights-profile` at target agent counts.
6. **Networking/streaming.** Server-authoritative simulation, representation replicated minimally (`/ue-replication-audit`); spawners must respect World Partition streaming (`/ue-world-partition`).

## Output
Decision record, fragment/processor/BT table, risks, verdict.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- Maturity: `MassEntity`, `MassGameplay`, `MassAI`, `MassCrowd` are Beta or Experimental in 5.7 (read the `.uplugin` `Beta/Experimental` flags before committing a design). State this in the verdict.
- Console names: `mass.*` commands exist but the exact names are NOT verified here; list them from the engine (`Source`/`Plugins/Runtime/MassGameplay`) or report `NOT SOURCEABLE`. `mass.debug` was NOT FOUND.
- Mass Debugger crashed in the editor on environment switch fixed in 5.7.1 (UE-314837, hotfix notes).

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-replication-audit`.
