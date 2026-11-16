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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Blueprint, Blueprint graph or the Blueprint/C++ boundary is edited.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`, jeśli masz Bash. Bez Basha przeczytaj plik i nie traktuj rozjazdu skrótu ...
3. Weź wzorzec z istniejących skilli `ue-blueprints` i `ue-bp-cpp-boundary`. Czytaj je, gdy układasz graf. Nie wymyślaj assetu.
4. Pokaż zmianę grafu i poczekaj na zgodę użytkownika, zanim zapiszesz `Content/Blueprints/`.
5. Zgodę na skrypt i kompilację sprawdź skryptem `scripts/consent.py`, gdy Bash jest dostępny. Bez Basha przeczytaj ...
6. Kod C++, którego graf potrzebuje, idzie do właściciela C++ (`ue5-cpp-programmer`). Nie dokładaj cichej klasy.
7. Brak opisu zachowania to luka, nie nowy węzeł.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER leave Blueprint compile errors or warnings; NEVER use nodes not in the active pin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the Blueprint compile report (tools/ue_bp_compile_report.py) and the in-editor test evidence.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Graphs compile with zero errors
- [ ] Heavy logic is in C++ where the boundary rules say so
- [ ] Blueprint references are soft where loading allows

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | No per-pin difference is recorded in this skill: NOT ASSESSED until checked. |
| 5.8.4 | Same: check before use. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: before using any engine identifier from this skill, run `python tools/ue_api_anchor_check.py --skill ue5-blueprint-specialist` against the active pin; a missing identifier MUST NOT be used.
- Docs for one pin do not prove the other: open the Epic page with `?application_version=` set to the active pin.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- No external source: the steps above are CCGS process rules; any engine fact added later MUST cite a versioned Epic doc URL.
<!-- skill-contract:end -->
