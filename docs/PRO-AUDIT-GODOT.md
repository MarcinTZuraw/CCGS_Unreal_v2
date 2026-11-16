# Audyt PRO (AAA-grade) — CCGS Godot 4.6

Data audytu: 2026-10-18. Metoda: przegląd repo (agenci, skille, reguły, hooki, testy) względem pełnego cyklu produkcji gier i dokumentacji Godot 4.6 / gdUnit4 (źródła w `docs/standards/*`). Porównanie ze „standardami studiów” oparte wyłącznie na zweryfikowanych źródłach oficjalnych; nie wymyślano progów liczbowych.

## Macierz cyklu A–Z
| Etap | Pokrycie (agenci → skille) | Status |
|---|---|---|
| Pre-produkcja (koncepcja, filary, prototyp, vertical slice) | creative-director, game-designer, prototyper → `/brainstorm`, `/prototype`, `/vertical-slice`, `/gate-check` | pełne (upstream) |
| Architektura i technologia | technical-director, lead-programmer, godot-specialist → `/setup-engine`, `/architecture-decision`, `/create-control-manifest` | pełne |
| Produkcja | producer, programiści, `godot-*` → `/sprint-plan`, `/dev-story`, `/story-done`, `/code-review` | pełne |
| Art/audio/UX | art-director, technical-artist, godot-asset-pipeline-specialist → `/asset-spec`, `/asset-audit`, `/ux-design` | pełne; **luka kierowania braków zamknięta** (`missing-data-routing.md`) |
| QA | qa-lead, qa-tester → `/qa-plan`, `/smoke-check`, `/regression-suite`, `/soak-test`, `/test-flakiness`, `/test-evidence-review` | pełne |
| Wydajność | performance-analyst, godot-performance-specialist → `/perf-profile` | **luka: brak jednolitego standardu budżetów — zamknięta** (`performance-budgets.md`) |
| Build / CI / eksport | devops-engineer, godot-build-export-engineer → `/test-setup`, `gd-export-pipeline` | **luka: brak gotowego workflow CI — zamknięta (szablon `ci.yml`, niezweryfikowany w działaniu)** |
| Bezpieczeństwo i licencje | security-engineer → `/security-audit`, hook `guard-paths`, `/safe-delete` | **luka: brak rejestru i kontroli licencji dodatków — zamknięta** (`third_party_check.py` + test) |
| Release | release-manager → `/release-checklist`, `/launch-checklist`, `/hotfix`, `/patch-notes`, `/day-one-patch` | pełne |
| Live-ops | live-ops-designer, community-manager, analytics-engineer → `/team-live-ops`, `post-mortem` | pełne (skille upstream); brak zewnętrznego wzorca do porównania |
| Zarządzanie / bramki | producer + 3 dyrektorzy → `/gate-check` (7 bramek; budżety wg `performance.*`, `performance.enforce`) | pełne |
| Dokumentacja i onboarding | `/onboard`, `/start`, `docs/` | **luka: brak jednego przewodnika onboardingowego — zamknięta** (`onboarding.md`) |
| Definicje „done” | rozproszone po skillach | **luka: brak zestawienia — zamknięta** (`definition-of-done.md`) |
| Pamięć dnia, blokady, nadzór | `/day-start`, `/day-end`, `/lock-status`, `/peer-review`; SPEC v1.1; `team.py validate` | pełne, testowane (współbieżność 30 procesów) |

## Luki znalezione i zamknięte w tym audycie
1. Brak standardu budżetów (CPU/GPU/pamięć/rozmiar buildu/ładowanie) → `docs/standards/performance-budgets.md` (mapowanie na `project.yaml` i monitory `Performance` zweryfikowane w docs Godot).
2. Brak szablonu CI → `.github/workflows/ci.yml` + `docs/standards/ci-cd.md`.
3. Brak kontroli licencji zależności → `docs/THIRD_PARTY_INVENTORY.md`, `tools/third_party_check.py`, `tests/security/test_third_party_check.py`, krok w CI.
4. Brak zestawionych definicji „done” → `docs/standards/definition-of-done.md`.
5. Brak kierowania braków danych (w tym kroków Blender → glTF → Godot) → `docs/standards/missing-data-routing.md`.
6. Brak przewodnika onboardingu → `docs/standards/onboarding.md`.
7. Brak reguły skracającej powyższe dla agentów → `.claude/rules/pro-standards.md`; własność `docs/standards/` przypisana `technical-director` w `hierarchy.json`.

## Otwarte / niesprawdzone
- `ci.yml` nie został uruchomiony na GitHub Actions; akcje przypięte do SHA (zweryfikowane `git ls-remote`).
- Brak projektu Godot w repo → nie uruchamiano gdUnit4 ani eksportu; budżety nie mają wartości (ustawia użytkownik w `/setup-engine`).
- Rejestr narzędzi do zasobów: wdrożony format v1.2 (`production/toolchain.json`, `tools/toolchain.py`, `.claude/rules/toolchain-protocol.md`; robocza reguła `asset-tools.md` usunięta i scalona). Skille `/toolchain-*` nie były uruchamiane w żywej sesji.
- Porównanie ze „standardami studiów” ograniczone do dokumentacji oficjalnej Godot/gdUnit4 i struktury skilli upstream; nie przeprowadzono audytu zgodności z zewnętrznym certyfikatem (np. platformowe TRC/XR).
- Skille i agenci nie byli uruchamiani w żywej sesji Claude Code (testowano pliki, hooki i narzędzia).
- Nie wykonano przeglądu prawnego licencji.
