---
name: world-optimization
description: "Repeatable world and level optimization procedure (WORLD_OPTIMIZATION). Use when profiling or optimizing a level, city, world, or frame time. A number requires an existing measurement file."
license: MIT
compatibility: Claude Code project skill. The budget script needs Python 3.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/world-optimization/scripts/budget.py)
  - Bash(python3 .claude/skills/world-optimization/scripts/budget.py *)
  - Bash(python tools/team.py *)
  - Bash(python3 tools/team.py *)
metadata:
  package: WORLD_OPTIMIZATION
owners: [performance-analyst, technical-artist]
source: CCGS_Unreal_v2
---

# WORLD_OPTIMIZATION

Pakiet procedury pomiaru. Liczba bez pliku pomiaru nie wchodzi do rekomendacji.

## Procedura

1. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`.
2. Budżet albo czas klatki podaj tylko z istniejącego pliku pomiaru. Uruchom `scripts/budget.py --source <plik>`. Brak źródła: przerwij i poproś o zrzut. Nie wymyślaj FPS, draw calli ani pamięci. Zasada: [references/measure.md](references/measure.md).
3. Rekomendację oddaj właścicielowi kodu albo świata. Nie edytuj cudzego `Source/`, `Content/` ani mapy.
4. Metodę pomiaru bierz z skilli `disc-performance-optimization` i `perf-profile`, gdy naprawdę profilujesz.
5. Komendy statystyk w edytorze idą przez UnrealClaude i nadal pytają użytkownika o zgodę.

## Czego ten pakiet nie robi

Nie ustala budżetu „z głowy”. Nie przepisuje pinu silnika. Nie tworzy sektorów.
