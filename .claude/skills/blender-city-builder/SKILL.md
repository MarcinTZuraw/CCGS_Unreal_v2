---
name: blender-city-builder
description: "Repeatable Blender 5.2 city and map procedure (BLENDER_CITY_BUILDER). Use when building or changing a city, map, or location through the official Blender MCP. Do not invent a sector list."
license: MIT
compatibility: Claude Code project skill. The scope script needs Python 3. Without Bash, read departments.json and PROJECT_TRUTH.md directly.
user-invocable: true
allowed-tools:
  - Read
  - Glob
  - Grep
  - Bash(python3 .claude/skills/blender-city-builder/scripts/scope.py)
  - Bash(python3 .claude/skills/blender-city-builder/scripts/scope.py *)
  - Bash(python tools/toolchain.py *)
  - Bash(python3 tools/toolchain.py *)
  - Bash(python tools/team.py *)
  - Bash(python3 tools/team.py *)
  - Bash(python tools/locks.py *)
  - Bash(python3 tools/locks.py *)
metadata:
  package: BLENDER_CITY_BUILDER
owners: [art-director, level-designer, technical-artist]
source: CCGS_Unreal_v2
---

# BLENDER_CITY_BUILDER

Pakiet procedury dla mapy i miasta w Blenderze. Dział świata ma ten zakres. Pakiet nie zatwierdza listy sektorów ani meshy.

## Procedura

1. Przeczytaj `PROJECT_TRUTH.md`. Uruchom `python tools/team.py truth check`, gdy masz Bash.
2. Uruchom `scripts/scope.py`. Wypisuje misję działu świata. Flaga `--list-sectors` kończy się odmową. Bez Basha przeczytaj misję `world` w `production/team/departments.json` i [references/scope.md](references/scope.md).
3. Osiem sektorów jest zakresem działu. Nie jest listą zatwierdzonych sektorów. Nie nadawaj nazw sektorom, meshom ani układowi miasta, jeśli nie ma ich w istniejącym pliku źródłowym.
4. Program modelowania to Blender 5.2. OpenRouter nie wchodzi w skład zestawu: obraz i concept art też powstają w tym Blenderze, nie w chmurze. Blender 4.10 i Blender 5.1 nie są tym programem i nie dostają dodatku. Most to oficjalny serwer Blender Lab w `third_party/blender_mcp`. Gniazdo dodatku to `localhost:9876`. Uruchom `python tools/toolchain.py require --agent ME --category modeling`. Kod 3 oznacza, że Blender nie jest gotowy: nie twórz meshu. Opis podpięcia: [docs/BLENDER-MCP.md](../../../docs/BLENDER-MCP.md) — czytaj go, gdy kod nie jest 0.
5. Sprawdź też `python tools/toolchain.py report`. Gdy wpis nie jest `ready`, zapisz lukę i napisz do `producer`. Nie udawaj, że mesh istnieje.
6. Zablokuj plik przed edycją.
7. Brakujący fakt mapy: `gap propose`. Propozycja nie zamyka luki.

Serwer MCP wykonuje kod Pythona w otwartym Blenderze. Fundacja Blendera pisze, że ten serwer nie ma osłony przed skasowaniem danych. Nie wysyłaj kodu poza bieżący plik blend i nie traktuj zamkniętego Blendera jako połączenia.

## Czego ten pakiet nie robi

Nie generuje listy ośmiu sektorów. Nie wymyśla geometrii, tekstur ani planu miasta.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a city, district, map or location is built or changed through the Blender 5.2 pipeline.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Przeczytaj `PROJECT_TRUTH.md`. Uruchom `python tools/team.py truth check`, gdy masz Bash.
3. Uruchom `scripts/scope.py`. Wypisuje misję działu świata. Flaga `--list-sectors` kończy się odmową. Bez Basha przeczytaj misję `world` w ...
4. Osiem sektorów jest zakresem działu. Nie jest listą zatwierdzonych sektorów. Nie nadawaj nazw sektorom, meshom ani układowi miasta, jeśli nie ma ich ...
5. Program modelowania to Blender 5.2. OpenRouter nie wchodzi w skład zestawu: obraz i concept art też powstają w tym Blenderze, nie w chmurze. Blender ...
6. Sprawdź też `python tools/toolchain.py report`. Gdy wpis nie jest `ready`, zapisz lukę i napisz do `producer`. Nie udawaj, że mesh istnieje.
7. Zablokuj plik przed edycją.
8. Brakujący fakt mapy: `gap propose`. Propozycja nie zamyka luki.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER commit generated meshes without provenance and licence tags; NEVER edit outside the owned Blender paths.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the Blender build log, the exported files with provenance records, and the district generator test output.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Generated geometry stays inside the agreed polycount and draw-call budget
- [ ] Every imported or generated asset has a licence tag (asset-licence-rules)
- [ ] Exported scale, axes and pivots match the UE import settings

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
