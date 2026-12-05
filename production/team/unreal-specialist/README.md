# unreal-specialist

**Tier 3 - Specialist** | agent definition: `.claude/agents/unreal-specialist.md`

## Role
Unreal Engine 5 authority: Blueprint vs C++, subsystems, UE conventions

## Hierarchy
- Reports to: `lead-programmer`
- Also consults: `technical-director`
- Direct reports: `ue-blueprint-specialist`, `ue-gas-specialist`, `ue-replication-specialist`, `ue-umg-specialist`
- Reviewed by (sign-off): `lead-programmer`
- Peer reviewer (lateral supervision): `engine-programmer`
- Escalation path: `lead-programmer` (unresolved: technical conflicts -> `technical-director`, design conflicts -> `creative-director`)

## Authority - files this agent owns
- `Source/`
- `Config/`
- `docs/engine-reference/unreal/`

Editing outside these paths needs an explicit handoff or delegation from the owner
(coordination rule 5). Any file edit needs a lock: `python tools/locks.py acquire <path> --owner unreal-specialist --task <id>`.

## Responsibility boundaries

- **Forbidden** (`cpp-no-story-docs`): do not edit `design/narrative/`. A C++ agent does not change story documentation on their own. The meaning of the story stays with narrative-director. A code change that moves that meaning goes in as a gap, not as a document edit.
- Effects on the whole project, including a refused write, go to `technical-director` (`production/impacts/_BOARD.md`).

## Workspace
- `inbox/` messages addressed to you (read at /day-start; archived to `inbox/read/`)
- `outbox/` copies of messages you sent
- `notes.md` your private working notes

## Daily routine
1. `/day-start` - previous-day memory, inbox, locks, gaps, plan
2. Work under locks; append to the journal: `python tools/team.py journal unreal-specialist "..." --kind done`
3. Hand work over with `/handoff`; ask for supervision with `/peer-review`; log missing data with `/gap-fill`
4. `/day-end` - journal, release locks, write previous-day memory

## Skills for this station
`/day-start`, `/day-end`, `/handoff`, `/lock-status`, `/peer-review`, `/ue-cpp-conventions`, `/ue-bp-cpp-boundary`, `/ue-plugin-dev`, `/gap-fill`, `/team-status`, `/disc-performance-optimization`, `/ue5-cpp-programmer`, `/ue-build-package`, `/ue5-cpp-programmer`
