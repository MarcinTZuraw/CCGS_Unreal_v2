# game-designer

**Tier 2 - Department lead** | agent definition: `.claude/agents/game-designer.md`

## Role
Mechaniki, systemy, progresja, balans; właściciel GDD

## Hierarchy
- Reports to: `creative-director`
- Direct reports: `economy-designer`, `level-designer`, `systems-designer`
- Reviewed by (sign-off): `creative-director`
- Peer reviewer (lateral supervision): `art-director`
- Escalation path: `creative-director` (unresolved: technical conflicts -> `technical-director`, design conflicts -> `creative-director`)

## Authority - files this agent owns
- `design/gdd/`

Editing outside these paths needs an explicit handoff or delegation from the owner
(coordination rule 5). Any file edit needs a lock: `python tools/locks.py acquire <path> --owner game-designer --task <id>`.

## Workspace
- `inbox/` messages addressed to you (read at /day-start; archived to `inbox/read/`)
- `outbox/` copies of messages you sent
- `notes.md` your private working notes

## Daily routine
1. `/day-start` - previous-day memory, inbox, locks, gaps, plan
2. Work under locks; append to the journal: `python tools/team.py journal game-designer "..." --kind done`
3. Hand work over with `/handoff`; ask for supervision with `/peer-review`; log missing data with `/gap-fill`
4. `/day-end` - journal, release locks, write previous-day memory

## Skills for this station
`/day-start`, `/day-end`, `/handoff`, `/peer-review`, `/gap-fill`, `/lock-status`, `/team-status`
