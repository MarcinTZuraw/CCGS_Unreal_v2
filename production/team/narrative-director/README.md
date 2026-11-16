# narrative-director

**Tier 2 - Department lead** | agent definition: `.claude/agents/narrative-director.md`

## Role
Story, world, character and dialogue strategy

## Hierarchy
- Reports to: `creative-director`
- Also consults: none
- Direct reports: `world-builder`, `writer`
- Reviewed by (sign-off): `creative-director`
- Peer reviewer (lateral supervision): `game-designer`
- Escalation path: `creative-director` (unresolved: technical conflicts -> `technical-director`, design conflicts -> `creative-director`)

## Authority - files this agent owns
- `design/narrative/`

Editing outside these paths needs an explicit handoff or delegation from the owner
(coordination rule 5). Any file edit needs a lock: `python tools/locks.py acquire <path> --owner narrative-director --task <id>`.

## Workspace
- `inbox/` messages addressed to you (read at /day-start; archived to `inbox/read/`)
- `outbox/` copies of messages you sent
- `notes.md` your private working notes

## Daily routine
1. `/day-start` - previous-day memory, inbox, locks, gaps, plan
2. Work under locks; append to the journal: `python tools/team.py journal narrative-director "..." --kind done`
3. Hand work over with `/handoff`; ask for supervision with `/peer-review`; log missing data with `/gap-fill`
4. `/day-end` - journal, release locks, write previous-day memory

## Skills for this station
`/day-start`, `/day-end`, `/handoff`, `/lock-status`, `/peer-review`, `/gap-fill`, `/team-status`, `/disc-dialogue-systems`, `/genre-rpg`, `/genre-visual-novel`, `/lore-guard`
