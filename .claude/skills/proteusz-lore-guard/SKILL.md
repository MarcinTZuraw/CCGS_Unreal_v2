---
name: lore-guard
description: "Repeatable lore guard (LORE_GUARD). Use when writing, editing, or checking kanon lore, story, dialogue, or any file under design/narrative. A sentence without a source is not lore."
license: MIT
compatibility: Claude Code project skill. The guard script needs Python 3. Narrative agents without Bash follow the same steps by reading PROJECT_TRUTH.md.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/lore-guard/scripts/guard.py)
  - Bash(python3 .claude/skills/lore-guard/scripts/guard.py *)
  - Bash(python tools/team.py *)
  - Bash(python3 tools/team.py *)
metadata:
  package: LORE_GUARD
owners: [narrative-director, writer, world-builder]
source: CCGS_Unreal_v2
---

# LORE_GUARD

Pakiet straży lore. Nie zawiera tekstu kanonu. Pilnuje, żeby agent go nie dopisał.

## Procedura

1. Przeczytaj `PROJECT_TRUTH.md` i `design/narrative/REMOVED.md`. Zatwierdzony tekst kanonu jest tylko tam. Uruchom `python tools/team.py truth check`, gdy masz Bash. Nie dopisuj zdania, którego w tych dwóch plikach nie ma.
2. Zanim zapiszesz plik lore albo cokolwiek w `design/narrative/`, uruchom `scripts/guard.py --path <plik> --source user` albo `--source <istniejący-plik>`. Bez źródła skrypt kończy się kodem 1 i plik zostaje niezapisany. Bez Basha zastosuj tę samą regułę ręcznie. Kryterium zdania: [references/guard.md](references/guard.md).
3. Propozycja (`gap propose`) nie jest lore i nie zamyka luki.
4. Agent C++ nie edytuje `design/narrative/`. Agent narracji też nie wymyśla frakcji, historii ani geografii.
5. Brakujący fakt zgłoś jako lukę do `narrative-director`. Dyrekcja wpisuje go do `PROJECT_TRUTH.md` dopiero ze źródłem.

## Czego ten pakiet nie robi

Nie pisze dialogu, imienia, historii ani opisu kanon. Nie zamyka `GAP-001`.
