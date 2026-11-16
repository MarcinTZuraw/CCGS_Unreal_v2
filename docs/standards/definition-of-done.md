# Definicje „done” (Unreal Engine 5.7 / 5.8) — standard PRO

Skondensowane z istniejących skilli (źródło prawdy w nawiasach); niczego nie dodaje poza spójnym zestawieniem. „Done” bez dowodu to nie „done”: dowód = plik, wynik testu lub zrzut, wskazany ścieżką. Ten sam standard obowiązuje wariant Godot.

| Poziom | Gotowe, gdy | Źródło / dowód |
|---|---|---|
| **Story** | kryteria akceptacji spełnione i zweryfikowane; testy Automation/CQTest zielone; `/code-review` bez blockerów; konwencje C++/Blueprint (`/ue-cpp-conventions`, `/ue-bp-cpp-boundary`); brak ostrzeżeń kompilatora; dowód w `production/qa/evidence/`; zasoby przeszły `/asset-audit`; blokady plików i VCS zwolnione (`.uasset/.umap` — `/ue-source-control`); toolchain dla zasobów w historii (`toolchain.py require` = 0); wpis `done` w dzienniku | `/story-done`, `/story-readiness`, `/ue-automation-tests`, `.claude/docs/templates/test-evidence.md` |
| **Epic** | wszystkie story w stanie done; ścieżka krytyczna działa w spakowanym buildzie; testy regresji; brak otwartych Blocker/Major bugów epiku | `/create-epics`, `/regression-suite`, `/bug-triage` |
| **Sprint** | cel sprintu osiągnięty; retrospektywa; backlog zaktualizowany; ryzyka w rejestrze | `/sprint-plan`, `/retrospective`, `/sprint-status` |
| **Milestone** | `/milestone-review` bez blockerów; `/smoke-check` PASS na spakowanym buildzie; budżety wydajności spełnione (`docs/standards/performance-budgets.md`) | `/milestone-review`, `/smoke-check`, `/perf-profile`, `/ue-insights-profile` |
| **Bramka fazy** | `/gate-check` = PASS dla danej bramki; NOT ASSESSED nie jest PASS | `/gate-check`, `.claude/docs/director-gates.md` |
| **Release** | `/release-checklist` i `/launch-checklist` wypełnione; build z `/ue-build-package` (Shipping) na przypiętej wersji UE; CI zielone (`docs/standards/ci-cd.md`); atrybucje licencji kompletne (`docs/standards/third-party-and-licenses.md`); plan rollbacku i hotfixu; patch notes | `/release-checklist`, `/launch-checklist`, `/hotfix`, `/patch-notes` |
| **Live-ops** | kalendarz sezonu/eventu, telemetria i alarmy, plan komunikacji i rollbacku, ocena ekonomii; post-mortem po evencie | `/team-live-ops`, `live-ops-designer`, `analytics-engineer`, `community-manager` |
| **Zasób (asset)** | program do jego tworzenia podpięty i zalogowany (`production/toolchain.json`); źródło i licencja znane; konwencje nazw; import zweryfikowany w UE; budżet (trójkąty, tekstury, Nanite/Lumen, Niagara) w normie; wpis proweniencji | `/asset-spec`, `/asset-audit`, `/ue-asset-pipeline`, `.claude/rules/toolchain-protocol.md` |
| **Dokument projektowy (GDD)** | wymagane sekcje obecne; `/design-review` bez blockerów; zgodność z filarami; wpisany w `systems-index` | `/design-system`, `/design-review`, `/review-all-gdds` |

Brak danych potrzebnych do oceny → `NOT ASSESSED` + luka (`/gap-fill`), nigdy domyślne „OK”.
