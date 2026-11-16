---
name: npc-ai-engineer
description: "Repeatable NPC AI procedure (NPC_AI_ENGINEER). Use when implementing NPC behavior, perception, navigation, or behavior trees. Audio paths need an audio-director agreement."
license: MIT
compatibility: Claude Code project skill. The audio-path script needs Python 3.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/npc-ai-engineer/scripts/audio_path.py)
  - Bash(python3 .claude/skills/npc-ai-engineer/scripts/audio_path.py *)
  - Bash(python tools/team.py *)
  - Bash(python3 tools/team.py *)
  - Bash(python tools/locks.py *)
  - Bash(python3 tools/locks.py *)
metadata:
  package: NPC_AI_ENGINEER
owners: [ai-programmer]
source: CCGS_Unreal_v2
---

# NPC_AI_ENGINEER

Pakiet procedury dla AI NPC. Nie dodaje postaci ani kwestii, których nie ma w zatwierdzonym stanie.

## Procedura

1. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`. W tym pliku nie ma zatwierdzonego zachowania NPC.
2. Przeczytaj istniejący dokument zachowania. Brak to luka, nie nowy NPC.
3. Zanim ruszysz ścieżkę audio, uruchom `scripts/audio_path.py --path <ścieżka>`. Bez pliku uzgodnienia od `audio-director` zapis stoi. Ścieżki i powód: [references/audio.md](references/audio.md).
4. Nie edytuj audio po to, żeby NPC „zaczął mówić”.
5. Zablokuj `src/ai/` przed edycją własnego kodu.
6. Skille `ue-behavior-trees` i `disc-game-ai` opisują technikę. Nie są zgodą na nową postać.

## Czego ten pakiet nie robi

Nie wymyśla drzewa zachowań, kwestii ani pinu silnika. Nie zamyka luki bez `--source`.
