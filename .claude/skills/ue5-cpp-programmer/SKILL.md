---
name: ue5-cpp-programmer
description: "Repeatable Unreal C++ procedure (UE5_CPP_PROGRAMMER) plus C++ technique: UCLASS/UPROPERTY, Gameplay Framework, GC-safe pointers, Build.cs, builds, automation tests. Use when writing, reviewing or compiling UE C++. Replaces ue-cpp-gameplay."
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
aliases: [ue-cpp-gameplay]
source: CCGS_Unreal_v2
---

# UE5_CPP_PROGRAMMER

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Pakiet procedury. Ładuje się przy pracy w C++. Nie jest nową mechaniką i nie zmienia pinu silnika.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Programming with C++" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.7)). Toolchain VS 2022 v17.14+ (MSVC 14.44). 27 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` (example/project names or absent on this pin) - never use them as engine API here. |
| UE 5.8.4 | Epic page "Programming with C++" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.8)). Toolchain per 5.8 release notes: VS 2026 / MSVC 14.50 recommended, minimum MSVC 14.38. 27 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); not found there: `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` (example/project names or absent on this pin) - never use them as engine API here. |

## Procedura

1. Uruchom `scripts/pin.py`. Zatwierdzone piny to Unreal Engine 5.7.4 i Unreal Engine 5.8.4, a `project.yaml` wybiera jedną linię ("5.7" albo "5.8"). Inny wynik: przerwij. UE 5.7.4 i `EngineVersion` 5.7.0 we wtyczce UnrealClaude to otwarte luki, nie pin.
2. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`. Niezgodny skrót oznacza, że plik nie jest zatwierdzonym stanem.
3. Przeczytaj dokument, który już opisuje to zachowanie. Brak opisu to luka (`python tools/team.py gap add` albo `gap propose`), nie nowa klasa.
4. Zablokuj plik przed edycją: `python tools/locks.py acquire`.
5. Nie edytuj `design/narrative/`. Taki zapis jest odmową. Lukę dostaje `narrative-director`. Szczegóły: [references/boundary.md](references/boundary.md), dopiero gdy zapis ma ruszyć dokument albo fabułę.
6. Konwencje nazw i modułów bierz z istniejących skilli `ue-cpp-conventions` i [references/cpp-gameplay-guide.md](references/cpp-gameplay-guide.md). Nie wymyślaj typu, którego nie ma w źródle.
7. Kompilacja przez UnrealClaude czeka na zgodę użytkownika. Auto-approve zostaje wyłączone.
8. Pokaż diff i poczekaj na zgodę, zanim zapiszesz `Source/` albo `src/`.

## Czego ten pakiet nie robi

Nie tworzy plików gry, meshy, animacji ani pinu. Nie zamyka luki bez `--source`.

## Merged knowledge (2026-11-16)

`ue-cpp-gameplay` is merged into this package and remains an alias of `ue5-cpp-programmer` (catalog `aliases`). For UE C++ technique (UCLASS/UPROPERTY reflection, Gameplay Framework, GC-safe pointers, Build.cs, command-line builds, Live Coding, C++ automation tests) read [references/cpp-gameplay-guide.md](references/cpp-gameplay-guide.md) and [references/components-and-gc.md](references/components-and-gc.md) (adapted from awesome-gamedev-agent-skills `unreal-cpp-gameplay`, Apache-2.0; notice in the file header and `docs/third-party-licenses/`). The procedure above still runs first.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UE C++ gameplay code (reflection, framework classes, GC-safe pointers, Build.cs) is written.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Uruchom `scripts/pin.py`. Zatwierdzone piny to Unreal Engine 5.7.4 i Unreal Engine 5.8.4, a `project.yaml` wybiera jedną linię ("5.7" albo "5.8"). ...
3. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`. Niezgodny skrót oznacza, że plik nie jest zatwierdzonym stanem.
4. Przeczytaj dokument, który już opisuje to zachowanie. Brak opisu to luka (`python tools/team.py gap add` albo `gap propose`), nie nowa klasa.
5. Zablokuj plik przed edycją: `python tools/locks.py acquire`.
6. Nie edytuj `design/narrative/`. Taki zapis jest odmową. Lukę dostaje `narrative-director`. Szczegóły: ...
7. Konwencje nazw i modułów bierz z istniejących skilli `ue-cpp-conventions` i [references/cpp-gameplay-guide.md](references/cpp-gameplay-guide.md). Nie ...
8. Kompilacja przez UnrealClaude czeka na zgodę użytkownika. Auto-approve zostaje wyłączone.
9. Pokaż diff i poczekaj na zgodę, zanim zapiszesz `Source/` albo `src/`.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER hold raw UObject pointers without UPROPERTY or TObjectPtr.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT log of `Build.bat <Target> Win64 Development -Project=<Project>.uproject` ending with exit code 0 and `UnrealEditor-Cmd <Project>.uproject -ExecCmds="Automation RunTests <Project>;Quit" -unattended -ReportExportPath=<dir>` with the report showing those tests passed for the changed gameplay code.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Framework classes are used for their role (GameMode, PlayerController, Pawn)
- [ ] GC safety is respected
- [ ] Build.cs dependencies are minimal

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Programming with C++" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.7)). Toolchain VS 2022 v17.14+ (MSVC 14.44). 27 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` (example/project names or absent on this pin) - never use them as engine API here. |
| 5.8.4 | Epic page "Programming with C++" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.8)). Toolchain per 5.8 release notes: VS 2026 / MSVC 14.50 recommended, minimum MSVC 14.38. 27 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); not found there: `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` (example/project names or absent on this pin) - never use them as engine API here. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: NEVER call `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` as engine API on this pin (not in the 5.7.4 tree; example or project names, or missing).
- 5.8.4: NEVER call `ACharacterBase`, `APickup`, `FScoreAddsTest`, `FScoreBoard`, `FWeaponStats` as engine API on this pin (not in the 5.8.4 tree; example or project names, or missing).

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine?application_version=5.8
<!-- skill-contract:end -->
