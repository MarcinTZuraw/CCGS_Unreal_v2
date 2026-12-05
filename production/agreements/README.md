# Agreements between agents

The NPC AI agent does not write audio paths until `audio-director` grants an agreement.

```bash
python tools/team.py boundary request --from ai-programmer --with audio-director --path design/audio/sfx/bark.md --task STORY-4 --summary "NPC needs a new cue"
python tools/team.py boundary grant AG-0001 --by audio-director
python tools/team.py boundary refuse AG-0001 --by audio-director --reason "the cue is already in the bank"
```

`AG-*.json` files are working state and do not enter git. `technical-director` sees the effect of every request in `production/impacts/_BOARD.md`.
An agreement expires after 72 hours.
