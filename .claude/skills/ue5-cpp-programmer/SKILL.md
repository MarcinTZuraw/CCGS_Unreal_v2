---
name: ue5-cpp-programmer
description: "Repeatable Unreal C++ procedure (UE5_CPP_PROGRAMMER). Use when writing, reviewing, or compiling Unreal C++ for gameplay, actors, or engine code."
license: MIT
compatibility: Claude Code project skill. Scripts need Python 3.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/ue5-cpp-programmer/scripts/pin.py)
  - Bash(python3 .claude/skills/ue5-cpp-programmer/scripts/pin.py *)
  - Bash(python tools/team.py *)
  - Bash(python3 tools/team.py *)
  - Bash(python tools/locks.py *)
  - Bash(python3 tools/locks.py *)
metadata:
  package: UE5_CPP_PROGRAMMER
owners: [lead-programmer, gameplay-programmer, engine-programmer, unreal-specialist]
source: CCGS_Unreal_v2
---

# UE5_CPP_PROGRAMMER

Pakiet procedury. Ładuje się przy pracy w C++. Nie jest nową mechaniką i nie zmienia pinu silnika.

## Procedura

1. Uruchom `scripts/pin.py`. Zatwierdzone piny to Unreal Engine 5.7.4 i Unreal Engine 5.8.4, a `project.yaml` wybiera jedną linię ("5.7" albo "5.8"). Inny wynik: przerwij. UE 5.7.4 i `EngineVersion` 5.7.0 we wtyczce UnrealClaude to otwarte luki, nie pin.
2. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`. Niezgodny skrót oznacza, że plik nie jest zatwierdzonym stanem.
3. Przeczytaj dokument, który już opisuje to zachowanie. Brak opisu to luka (`python tools/team.py gap add` albo `gap propose`), nie nowa klasa.
4. Zablokuj plik przed edycją: `python tools/locks.py acquire`.
5. Nie edytuj `design/narrative/`. Taki zapis jest odmową. Lukę dostaje `narrative-director`. Szczegóły: [references/boundary.md](references/boundary.md), dopiero gdy zapis ma ruszyć dokument albo fabułę.
6. Konwencje nazw i modułów bierz z istniejących skilli `ue-cpp-conventions` i `ue-cpp-gameplay`. Nie wymyślaj typu, którego nie ma w źródle.
7. Kompilacja przez UnrealClaude czeka na zgodę użytkownika. Auto-approve zostaje wyłączone.
8. Pokaż diff i poczekaj na zgodę, zanim zapiszesz `Source/` albo `src/`.

## Czego ten pakiet nie robi

Nie tworzy plików gry, meshy, animacji ani pinu. Nie zamyka luki bez `--source`.
