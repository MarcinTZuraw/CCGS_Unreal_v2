# Budżety wydajności (Godot 4.6) — standard PRO

Właściciel: `technical-director` (decyzja), `performance-analyst` + `godot-performance-specialist` (pomiar), `producer` (bramka). Liczb docelowych **nie narzuca ten dokument** — zależą od platformy i gatunku; zapisuje je użytkownik w `/setup-engine` (`project.yaml` → `performance.*`, albo `.claude/docs/technical-preferences.md`, sekcja Performance Budgets). Ten dokument definiuje *co* musi mieć budżet i *jak* go mierzyć.

## 1. Co musi mieć budżet
| Kategoria | Gdzie zapisać | Jak mierzyć w Godot 4.6 |
|---|---|---|
| Docelowy FPS i budżet klatki (ms) | `performance.target_framerate`, `performance.frame_budget_ms` (budżet ms = 1000 / FPS: 30 FPS → 33,3 ms; 60 → 16,7 ms; 120 → 8,3 ms) | monitor `TIME_FPS`, `TIME_PROCESS`, `TIME_PHYSICS_PROCESS`; Profiler w debuggerze |
| Draw calls | `performance.draw_call_limit` | monitory `RENDER_TOTAL_DRAW_CALLS_IN_FRAME`, `RENDER_TOTAL_OBJECTS_IN_FRAME`, `RENDER_TOTAL_PRIMITIVES_IN_FRAME` |
| Pamięć (RAM) | `performance.memory_ceiling_mb` | `MEMORY_STATIC`, `MEMORY_STATIC_MAX`, `OBJECT_COUNT`, `OBJECT_NODE_COUNT`, `OBJECT_ORPHAN_NODE_COUNT` (wycieki węzłów), `OBJECT_RESOURCE_COUNT` |
| Pamięć GPU (VRAM) | technical-preferences (wolny tekst) | `RENDER_VIDEO_MEM_USED`, `RENDER_TEXTURE_MEM_USED`, `RENDER_BUFFER_MEM_USED` |
| Fizyka | technical-preferences | `PHYSICS_2D/3D_ACTIVE_OBJECTS`, `PHYSICS_2D/3D_COLLISION_PAIRS`, `PHYSICS_2D/3D_ISLAND_COUNT`, `TIME_PHYSICS_PROCESS` |
| Nawigacja / AI | technical-preferences | `TIME_NAVIGATION_PROCESS`, `NAVIGATION_3D_AGENT_COUNT` (i warianty 2D) |
| Kompilacje potoków (zacięcia przy pierwszym użyciu) | technical-preferences | `PIPELINE_COMPILATIONS_*`; Shader Baker w eksporcie (patrz skill `gd-export-pipeline`) |
| Rozmiar builda i paczki (PCK) | technical-preferences + `/launch-checklist` („Build size within budget”) | rozmiar wyeksportowanego pliku w CI (`docs/standards/ci-cd.md`) |
| Czas ładowania | technical-preferences | pomiar własny (`Time.get_ticks_msec()`) w teście `tests/performance/` |

Nazwy monitorów: Godot docs, klasa `Performance` — https://docs.godotengine.org/en/4.6/classes/class_performance.html (sprawdzone dla wersji 4.6, 2026-10-18).

## 2. Zasady
1. Budżet bez pomiaru jest życzeniem: każdy budżet ma test lub raport w `tests/performance/` albo wynik `/perf-profile`.
2. Pomiar na **docelowym sprzęcie** najsłabszej wspieranej platformy, build eksportowy (nie edytor), ta sama scena/scenariusz między pomiarami.
3. Przekroczenie: `performance.enforce` (`warn` → CONCERNS, `block` → Blocker od bramki Polish; `.claude/skills/gate-check/references/3-run-gate-check.md`). Przed bramką Pre-Production budżety MUSZĄ być ustawione (inaczej `/gate-check` zgłasza NOT ASSESSED).
4. Regresje: porównuj p95 klatki i szczyt pamięci z poprzednim wynikiem; zapisuj w `tests/performance/` (właściciel: `performance-analyst`; tej ścieżki szuka `/gate-check`).
5. Zmiana budżetu = decyzja `technical-director` + wpis w dzienniku (`--kind decision`) i ADR, jeśli wpływa na architekturę.
