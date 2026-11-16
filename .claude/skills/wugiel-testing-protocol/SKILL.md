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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when WuGieL walks a scenario, files a defect or delivers test results.

### 2. Mandatory steps (in order)

1. Read the inputs this skill names (project files, GDDs, sprint or team files) from disk; anything missing is logged with `python tools/ask.py` or `/gap-fill`, never guessed.
2. Tę procedurę wykonuje `wugiel`. Inny agent przekazuje scenariusz do `wugiel` i nie składa raportu w jego imieniu.
3. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`. Niezgodny skrót nie jest stanem, względem którego wolno oceniać ...
4. Przejdź tylko podany scenariusz. Brakujący krok to luka, nie domysł.
5. Zbierz dokładnie cztery propozycje naprawy. Uruchom `scripts/proposals.py` ze scenariuszem, defektem i czterema `--proposal`. Inna liczba kończy się ...
6. Gdy cztery propozycje są obserwacjami, dodaj `--write`. Skrypt zapisuje `production/wugiel/WG-NNNN`. Odbiorcy to `creative-director`, ...
7. Nie edytuj `Source/`, `src/`, `Content/`, `design/`, `Config/`, `docs/architecture/` ani `PROJECT_TRUTH.md`.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER approve project truth; NEVER fix the defect yourself.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the scenario log, defect files and the exact expected-vs-actual evidence.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Each step of the scenario is logged
- [ ] Defects cite approved truth
- [ ] Evidence is reproducible

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Engine-agnostic process; applies unchanged. |
| 5.8.4 | Engine-agnostic process; applies unchanged. |

### 7. Common mistakes / API pitfalls per pin

- Both pins: this process does not call engine APIs; when its output names an Unreal feature, take its status from that feature skill's section 6, never from memory.
- Mixing evidence from a 5.7.4 build and a 5.8.4 build in one report is a mistake: record the pin on every evidence item.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- No external source: the steps above are CCGS process rules; any engine fact added later MUST cite a versioned Epic doc URL.
<!-- skill-contract:end -->
