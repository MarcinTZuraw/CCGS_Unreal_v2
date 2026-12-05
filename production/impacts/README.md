# Effects of changes that cross boundaries

The technical director (`technical-director`) reads the effect on the whole project here when:

- a C++ agent reaches for `design/narrative/` — the write is forbidden, and the attempt stays anyway;
- an NPC AI agent reaches for the audio system — the write waits for an agreement from `audio-director`.

Generated board: `_BOARD.md` (created at the first event, not in git).
Preview: `python tools/team.py boundary impacts`.

Individual `IM-*.json` events are working state and also do not enter git.
