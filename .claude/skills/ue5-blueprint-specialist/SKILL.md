---
name: ue5-blueprint-specialist
description: "Repeatable Blueprint procedure (UE5_BLUEPRINT_SPECIALIST). Use when editing a Blueprint, a Blueprint graph, or the Blueprint/C++ boundary."
license: MIT
compatibility: Claude Code project skill. The consent script needs Python 3. The procedure also works by reading the settings header.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/ue5-blueprint-specialist/scripts/consent.py)
  - Bash(python3 .claude/skills/ue5-blueprint-specialist/scripts/consent.py *)
metadata:
  package: UE5_BLUEPRINT_SPECIALIST
owners: [ue-blueprint-specialist]
source: CCGS_Unreal_v2
---

# UE5_BLUEPRINT_SPECIALIST

Pakiet procedury dla grafów Blueprint. Nie tworzy zasobu, którego nie ma w projekcie.

## Procedura

1. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`, jeśli masz Bash. Bez Basha przeczytaj plik i nie traktuj rozjazdu skrótu jako faktu.
2. Weź wzorzec z istniejących skilli `ue-blueprints` i `ue-bp-cpp-boundary`. Czytaj je, gdy układasz graf. Nie wymyślaj assetu.
3. Pokaż zmianę grafu i poczekaj na zgodę użytkownika, zanim zapiszesz `Content/Blueprints/`.
4. Zgodę na skrypt i kompilację sprawdź skryptem `scripts/consent.py`, gdy Bash jest dostępny. Bez Basha przeczytaj `Plugins/UnrealClaude/Source/UnrealClaude/Public/UnrealClaudeSettings.h` i potwierdź `bAutoApproveScripts = false`. Szczegóły: [references/consent.md](references/consent.md).
5. Kod C++, którego graf potrzebuje, idzie do właściciela C++ (`ue5-cpp-programmer`). Nie dokładaj cichej klasy.
6. Brak opisu zachowania to luka, nie nowy węzeł.

## Czego ten pakiet nie robi

Nie włącza auto-approve. Nie odkrywa `execute_script` ani `run_console_command`. Nie zmienia pinów (UE 5.7.4 i UE 5.8.4).
