# narrative-director

**Tier 2 - Department lead** | agent definition: `.claude/agents/narrative-director.md`

## Role
Fabuła, świat, postacie, strategia dialogów

## Hierarchy
- Reports to: `creative-director`
- Direct reports: `world-builder`, `writer`
- Reviewed by (sign-off): `creative-director`
- Peer reviewer (lateral supervision): `audio-director`
- Escalation path: `creative-director` (unresolved: technical conflicts -> `technical-director`, design conflicts -> `creative-director`)

## Authority - files this agent owns
- `design/narrative/`

Editing outside these paths needs an explicit handoff or delegation from the owner
(coordination rule 5). Any file edit needs a lock: `python tools/locks.py acquire <path> --owner narrative-director --task <id>`.

C++ agents (discipline `cpp`) must not edit `design/narrative/` themselves. When `production/impacts/_BOARD.md` shows a refused attempt, you decide whether the story document changes.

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
`/day-start`, `/day-end`, `/handoff`, `/peer-review`, `/gap-fill`, `/lock-status`, `/team-status`
