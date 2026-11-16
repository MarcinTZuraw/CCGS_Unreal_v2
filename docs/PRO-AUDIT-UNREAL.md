# Audyt PRO — CCGS_Unreal_v2 (UE 5.7)

Data: 2026-10-18. Zakres: kompletność cyklu produkcji, dokumentacja, testy, hooki, bezpieczeństwo, błędy, instalacja, wersjonowanie, licencje.
Dokument nie twierdzi „zero błędów”: wymienia, co sprawdzono, co znaleziono i co pozostaje niepotwierdzone.

## 1. Macierz cyklu produkcji (pomysł → wydanie → live-ops)

| Faza | Agenci (rola) | Skille | Standard |
|---|---|---|---|
| Pomysł / koncept | creative-director, game-designer | brainstorm, design-system, map-systems | — |
| Pre-produkcja | producer, technical-director | setup-engine, architecture-decision, toolchain-setup | missing-data-routing |
| Produkcja | programiści, art-director, technical-artist, sound-designer, level-designer, ue-* specjaliści | dev-story, story-done, ue-plugin-dev, ue-build-package, toolchain-check | performance-budgets, definition-of-done |
| QA / wydajność | qa-lead, qa-tester, performance-analyst | smoke-check, qa-plan, ue-automation-tests, test-flakiness, soak-test, perf-profile | performance-budgets (Insights), ci-cd |
| Wydanie | release-manager, devops-engineer | gate-check, release-checklist, launch-checklist, team-release, day-one-patch, ue-build-package | ci-cd (UAT/BuildGraph), third-party-and-licenses |
| Live-ops | live-ops-designer, community-manager, analytics-engineer | team-live-ops, patch-notes, hotfix | definition-of-done |

Luka znana: brak osobnego agenta animatora — animację obejmuje technical-artist (kategoria `animation` w toolchain).

## 2. Błędy znalezione w audycie i naprawione

| # | Źródło | Błąd | Poprawka | Test regresyjny |
|---|---|---|---|---|
| 1 | Dokumentacja Claude Code (permissions) + przegląd `settings.json` | Brak reguł `Bash(python|py tools/toolchain.py *)` w `permissions.allow` — skille toolchain pytałyby o zgodę przy każdym wywołaniu | Dodano 2 reguły | `Frontmatter.test_skill_allowed_tools_scripts_exist_and_permitted` |
| 2 | Wymóg samodzielności programu | `ue-build-package/SKILL.md` zawierał zdanie o konkretnej literze dysku (odwołanie do środowiska autora) | Zastąpiono: „Never write to a drive or folder the user has not named.” | `Hygiene.test_no_personal_paths_projects_or_drives` |
| 3 | Własny audyt `patch.py` | Wcześniejsze łatki nie były idempotentne (zdublowane bloki w `team.py`, hooku, skillach) | Zdeduplikowano; hook drukuje linię toolchain raz | `test_toolchain` (hook), `Hygiene.test_team_start_hook_is_fast_and_fail_open` |
| 4 | Dokumentacja Claude Code (permissions, wildcard) | `Bash(bash .claude/scripts/story-status.sh*)` w skillach `help`, `sprint-status` bez spacji przed `*` | Forma ze spacja | `PermissionRuleSyntax.*` |
| 5 | GitHub Actions security hardening | Akcje po ruchomych tagach (`@v4`, `@v5`), checkout zapisywal token, `vars` w tresci skryptu | Pelne SHA + komentarz wersji, `persist-credentials: false`, `env:` | `CiWorkflowHardening.*` |
| 6 | PowerShell 5.1 (kodowanie) | 3 zaparkowane `.ps1` z nie-ASCII bez BOM | BOM UTF-8 | `PowerShellScripts.*` |
| 7 | Przeglad hookow | `lock-guard.sh`/`team-start.sh` nie sprawdzaly wersji Pythona; `$(find)` w `project-coherence.sh` i `for ... in $(grep)` w `validate-commit.sh` | Wersja >= 3.8; `-print0`/`read -r` | `BashQuoting.*` |
| 8 | Linki do dokumentacji | Stara domena `docs.unrealengine.com/5.7/...` oraz linki bez `application_version` | `?application_version=5.7` | `DocLinks.*` |

Dodatkowe sprawdzenia bez bledu: wartosci `project.yaml` z CRLF czytane poprawnie (`get_yaml_key`), hooki w sciezce ze spacjami i polskimi znakami dzialaja (`detect-gaps`, `pre-compact`, `session-*`, `validate-assets`).

## 3. Co sprawdzono i nie wykazało błędu (nie jest to dowód braku błędów)

- Frontmatter 100 skilli i 39 agentów względem dokumentacji Claude Code (pola, `name` = katalog, brak `:` w nazwie agenta).
- `catalog.yaml` zgodny z dyskiem (skille, agenci, ścieżki spec).
- Wszystkie JSON-y (parsowanie), wszystkie `.py` (`py_compile`), wszystkie `.sh` (`bash -n`), 9 plików YAML (PyYAML).
- Kodowanie UTF-8 bez BOM, brak mojibake; LF w `.sh` i `.claude/**/*.md` (zgodnie z `.gitattributes`).
- Linki wewnętrzne w `docs/` i głównych README; ścieżki repo wspomniane w dokumentach standardów istnieją.
- Brak sekretów (wzorce kluczy), brak osobistych ścieżek/dysków/nazw projektów.
- Hooki: typy zdarzeń, matchery `Bash|PowerShell`, limity czasu, exit 2 blokuje; `additionalContext` z PreToolUse jest wspierane.
- Wydajność hooka startu: jedno wywołanie `team.py brief` + jedno `toolchain.py brief` (ok. 100 ms dodatkowo; możliwa optymalizacja: scalić).

## 4. Testy (stan końcowy)

test_locks 22, test_team 36 (1 pominięty), test_toolchain 33, test_third_party_check 6, test_repo_integrity 33 = 130 testów, wszystkie OK. Walidatory: `team.py validate`, `toolchain.py validate`, `third_party_check.py` - 0 błędów.
`team.py validate` 0/0, `toolchain.py validate` 0/0, `third_party_check.py` OK.

## 5. Niepotwierdzone / otwarte

- Brak uruchomienia w żywej sesji Claude Code (hooki i skille sprawdzone statycznie i skryptowo).
- `.github/workflows/ci.yml` nie był uruchomiony na GitHubie (składnia YAML poprawna; `actionlint` niedostępny).
- `shellcheck` niedostępny — sprawdzono tylko `bash -n`.
- Komendy UE `stat ...` i flagi `-ExecCmds="Automation RunTests"` nie zostały zweryfikowane w zainstalowanym silniku; UAT BuildGraph, UnrealInsights i Gauntlet istnieją lokalnie.
- Zgodność licencji to inwentaryzacja techniczna, nie przegląd prawny.
- Znane issues upstream (Donchitos #128, #131, #133) — zamknięte lub dotyczące wersji upstream; nie odtwarzano ich lokalnie.
- Rejestr `toolchain` wymusza producenta kooperacyjnie (zmienna `CCGS_AGENT`), nie kryptograficznie.
- Slugi stron dev.epicgames.com (UE 5.7): 21 z 49 uzytych w docs/engine-reference nie zwraca strony docelowej, tylko korzen dokumentacji (np. `upgrading-projects-to-newer-versions-of-unreal-engine`, `ai-in-unreal-engine`, `rpcs-in-unreal-engine`, `animation-in-unreal-engine`, `deprecated-and-removed-features`, `commonui-*`, `pcg-quick-start-in-unreal-engine`, `umg-ui-designer-for-unreal-engine`, `geometry-scripting-in-unreal-engine`, `openxr-in-unreal-engine`...). Wymagaja recznej weryfikacji (slug prawdopodobnie inny na 5.7).
- Nowsze wersje akcji istnieja (checkout v6/v7, setup-python v6); przypieto wersje glowne dotychczas uzywane (v4, v5) - decyzja o podbiciu nalezy do uzytkownika.
- Reguly `deny` bez spacji przed `*` zostawione celowo (szersze dopasowanie = bezpieczniej). Hook `validate-commit.sh` nadal dzieli sciezki `assets/...` po bialych znakach w surowym tekscie komendy (sciezka ze spacja w komendzie moze byc sprawdzona czesciowo).
- Format v1.2 (hierarchy.json, toolchain.json) nie zmieniony - spec bez zmian.
