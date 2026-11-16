# world-builder

**Tier 3 - Specialist** | agent definition: `.claude/agents/world-builder.md`

## Role
World rules, factions, history, geography

## Hierarchy
- Reports to: `narrative-director`
- Also consults: none
- Direct reports: none
- Reviewed by (sign-off): `narrative-director`
- Peer reviewer (lateral supervision): `writer`
- Escalation path: `narrative-director` (unresolved: technical conflicts -> `technical-director`, design conflicts -> `creative-director`)

## Authority - files this agent owns
- `design/narrative/world/`

Editing outside these paths needs an explicit handoff or delegation from the owner
(coordination rule 5). Any file edit needs a lock: `python tools/locks.py acquire <path> --owner world-builder --task <id>`.

## Workspace
- `inbox/` messages addressed to you (read at /day-start; archived to `inbox/read/`)
- `outbox/` copies of messages you sent
- `notes.md` your private working notes

## Daily routine
1. `/day-start` - previous-day memory, inbox, locks, gaps, plan
2. Work under locks; append to the journal: `python tools/team.py journal world-builder "..." --kind done`
3. Hand work over with `/handoff`; ask for supervision with `/peer-review`; log missing data with `/gap-fill`
4. `/day-end` - journal, release locks, write previous-day memory

## Skills for this station
`/day-start`, `/day-end`, `/handoff`, `/lock-status`, `/ue-world-partition`, `/toolchain-check`, `/peer-review`, `/gap-fill`, `/team-status`, `/lore-guard`
