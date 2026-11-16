---
name: blender-city-builder
description: "Repeatable Blender 5.2 city and map procedure (BLENDER_CITY_BUILDER). Use when building or changing a city, map, or location through the official Blender MCP. Do not invent a sector list."
license: MIT
compatibility: Claude Code project skill. The scope script needs Python 3. Without Bash, read departments.json and PROJECT_TRUTH.md directly.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/blender-city-builder/scripts/scope.py)
  - Bash(python3 .claude/skills/blender-city-builder/scripts/scope.py *)
  - Bash(python tools/toolchain.py *)
  - Bash(python3 tools/toolchain.py *)
  - Bash(python tools/team.py *)
  - Bash(python3 tools/team.py *)
  - Bash(python tools/locks.py *)
  - Bash(python3 tools/locks.py *)
metadata:
  package: BLENDER_CITY_BUILDER
owners: [art-director, level-designer, technical-artist]
source: CCGS_Unreal_v2
---

# BLENDER_CITY_BUILDER

Pakiet procedury dla mapy i miasta w Blenderze. Dział świata ma ten zakres. Pakiet nie zatwierdza listy sektorów ani meshy.

## Procedura

1. Przeczytaj `PROJECT_TRUTH.md`. Uruchom `python tools/team.py truth check`, gdy masz Bash.
2. Uruchom `scripts/scope.py`. Wypisuje misję działu świata. Flaga `--list-sectors` kończy się odmową. Bez Basha przeczytaj misję `world` w `production/team/departments.json` i [references/scope.md](references/scope.md).
3. Osiem sektorów jest zakresem działu. Nie jest listą zatwierdzonych sektorów. Nie nadawaj nazw sektorom, meshom ani układowi miasta, jeśli nie ma ich w istniejącym pliku źródłowym.
4. Program modelowania to Blender 5.2. OpenRouter nie wchodzi w skład zestawu: obraz i concept art też powstają w tym Blenderze, nie w chmurze. Blender 4.10 i Blender 5.1 nie są tym programem i nie dostają dodatku. Most to oficjalny serwer Blender Lab w `third_party/blender_mcp`. Gniazdo dodatku to `localhost:9876`. Uruchom `python tools/toolchain.py require --agent ME --category modeling`. Kod 3 oznacza, że Blender nie jest gotowy: nie twórz meshu. Opis podpięcia: [docs/BLENDER-MCP.md](../../../docs/BLENDER-MCP.md) — czytaj go, gdy kod nie jest 0.
5. Sprawdź też `python tools/toolchain.py report`. Gdy wpis nie jest `ready`, zapisz lukę i napisz do `producer`. Nie udawaj, że mesh istnieje.
6. Zablokuj plik przed edycją.
7. Brakujący fakt mapy: `gap propose`. Propozycja nie zamyka luki.

Serwer MCP wykonuje kod Pythona w otwartym Blenderze. Fundacja Blendera pisze, że ten serwer nie ma osłony przed skasowaniem danych. Nie wysyłaj kodu poza bieżący plik blend i nie traktuj zamkniętego Blendera jako połączenia.

## Czego ten pakiet nie robi

Nie generuje listy ośmiu sektorów. Nie wymyśla geometrii, tekstur ani planu miasta.
