# Agent Coordination Rules

1. **Vertical Delegation**: Leadership agents delegate to department leads, who
   delegate to specialists. Never skip a tier for complex decisions.
2. **Horizontal Consultation**: Agents at the same tier may consult each other
   but must not make binding decisions outside their domain.
3. **Conflict Resolution**: When two agents disagree, escalate to the shared
   parent. If no shared parent, escalate to `creative-director` for design
   conflicts or `technical-director` for technical conflicts.
4. **Change Propagation**: When a design change affects multiple domains, the
   `producer` agent coordinates the propagation.
5. **No Unilateral Cross-Domain Changes**: An agent must never modify files
   outside its designated directories without explicit delegation.
6. **C++ does not edit story documentation**. Agents with discipline `cpp`
   must not modify `design/narrative/`. A code change that implies a story
   change is a gap for `narrative-director`, not a doc edit.
7. **NPC AI does not touch audio without agreement**. `ai-programmer` must
   not modify audio paths until `audio-director` grants it
   (`python tools/team.py boundary grant`). `technical-director` reads the
   effect on the whole project, including a refused write
   (`python tools/team.py boundary impacts`). A row on that board is not
   permission to edit.

## Model Tier Assignment

Read `.claude/docs/model-tiers.md` on demand. It carries the tier table, the
per-skill assignments and the authoring rule.

**Key point:** whether a skill's `model:` is used
depends on how the skill starts. Typed as `/skill-name`: yes, except a `haiku`
pin in auto mode. Started by Claude through the Skill tool: no. Never tell a
user a `haiku` skill saves money; an `opus` skill typed in a Sonnet session
costs more. The agent-side `model:` is a different mechanism, and is applied.

## Subagents vs Agent Teams

This project uses two distinct multi-agent patterns:

### Subagents (current, always active)
Spawned via the `Agent` tool within a single Claude Code session (renamed from
`Task` in Claude Code 2.1.63; `Task` still works as an alias). Used by all
`team-*` skills and orchestration skills. Subagents share the session's
permission context, run sequentially or in parallel within the session, and
return results to the parent.

**When to spawn in parallel**: If two subagents' inputs are independent (neither
needs the other's output to begin), spawn both `Agent` calls simultaneously
rather than waiting. Example: `/review-all-gdds` **Phase 2** (consistency) and
**Phase 3** (design theory) are independent — spawn both at the same time.
Phase 1 loads the GDDs and both depend on it, so it is the one phase here that
must NOT be parallelised.

### Agent Teams (experimental — opt-in)
Multiple independent Claude Code *sessions* coordinated via a shared task list.
Opt-in only — read `.claude/docs/agent-teams.md` on demand before proposing one.

## Parallel Task Protocol

When an orchestration skill spawns multiple independent agents:

1. Issue all independent `Agent` calls before waiting for any result
2. Collect all results before proceeding to dependent phases
3. If any agent is BLOCKED, surface it immediately — do not silently skip
4. Always produce a partial report if some agents complete and others block

## Godot Specialist Handoffs (Godot-only edition)

Generic agents keep ownership of the discipline; the Godot specialist supplies engine-specific
diagnosis and implementation guidance, and never overrides a director or lead.

| Generic owner | Godot specialist it consults | Boundary |
|---------------|------------------------------|----------|
| `ui-programmer` | `godot-ui-specialist` (`specialists.ui`) | specialist validates Control/Theme/focus patterns; ui-programmer implements |
| `network-programmer` | `godot-multiplayer-specialist` | specialist owns MultiplayerAPI usage; network-programmer owns netcode design and sign-off; `security-engineer` reviews authority/validation |
| `performance-analyst` | `godot-performance-specialist` | specialist diagnoses with Godot tools; analyst owns budgets and metric history; neither rewrites game systems |
| `technical-artist` | `godot-asset-pipeline-specialist` | specialist owns import settings and conventions; look/feel decisions stay with `art-director` |
| `devops-engineer` / `release-manager` | `godot-build-export-engineer` | specialist owns export presets, headless export and test runs in CI; devops owns hosting/deployment; release-manager owns version and go/no-go |
