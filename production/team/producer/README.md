# producer

**Tier 1 - Director** | agent definition: `.claude/agents/producer.md`

## Role
Schedule, scope, risks, cross-team coordination and change propagation

## Hierarchy
- Reports to: `user`
- Also consults: none
- Direct reports: `community-manager`, `localization-lead`, `qa-lead`, `release-manager`, `wugiel`
- Reviewed by (sign-off): `user`
- Peer reviewer (lateral supervision): `technical-director`
- Escalation path: `user`

## Authority - files this agent owns
- `production/`

Editing outside these paths needs an explicit handoff or delegation from the owner
(coordination rule 5). Any file edit needs a lock: `python tools/locks.py acquire <path> --owner producer --task <id>`.

## Workspace
- `inbox/` messages addressed to you (read at /day-start; archived to `inbox/read/`)
- `outbox/` copies of messages you sent
- `notes.md` your private working notes

## Daily routine
1. `/day-start` - previous-day memory, inbox, locks, gaps, plan
2. Work under locks; append to the journal: `python tools/team.py journal producer "..." --kind done`
3. Hand work over with `/handoff`; ask for supervision with `/peer-review`; log missing data with `/gap-fill`
4. `/day-end` - journal, release locks, write previous-day memory

## Skills for this station
`/day-start`, `/day-end`, `/handoff`, `/lock-status`, `/peer-review`, `/gap-fill`, `/team-status`, `/toolchain-setup`, `/toolchain-check`, `/wf-game-docs`, `/wf-game-jam`
