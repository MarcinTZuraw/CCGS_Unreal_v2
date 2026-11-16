# Uzgodnienia między agentami

Agent AI NPC nie zapisuje ścieżek audio, dopóki `audio-director` nie przyzna uzgodnienia.

```bash
python tools/team.py boundary request --from ai-programmer --with audio-director --path design/audio/sfx/bark.md --task STORY-4 --summary "NPC potrzebuje nowego cue"
python tools/team.py boundary grant AG-0001 --by audio-director
python tools/team.py boundary refuse AG-0001 --by audio-director --reason "cue jest już w banku"
```

Pliki `AG-*.json` są stanem roboczym i nie wchodzą do gita. Skutek każdego wniosku widzi `technical-director` w `production/impacts/_BOARD.md`.
Uzgodnienie wygasa po 72 godzinach.
