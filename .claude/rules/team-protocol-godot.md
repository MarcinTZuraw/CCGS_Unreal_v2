---
paths:
  - "src/**"
  - "assets/**"
  - "design/**"
  - "docs/**"
  - "production/**"
  - "tools/**"
  - "tests/**"
  - "scenes/**"
  - "addons/**"
---

# Team Protocol — nakładka Godot 4.6 (obowiązuje ponad `team-protocol.md`)

Moduł `dziennik-prac` jest w tym projekcie **identyczny bajt w bajt** z wersją Unreal (patrz `docs/TEAM-SYSTEM.md`). Dlatego jego pliki zawierają kilka odniesień do Unreal. W tym projekcie czytaj je tak:

| W pliku modułu | W projekcie Godot |
|---|---|
| `docs/engine-reference/unreal/VERSION.md` (gap-fill) | `docs/engine-reference/godot/VERSION.md` oraz `project.godot` (`config/features`) |
| „binary UE assets `.uasset`, `.umap` need VCS lock", `/ue-source-control` | Zasoby binarne Godota (`.res`, `.scn`, tekstury, audio) — trzymaj w Git LFS i traktuj blokadę z `tools/locks.py` jako deklarację zamiaru; `.tscn`/`.tres`/`.gd` to tekst i podlegają zwykłemu `acquire` |
| Ścieżki `Source/`, `Content/` | `src/`, `assets/`, `scenes/` |

Pozostałe zasady (kolejność dnia, blokady, TTL, kody wyjścia 0/1/2, dziennik, handoff HO-*, review RV-*, luki GAP-*) — bez zmian.
Hierarchia projektu: `production/team/hierarchy.json` (44 agentów Godot, w tym specjaliści `godot-*`).
