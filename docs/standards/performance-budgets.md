# Budżety wydajności (Unreal Engine 5.7 / 5.8) — standard PRO

Właściciel: `technical-director` (decyzja), `performance-analyst` + `unreal-specialist` (pomiar), `producer` (bramka). Liczb docelowych **nie narzuca ten dokument** — zależą od platformy i gatunku; zapisuje je użytkownik w `/setup-engine` (`project.yaml` → `performance.*`, albo `.claude/docs/technical-preferences.md`, sekcja Performance Budgets). Ten dokument definiuje *co* musi mieć budżet i *jak* go mierzyć. Ten sam standard obowiązuje wariant Godot; różnią się tylko narzędzia pomiaru.

## 1. Co musi mieć budżet
| Kategoria | Gdzie zapisać | Jak mierzyć w UE 5.7 |
|---|---|---|
| Docelowy FPS i budżet klatki (ms) | `performance.target_framerate`, `performance.frame_budget_ms` (ms = 1000 / FPS: 30 → 33,3; 60 → 16,7; 120 → 8,3) | konsola: `stat unit` (Frame/Game/Draw/GPU), `stat fps`; Unreal Insights (kanały Frame/CPU/GPU) |
| Wątek gry (Game thread) i wątek renderingu | technical-preferences | `stat unit`, `stat game`; Insights → Timing, przestrzeń „Game Thread”/„Render Thread” |
| GPU | technical-preferences | `stat gpu`, `ProfileGPU`; Insights |
| Draw calls i złożoność sceny | `performance.draw_call_limit` | `stat scenerendering`, `stat rhi`; widoki `viewmode` (Shader/Light complexity) |
| Pamięć (RAM) | `performance.memory_ceiling_mb` | `stat memory`, `memreport -full`; Insights → Memory (kanał Memory) / LLM (`-llm`) |
| Pamięć GPU / tekstury | technical-preferences | `stat rhi`, `listtextures`, `memreport` |
| Streaming i ładowanie świata | technical-preferences | `stat streaming`; czasy ładowania w teście funkcjonalnym; World Partition: `/ue-world-partition` |
| Fizyka (Chaos), AI/Mass, nawigacja | technical-preferences | `stat physics`, `stat chaos`; Insights; skille `/ue-physics-chaos`, `/ue-mass-ai` |
| Hitche i kompilacja shaderów/PSO | technical-preferences | Insights (hitch), `stat unit`; PSO precache/bundled PSO cache przy pakowaniu |
| Rozmiar builda (pak/IoStore) | technical-preferences + `/launch-checklist` | rozmiar `.pak`/`.utoc`/`.ucas` po `/ue-build-package`, zapis w CI |
| Czas uruchomienia i ładowania map | technical-preferences | pomiar własny w teście automatycznym (`/ue-automation-tests`) lub Insights |

Status weryfikacji: `UnrealInsights.exe` i opcje `BuildGraph`/UAT potwierdzono w instalacji UE 5.7.4 (odczyt źródeł, 2026-10-18). Nazwy komend konsolowych `stat ...` pochodzą z dokumentacji/praktyki i **nie były sprawdzane** w tej instalacji — potwierdź w konsoli edytora (`stat` + podpowiedzi) zanim wpiszesz je do procedury; do tego służy `/ue-insights-profile` (NOT SOURCEABLE zamiast zgadywania).

## 2. Zasady
1. Budżet bez pomiaru jest życzeniem: każdy budżet ma test lub raport (wynik `/perf-profile`, `/ue-insights-profile`, plik w `tests/performance/` lub `production/qa/`).
2. Pomiar na **docelowym sprzęcie** najsłabszej wspieranej platformy, na buildzie Development/Test (nie w edytorze), ta sama mapa/scenariusz między pomiarami. Pomiar w edytorze (PIE) jest tylko orientacyjny.
3. Przekroczenie: `performance.enforce` (`warn` → CONCERNS, `block` → Blocker od bramki Polish; `.claude/skills/gate-check/references/3-run-gate-check.md`). Przed bramką Pre-Production budżety MUSZĄ być ustawione (inaczej `/gate-check` zgłasza NOT ASSESSED).
4. Regresje: porównuj p95 klatki, hitche i szczyt pamięci z poprzednim wynikiem; zapisuj wyniki (właściciel: `performance-analyst`).
5. Zmiana budżetu = decyzja `technical-director` + wpis w dzienniku (`--kind decision`) i ADR, jeśli wpływa na architekturę.
6. Zasoby (tekstury, mesze, Nanite/Lumen, VFX Niagara) mają budżety per kategoria zapisane w specyfikacji zasobu (`/asset-spec`) i sprawdzane w `/asset-audit`.
