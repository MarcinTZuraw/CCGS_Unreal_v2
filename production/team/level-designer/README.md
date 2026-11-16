# level-designer

**Tier 3 - Specialist** | agent definition: `.claude/agents/level-designer.md`

## Role
Level layouts, pacing, encounter design

## Hierarchy
- Reports to: `game-designer`
- Also consults: none
- Direct reports: none
- Reviewed by (sign-off): `game-designer`
- Peer reviewer (lateral supervision): `world-builder`
- Escalation path: `game-designer` (unresolved: technical conflicts -> `technical-director`, design conflicts -> `creative-director`)

## Authority - files this agent owns
- `design/levels/`
- `Content/Maps/`

Editing outside these paths needs an explicit handoff or delegation from the owner
(coordination rule 5). Any file edit needs a lock: `python tools/locks.py acquire <path> --owner level-designer --task <id>`.

## Workspace
- `inbox/` messages addressed to you (read at /day-start; archived to `inbox/read/`)
- `outbox/` copies of messages you sent
- `notes.md` your private working notes

## Daily routine
1. `/day-start` - previous-day memory, inbox, locks, gaps, plan
2. Work under locks; append to the journal: `python tools/team.py journal level-designer "..." --kind done`
3. Hand work over with `/handoff`; ask for supervision with `/peer-review`; log missing data with `/gap-fill`
4. `/day-end` - journal, release locks, write previous-day memory

## Skills for this station
`/day-start`, `/day-end`, `/handoff`, `/lock-status`, `/ue-world-partition`, `/toolchain-check`, `/peer-review`, `/gap-fill`, `/team-status`, `/disc-level-design`, `/disc-procedural-gen`, `/blender-city-builder`
