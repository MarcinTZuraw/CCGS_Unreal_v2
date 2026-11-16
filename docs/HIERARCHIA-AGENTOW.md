# Hierarchia agentów (dyrektorzy → leadzi → specjaliści)

Źródło danych: `production/team/hierarchy.json` (format: `docs/TEAM-SYSTEM-SPEC.md`). Każdy agent ma workspace `production/team/<agent>/` i sekcję „Stanowisko w hierarchii” w `.claude/agents/<agent>.md`. Plik generowany z hierarchy.json — nie edytuj ręcznie.

## Granice odpowiedzialności

Osobno od drzewa poniżej. Źródło: `production/team/boundaries.json`.

- Agent od C++ (dyscyplina `cpp`) nie zmienia samodzielnie dokumentacji fabuły (`design/narrative/`). Skutek dla fabuły zgłasza `narrative-director`.
- Agent AI NPC (`ai-programmer`) nie ingeruje w system audio bez uzgodnienia z `audio-director`.
- Kierownik techniczny (`technical-director`) nie wykonuje tych edycji za nich. Widzi skutek dla całego projektu — także próbę, która została zatrzymana — przez `python tools/team.py boundary impacts`.

Format: **agent** (szczebel) — zakres · reviewer → · peer ↔ · `owns`.

- **`creative-director`** (director) — Wizja kreatywna, filary, ton; rozstrzyga konflikty design/art/audio/narracja · reviewer → `user` · peer ↔ `technical-director` · owns: `design/gdd/`, `design/narrative/`, `design/art/`
  - **`art-director`** (lead) — Kierunek wizualny, art bible, standardy zasobów · reviewer → `creative-director` · peer ↔ `game-designer` · owns: `design/art/`, `assets/art/`
    - **`technical-artist`** (specialist) — Shadery, VFX, optymalizacja zasobów, narzędzia art · reviewer → `art-director` · peer ↔ `ux-designer` · owns: `assets/shaders/`, `assets/vfx/`
    - **`ux-designer`** (specialist) — Przepływy UX, wireframe, input, dostępność · reviewer → `art-director` · peer ↔ `technical-artist` · owns: `design/ux/`
      - **`accessibility-specialist`** (specialist) — Dostępność: tryby kolorów, remapowanie, skalowanie tekstu · reviewer → `ux-designer` · peer ↔ `ui-programmer` · owns: `design/ux/accessibility/`
  - **`audio-director`** (lead) — Kierunek audio, paleta dźwiękowa, strategia implementacji audio · reviewer → `creative-director` · peer ↔ `narrative-director` · owns: `design/audio/`, `assets/audio/`
    - **`sound-designer`** (specialist) — Projekt SFX, listy zdarzeń audio, notatki miksu · reviewer → `audio-director` · peer ↔ `writer` · owns: `design/audio/sfx/`, `assets/audio/sfx/`
  - **`game-designer`** (lead) — Mechaniki, systemy, progresja, balans; właściciel GDD · reviewer → `creative-director` · peer ↔ `art-director` · owns: `design/gdd/`
    - **`economy-designer`** (specialist) — Ekonomia zasobów, tabele łupów, krzywe progresji · reviewer → `game-designer` · peer ↔ `systems-designer` · owns: `design/economy/`, `assets/data/economy/`
    - **`level-designer`** (specialist) — Układ poziomów, tempo, encountery · reviewer → `game-designer` · peer ↔ `systems-designer` · owns: `design/levels/`, `src/levels/`
    - **`systems-designer`** (specialist) — Projekt konkretnych systemów, formuły, pętle · reviewer → `game-designer` · peer ↔ `economy-designer` · owns: `design/gdd/`
  - **`narrative-director`** (lead) — Fabuła, świat, postacie, strategia dialogów · reviewer → `creative-director` · peer ↔ `audio-director` · owns: `design/narrative/`
    - **`world-builder`** (specialist) — Zasady świata, frakcje, historia, geografia · reviewer → `narrative-director` · peer ↔ `writer` · owns: `design/narrative/world/`
    - **`writer`** (specialist) — Dialogi, lore, opisy przedmiotów · reviewer → `narrative-director` · peer ↔ `sound-designer` · owns: `design/narrative/dialogue/`
- **`producer`** (director) — Plan, sprinty, kamienie milowe, ryzyka, koordynacja zespołu i dziennika · reviewer → `user` · peer ↔ `technical-director` · owns: `production/`
  - **`community-manager`** (specialist) — Patch notes, feedback graczy, komunikacja kryzysowa · reviewer → `producer` · peer ↔ `writer` · owns: `production/community/`
  - **`live-ops-designer`** (specialist) — Sezony, eventy, retencja, ekonomia live · reviewer → `producer` · peer ↔ `economy-designer` · owns: `design/live-ops/`
  - **`localization-lead`** (lead) — Internacjonalizacja, tłumaczenia, testy lokalizacji · reviewer → `producer` · peer ↔ `narrative-director` · owns: `assets/data/localization/`
  - **`qa-lead`** (lead) — Strategia testów, triage błędów, gotowość do wydania · reviewer → `producer` · peer ↔ `lead-programmer` · owns: `tests/`, `production/qa/`
    - **`qa-tester`** (specialist) — Wykonywanie testów, przypadki testowe, raporty błędów · reviewer → `qa-lead` · peer ↔ `gameplay-programmer` · owns: `tests/`, `production/qa/evidence/`
  - **`release-manager`** (lead) — Buildy, wersjonowanie, changelog, wdrożenie, rollback · reviewer → `producer` · peer ↔ `devops-engineer` · owns: `production/releases/`, `export_presets.cfg`
- **`technical-director`** (director) — Wizja techniczna, architektura, stos technologiczny, budżety wydajności · reviewer → `user` · peer ↔ `creative-director` · owns: `docs/architecture/`, `docs/engine-reference/`, `docs/standards/`
  - **`analytics-engineer`** (specialist) — Telemetria, dashboardy, testy A/B · reviewer → `technical-director` · peer ↔ `performance-analyst` · owns: `design/analytics/`
  - **`devops-engineer`** (specialist) — CI/CD, skrypty buildów, workflow VCS · reviewer → `technical-director` · peer ↔ `security-engineer` · owns: `.github/`, `tools/`
  - **`lead-programmer`** (lead) — Architektura kodu, przeglądy, standardy, API · reviewer → `technical-director` · peer ↔ `qa-lead` · owns: `src/`, `tests/`
    - **`ai-programmer`** (specialist) — AI: drzewa zachowań, nawigacja, logika NPC · reviewer → `lead-programmer` · peer ↔ `gameplay-programmer` · owns: `src/ai/`
    - **`engine-programmer`** (specialist) — Rdzeń silnika, renderowanie, fizyka, pamięć · reviewer → `lead-programmer` · peer ↔ `network-programmer` · owns: `src/core/`
    - **`gameplay-programmer`** (specialist) — Implementacja funkcji rozgrywki · reviewer → `lead-programmer` · peer ↔ `ai-programmer` · owns: `src/gameplay/`
    - **`godot-specialist`** (specialist) — Autorytet Godot: węzły/sceny, sygnały, zasoby; wybór GDScript/C#/GDExtension · reviewer → `lead-programmer` · peer ↔ `engine-programmer` · owns: `project.godot`, `src/autoload/`
      - **`godot-asset-pipeline-specialist`** (specialist) — Import zasobów, ustawienia .import, konwencje assets/ · reviewer → `godot-specialist` · peer ↔ `technical-artist` · owns: `assets/`
      - **`godot-build-export-engineer`** (specialist) — Presety eksportu, szablony, headless CI, platformy · reviewer → `godot-specialist` · peer ↔ `devops-engineer` · owns: `export_presets.cfg`, `.github/workflows/`
      - **`godot-csharp-specialist`** (specialist) — C#/.NET w Godot: binding, sygnały, interop · reviewer → `godot-specialist` · peer ↔ `godot-gdscript-specialist` · owns: `src/`
      - **`godot-gdextension-specialist`** (specialist) — GDExtension (C++/Rust), moduły natywne · reviewer → `godot-specialist` · peer ↔ `engine-programmer` · owns: `gdextension/`
      - **`godot-gdscript-specialist`** (specialist) — GDScript: typowanie, wzorce, idiomy · reviewer → `godot-specialist` · peer ↔ `godot-csharp-specialist` · owns: `src/`
      - **`godot-multiplayer-specialist`** (specialist) — Multiplayer API, @rpc, Spawner/Synchronizer · reviewer → `godot-specialist` · peer ↔ `network-programmer` · owns: `src/networking/`
      - **`godot-performance-specialist`** (specialist) — Profilowanie Godot, draw calls, fizyka, budżety · reviewer → `godot-specialist` · peer ↔ `performance-analyst` · owns: `production/qa/perf/godot/`
      - **`godot-shader-specialist`** (specialist) — Shadery Godot, VisualShader, rendering · reviewer → `godot-specialist` · peer ↔ `technical-artist` · owns: `assets/shaders/`
      - **`godot-ui-specialist`** (specialist) — Control/Theme/kontenery, focus, UI w Godot · reviewer → `godot-specialist` · peer ↔ `ui-programmer` · owns: `assets/ui/`, `src/ui/themes/`
    - **`network-programmer`** (specialist) — Netcode, replikacja, matchmaking · reviewer → `lead-programmer` · peer ↔ `engine-programmer` · owns: `src/networking/`
    - **`prototyper`** (specialist) — Szybkie prototypy, weryfikacja wykonalności · reviewer → `lead-programmer` · peer ↔ `gameplay-programmer` · owns: `prototypes/`
    - **`tools-programmer`** (specialist) — Narzędzia edytora, pipeline, debug · reviewer → `lead-programmer` · peer ↔ `ui-programmer` · owns: `src/tools/`, `addons/`
    - **`ui-programmer`** (specialist) — Implementacja UI, ekrany, widgety, bindowanie danych · reviewer → `lead-programmer` · peer ↔ `tools-programmer` · owns: `src/ui/`
  - **`performance-analyst`** (specialist) — Profilowanie, analiza pamięci, rekomendacje optymalizacji · reviewer → `technical-director` · peer ↔ `devops-engineer` · owns: `production/qa/perf/`
  - **`security-engineer`** (specialist) — Bezpieczeństwo: anti-cheat, zapisy, sieć · reviewer → `technical-director` · peer ↔ `devops-engineer` · owns: `production/security/`
