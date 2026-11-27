---
name: ue5-blueprint-specialist
description: "Repeatable Blueprint procedure (UE5_BLUEPRINT_SPECIALIST) plus Blueprint technique: classes, Event Graph, Cast, Interfaces, Dispatchers, BP/C++ boundary. Use when editing a Blueprint or graph. Replaces ue-blueprints."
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
owners: [ue-blueprint-specialist, gameplay-programmer]
aliases: [ue-blueprints]
source: CCGS_Unreal_v2
---

# UE5_BLUEPRINT_SPECIALIST

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Pakiet procedury dla grafów Blueprint. Nie tworzy zasobu, którego nie ma w projekcie.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Blueprints Visual Scripting" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.7)). 1 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| UE 5.8.4 | Epic page "Blueprints Visual Scripting" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.8)). 5.8: local variables can no longer reuse a member variable name (5.8 release notes; see references/blueprints-guide.md). 1 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Procedura

1. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`, jeśli masz Bash. Bez Basha przeczytaj plik i nie traktuj rozjazdu skrótu jako faktu.
2. Weź wzorzec z [references/blueprints-guide.md](references/blueprints-guide.md) i skilla `ue-bp-cpp-boundary`. Czytaj je, gdy układasz graf. Nie wymyślaj assetu.
3. Pokaż zmianę grafu i poczekaj na zgodę użytkownika, zanim zapiszesz `Content/Blueprints/`.
4. Zgodę na skrypt i kompilację sprawdź skryptem `scripts/consent.py`, gdy Bash jest dostępny. Bez Basha przeczytaj `Plugins/UnrealClaude/Source/UnrealClaude/Public/UnrealClaudeSettings.h` i potwierdź `bAutoApproveScripts = false`. Szczegóły: [references/consent.md](references/consent.md).
5. Kod C++, którego graf potrzebuje, idzie do właściciela C++ (`ue5-cpp-programmer`). Nie dokładaj cichej klasy.
6. Brak opisu zachowania to luka, nie nowy węzeł.

## Czego ten pakiet nie robi

Nie włącza auto-approve. Nie odkrywa `execute_script` ani `run_console_command`. Nie zmienia pinów (UE 5.7.4 i UE 5.8.4).

## Merged knowledge (2026-11-16)

`ue-blueprints` is merged into this package and remains an alias of `ue5-blueprint-specialist` (catalog `aliases`). For Blueprint technique (Blueprint Classes vs Level Blueprint, Event Graph, Cast, Interfaces, Event Dispatchers, event-driven patterns, compile and validation checks) read [references/blueprints-guide.md](references/blueprints-guide.md) and [references/communication.md](references/communication.md) (adapted from awesome-gamedev-agent-skills `unreal-blueprints`, Apache-2.0; notice in the file header and `docs/third-party-licenses/`). The procedure above still runs first.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Blueprint classes, graphs, interfaces or dispatchers are designed or edited.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`, jeśli masz Bash. Bez Basha przeczytaj plik i nie traktuj rozjazdu skrótu ...
3. Weź wzorzec z [references/blueprints-guide.md](references/blueprints-guide.md) i skilla `ue-bp-cpp-boundary`. Czytaj je, gdy układasz graf. Nie ...
4. Pokaż zmianę grafu i poczekaj na zgodę użytkownika, zanim zapiszesz `Content/Blueprints/`.
5. Zgodę na skrypt i kompilację sprawdź skryptem `scripts/consent.py`, gdy Bash jest dostępny. Bez Basha przeczytaj ...
6. Kod C++, którego graf potrzebuje, idzie do właściciela C++ (`ue5-cpp-programmer`). Nie dokładaj cichej klasy.
7. Brak opisu zachowania to luka, nie nowy węzeł.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER put heavy per-tick logic in Blueprint without measuring it.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets with zero Blueprint compile errors for the touched Blueprints and `UnrealEditor-Cmd <Project>.uproject -ExecCmds="Automation RunTests <Project>.Functional;Quit" -unattended -ReportExportPath=<dir>` with the report showing those tests passed for the behaviour.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Communication uses interfaces or dispatchers instead of hard casts where possible
- [ ] Graphs are readable and commented
- [ ] Tick usage is justified

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Blueprints Visual Scripting" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.7)). 1 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| 5.8.4 | Epic page "Blueprints Visual Scripting" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.8)). 5.8: local variables can no longer reuse a member variable name (5.8 release notes; see references/blueprints-guide.md). 1 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.8.4: 5.8: local variables can no longer reuse a member variable name (5.8 release notes; see references/blueprints-guide.md).
- 5.7.4: no 5.7.4-only pitfall was found in the pin check; anything described only for 5.8 is NOT available on 5.7.4.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine?application_version=5.8
<!-- skill-contract:end -->
