# Macierz pokrycia: cykl życia projektu Godot → agenci → skille

Edycja Godot-only: 44 agentów (39 bazowych + 5 nowych `godot-*`). Kolumna „Luka?” wskazuje, czy etap miał realnego właściciela przed v2.

| Etap | Agenci (właściciele) | Kluczowe skille | Luka / uwagi |
|---|---|---|---|
| 1. Koncepcja i filary | creative-director, game-designer, prototyper, producer | /brainstorm, /design-review, /prototype | brak |
| 2. Dobór technologii i architektura | technical-director, lead-programmer, godot-specialist | /setup-engine, /create-architecture, /architecture-decision, /architecture-review | brak (godot-specialist = recenzja architektury scen) |
| 3. Design systemów i GDD | systems-designer, economy-designer, level-designer, narrative-director, writer, world-builder | /map-systems, /design-system, /review-all-gdds | brak |
| 4. Art / audio / UX | art-director, technical-artist, audio-director, sound-designer, ux-designer, accessibility-specialist | /art-bible, /asset-spec, /ux-design | **Luka: import i pipeline zasobów Godot** → godot-asset-pipeline-specialist |
| 5. Implementacja: gameplay, AI, narzędzia | gameplay-programmer, ai-programmer, engine-programmer, tools-programmer, godot-gdscript/csharp/gdextension/shader-specialist | /dev-story, /code-review, /team-combat | brak |
| 6. UI | ui-programmer, ux-designer | /team-ui | **Luka: Control/Theme/kontenery, focus, lokalizacja UI w Godot** → godot-ui-specialist |
| 7. Multiplayer / online | network-programmer, security-engineer | /security-audit | **Luka: High-level Multiplayer API, @rpc, MultiplayerSpawner/Synchronizer** → godot-multiplayer-specialist |
| 8. QA i testy | qa-lead, qa-tester | /qa-plan, /smoke-check, /test-setup, /regression-suite | brak |
| 9. Wydajność / polish | performance-analyst, technical-artist | /perf-profile, /team-polish | **Luka: profilowanie Godot (Monitors, Profiler, draw calls, physics)** → godot-performance-specialist |
| 10. Build, eksport, CI | devops-engineer, release-manager | /launch-checklist, /team-release | **Luka: export_presets, templates eksportu, headless CI gdUnit4, platformy** → godot-build-export-engineer |
| 11. Wydanie i live ops | release-manager, live-ops-designer, community-manager, analytics-engineer, localization-lead | /team-release, /day-one-patch, /team-live-ops | brak |
| 12. Zarządzanie | producer, 3 dyrektorzy | /sprint-plan, /gate-check | brak |

## Nadmiarowość (świadomie niedodane / bez zmian)
- Osobny „godot-scene-architect” pominięty: dubluje godot-specialist.
- Nakładanie się technical-artist ↔ godot-shader-specialist, network-programmer ↔ godot-multiplayer-specialist rozwiązano w `coordination-rules.md` (tabela „Godot Specialist Handoffs”): ogólny agent decyduje o designie, specjalista Godot o API silnika.

## Standardy PRO
Audyt A–Z, luki i standardy (budżety, CI, licencje, done, braki danych, onboarding): `docs/PRO-AUDIT-GODOT.md`, `docs/standards/`.
