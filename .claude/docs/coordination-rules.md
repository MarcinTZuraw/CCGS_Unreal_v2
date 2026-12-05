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
6. **Team Protocol**: every agent works from its own workspace
   (`production/team/<agent>/`), locks files before editing, journals its work,
   hands tasks over with `/handoff`, is supervised through `/peer-review`, and
   logs missing data with `/gap-fill`. Mandatory rule: `.claude/rules/team-protocol.md`.
   Spec: `docs/TEAM-SYSTEM-SPEC.md`.
6. **C++ does not edit story documentation**. Agents with discipline `cpp`
   must not modify `design/narrative/`. A code change that implies a story
   change is a gap for `narrative-director`, not a doc edit.
7. **NPC AI does not touch audio without agreement**. `ai-programmer` must
   not modify audio paths until `audio-director` grants it
   (`python tools/team.py boundary grant`). `technical-director` reads the
   effect on the whole project, including a refused write
   (`python tools/team.py boundary impacts`). A row on that board is not
   permission to edit.

## Technical Director launch (libraries and kit currency)

`technical-director` owns web research and any UPDATE of CCGS structure (engine
plugins, toolchain, `ccgs_currency`) **before** studio START. Other agents do not
upgrade libraries. Gate: `python tools/td_launch.py allow-start`. Local WGL training data is synced with `python tools/wgl_bridge.py sync` (`docs/WGL-BRIDGE.md`); only the allowlisted overlap lands in `production/wgl-sync/`.

## Author scenario order
Work follows the stage order and data ownership in `.claude/docs/scenario/scenario-pipeline.yaml`; rules in `.claude/rules/author-scenario.md`. Only the human author approves the scenario and its changes; no tier approves on the author's behalf.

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
At `team.size: individual` or `small`, do not spawn a second agent to “be thorough”.
If the post id is one of the twelve algorithm seats (`python tools/algorithm_seat.py <id>`), run that CLI instead of `Agent`.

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
