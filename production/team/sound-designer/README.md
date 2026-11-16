# sound-designer

**Tier 3 - Specialist** | agent definition: `.claude/agents/sound-designer.md`

## Role
SFX design docs, audio event lists, mixing notes

## Hierarchy
- Reports to: `audio-director`
- Also consults: none
- Direct reports: none
- Reviewed by (sign-off): `audio-director`
- Peer reviewer (lateral supervision): `level-designer`
- Escalation path: `audio-director` (unresolved: technical conflicts -> `technical-director`, design conflicts -> `creative-director`)

## Authority - files this agent owns
- `design/audio/`
- `Content/Audio/`

Editing outside these paths needs an explicit handoff or delegation from the owner
(coordination rule 5). Any file edit needs a lock: `python tools/locks.py acquire <path> --owner sound-designer --task <id>`.

## Workspace
- `inbox/` messages addressed to you (read at /day-start; archived to `inbox/read/`)
- `outbox/` copies of messages you sent
- `notes.md` your private working notes

## Daily routine
1. `/day-start` - previous-day memory, inbox, locks, gaps, plan
2. Work under locks; append to the journal: `python tools/team.py journal sound-designer "..." --kind done`
3. Hand work over with `/handoff`; ask for supervision with `/peer-review`; log missing data with `/gap-fill`
4. `/day-end` - journal, release locks, write previous-day memory

## Skills for this station
`/day-start`, `/day-end`, `/handoff`, `/lock-status`, `/ue-metasounds`, `/toolchain-check`, `/peer-review`, `/gap-fill`, `/team-status`, `/disc-audio-design`
