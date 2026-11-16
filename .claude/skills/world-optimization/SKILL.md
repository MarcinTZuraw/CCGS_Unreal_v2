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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a level, city, world or frame must be profiled and optimised.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Przeczytaj `PROJECT_TRUTH.md` i uruchom `python tools/team.py truth check`.
3. Budżet albo czas klatki podaj tylko z istniejącego pliku pomiaru. Uruchom `scripts/budget.py --source <plik>`. Brak źródła: przerwij i poproś o ...
4. Rekomendację oddaj właścicielowi kodu albo świata. Nie edytuj cudzego `Source/`, `Content/` ani mapy.
5. Metodę pomiaru bierz z skilli `disc-performance-optimization` i `perf-profile`, gdy naprawdę profilujesz.
6. Komendy statystyk w edytorze idą przez UnrealClaude i nadal pytają użytkownika o zgodę.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER optimise without a before capture in the same camera path.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: before/after captures (stat unit, Insights) on the same path and the change list.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] The camera path or benchmark is reproducible
- [ ] Draw calls, Nanite, Lumen and streaming costs are measured
- [ ] Gains are measured on target hardware

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Applies when `engine.version` is 5.7: every build, log, test run or capture MUST come from the 5.7.4 install. |
| 5.8.4 | Applies when `engine.version` is 5.8: every build, log, test run or capture MUST come from the 5.8.4 install. |

### 7. Common mistakes / API pitfalls per pin

- Both pins: this process does not call engine APIs; when its output names an Unreal feature, take its status from that feature skill's section 6, never from memory.
- Mixing evidence from a 5.7.4 build and a 5.8.4 build in one report is a mistake: record the pin on every evidence item.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- No external source: the steps above are CCGS process rules; any engine fact added later MUST cite a versioned Epic doc URL.
<!-- skill-contract:end -->
