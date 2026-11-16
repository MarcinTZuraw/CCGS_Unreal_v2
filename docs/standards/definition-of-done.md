# Definicje „done” (Godot) — standard PRO

Skondensowane z istniejących skilli (źródło prawdy w nawiasach); niczego nie dodaje poza spójnym zestawieniem. „Done” bez dowodu to nie „done”: dowód = plik, wynik testu lub zrzut, wskazany ścieżką.

| Poziom | Gotowe, gdy | Źródło / dowód |
|---|---|---|
| **Story** | kryteria akceptacji spełnione i zweryfikowane; testy (unit/integration) zielone; `/code-review` bez blockerów; typy statyczne w GDScript; brak ostrzeżeń parsera; dowód w `production/qa/evidence/`; zasoby przeszły `/asset-audit`; blokady zwolnione; wpis `done` w dzienniku | `/story-done`, `/story-readiness`, `.claude/docs/templates/test-evidence.md`, `gd-code-review`, `gd-testing` |
| **Epic** | wszystkie story w stanie done; ścieżka krytyczna działa w buildzie eksportowym; testy regresji; brak otwartych Blocker/Major bugów epiku | `/create-epics`, `/regression-suite`, `/bug-triage` |
| **Sprint** | cel sprintu osiągnięty; retrospektywa; backlog zaktualizowany; ryzyka w rejestrze | `/sprint-plan`, `/retrospective`, `/sprint-status` |
| **Milestone** | `/milestone-review` bez blockerów; `/smoke-check` PASS na buildzie eksportowym; budżety wydajności spełnione (`docs/standards/performance-budgets.md`) | `/milestone-review`, `/smoke-check`, `/perf-profile` |
| **Bramka fazy** | `/gate-check` = PASS dla danej bramki (Concept → Systems → Technical → Pre-Production → Production → Polish → Release); NOT ASSESSED nie jest PASS | `/gate-check`, `.claude/docs/director-gates.md` |
| **Release** | `/release-checklist` i `/launch-checklist` wypełnione; build z szablonów eksportu zgodnych z przypiętą wersją Godot; testy w CI zielone (`docs/standards/ci-cd.md`); atrybucje licencji kompletne (`docs/standards/third-party-and-licenses.md`); plan rollbacku i hotfixu; patch notes | `/release-checklist`, `/launch-checklist`, `/hotfix`, `/patch-notes` |
| **Live-ops** | kalendarz sezonu/eventu, telemetria i alarmy, plan komunikacji i rollbacku, ocena ekonomii; post-mortem po evencie | `/team-live-ops`, `live-ops-designer`, `analytics-engineer`, `community-manager`, `.claude/docs/templates/post-mortem.md` |
| **Zasób (asset)** | źródło i licencja znane; konwencje nazw; import zweryfikowany w Godot; budżet (trójkąty, tekstury, rozmiar) w normie; wpis proweniencji | `/asset-spec`, `/asset-audit`, `.claude/rules/toolchain-protocol.md` |
| **Dokument projektowy (GDD)** | wymagane sekcje obecne; `/design-review` bez blockerów; zgodność z pillarami; wpisany w `systems-index` | `/design-system`, `/design-review`, `/review-all-gdds` |

Brak danych potrzebnych do oceny → `NOT ASSESSED` + luka (`/gap-fill`), nigdy domyślne „OK”.
