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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Unreal C++ is written, reviewed or compiled for gameplay, actors or engine code.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Uruchom `scripts/pin.py`. Zatwierdzone piny to Unreal Engine 5.7.4 i Unreal Engine 5.8.4, a `project.yaml` wybiera jedną linię ("5.7" albo "5.8"). ...
3. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`. Niezgodny skrót oznacza, że plik nie jest zatwierdzonym stanem.
4. Przeczytaj dokument, który już opisuje to zachowanie. Brak opisu to luka (`python tools/team.py gap add` albo `gap propose`), nie nowa klasa.
5. Zablokuj plik przed edycją: `python tools/locks.py acquire`.
6. Nie edytuj `design/narrative/`. Taki zapis jest odmową. Lukę dostaje `narrative-director`. Szczegóły: ...
7. Konwencje nazw i modułów bierz z istniejących skilli `ue-cpp-conventions` i `ue-cpp-gameplay`. Nie wymyślaj typu, którego nie ma w źródle.
8. Kompilacja przez UnrealClaude czeka na zgodę użytkownika. Auto-approve zostaje wyłączone.
9. Pokaż diff i poczekaj na zgodę, zanim zapiszesz `Source/` albo `src/`.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call an API not present in the active pin's engine source; NEVER skip compiling.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT build log with exit code 0 on the active pin and automation test results.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] UObject pointers are UPROPERTY or TObjectPtr
- [ ] No blocking work on the game thread
- [ ] Code follows the coding standard

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | No per-pin difference is recorded in this skill: NOT ASSESSED until checked. |
| 5.8.4 | Same: check before use. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: before using any engine identifier from this skill, run `python tools/ue_api_anchor_check.py --skill ue5-cpp-programmer` against the active pin; a missing identifier MUST NOT be used.
- Docs for one pin do not prove the other: open the Epic page with `?application_version=` set to the active pin.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- No external source: the steps above are CCGS process rules; any engine fact added later MUST cite a versioned Epic doc URL.
<!-- skill-contract:end -->
