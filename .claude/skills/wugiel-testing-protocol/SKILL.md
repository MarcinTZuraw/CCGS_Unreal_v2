---
name: wugiel-testing-protocol
description: "Repeatable WuGieL test protocol (WU GIEL_TESTING_PROTOCOL, WUGIEL_TESTING_PROTOCOL). Use when WuGieL walks a scenario, files a defect, or sends four repair proposals to the directorate."
license: MIT
compatibility: Claude Code project skill. The proposal script needs Python 3. Recording uses tools/team.py.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/wugiel-testing-protocol/scripts/proposals.py)
  - Bash(python3 .claude/skills/wugiel-testing-protocol/scripts/proposals.py *)
  - Bash(python tools/team.py *)
  - Bash(python3 tools/team.py *)
metadata:
  package: WU_GIEL_TESTING_PROTOCOL
owners: [wugiel]
source: CCGS_Unreal_v2
---

# WU GIEL_TESTING_PROTOCOL

Pakiet procedury niezależnego testu. Wynik idzie do dyrekcji. Propozycja naprawy nie jest łatą.

## Procedura

1. Tę procedurę wykonuje `wugiel`. Inny agent przekazuje scenariusz do `wugiel` i nie składa raportu w jego imieniu.
2. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`. Niezgodny skrót nie jest stanem, względem którego wolno oceniać scenariusz.
3. Przejdź tylko podany scenariusz. Brakujący krok to luka, nie domysł.
4. Zbierz dokładnie cztery propozycje naprawy. Uruchom `scripts/proposals.py` ze scenariuszem, defektem i czterema `--proposal`. Inna liczba kończy się kodem 1. Format adresatów: [references/report.md](references/report.md).
5. Gdy cztery propozycje są obserwacjami, dodaj `--write`. Skrypt zapisuje `production/wugiel/WG-NNNN`. Odbiorcy to `creative-director`, `technical-director` i `producer`.
6. Nie edytuj `Source/`, `src/`, `Content/`, `design/`, `Config/`, `docs/architecture/` ani `PROJECT_TRUTH.md`.

## Czego ten pakiet nie robi

Nie wysyła raportu do programistów ani do `qa-lead`. Nie zamienia propozycji w fakt. Nie wymyśla sektorów, craftingu, lore, Blueprintów, C++, meshy ani pinu.
