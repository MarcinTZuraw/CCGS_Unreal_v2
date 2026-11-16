# ue-blueprint-specialist

**Tier 3 - Specialist** | agent definition: `.claude/agents/ue-blueprint-specialist.md`

## Role
Blueprint architecture and BP/C++ boundary

## Hierarchy
- Reports to: `unreal-specialist`
- Also consults: none
- Direct reports: none
- Reviewed by (sign-off): `unreal-specialist`
- Peer reviewer (lateral supervision): `technical-artist`
- Escalation path: `unreal-specialist` (unresolved: technical conflicts -> `technical-director`, design conflicts -> `creative-director`)

## Authority - files this agent owns
- `Content/Blueprints/`

Editing outside these paths needs an explicit handoff or delegation from the owner
(coordination rule 5). Any file edit needs a lock: `python tools/locks.py acquire <path> --owner ue-blueprint-specialist --task <id>`.

## Workspace
- `inbox/` messages addressed to you (read at /day-start; archived to `inbox/read/`)
- `outbox/` copies of messages you sent
- `notes.md` your private working notes

## Daily routine
1. `/day-start` - previous-day memory, inbox, locks, gaps, plan
2. Work under locks; append to the journal: `python tools/team.py journal ue-blueprint-specialist "..." --kind done`
3. Hand work over with `/handoff`; ask for supervision with `/peer-review`; log missing data with `/gap-fill`
4. `/day-end` - journal, release locks, write previous-day memory

## Skills for this station
`/day-start`, `/day-end`, `/handoff`, `/lock-status`, `/ue-bp-cpp-boundary`, `/ue-asset-pipeline`, `/peer-review`, `/gap-fill`, `/team-status`, `/ue5-blueprint-specialist`, `/ue-enhanced-input`, `/ue5-blueprint-specialist`
