---
paths:
  - "src/**"
  - "assets/**"
  - "tests/**"
  - "docs/**"
  - "production/**"
  - ".github/**"
---

# Standardy PRO (skrót obowiązujący agentów)

Pełne dokumenty: `docs/standards/`.

- **Done** = dowód, nie deklaracja (`docs/standards/definition-of-done.md`). Brak danych do oceny = NOT ASSESSED + luka (`/gap-fill`), nigdy domyślne OK.
- **Wydajność:** budżety (FPS/ms, draw calls, RAM, VRAM, rozmiar builda, ładowanie) muszą być ustawione przed bramką Pre-Production i mierzone na buildzie eksportowym (`docs/standards/performance-budgets.md`).
- **Testy i CI:** testy gdUnit4 w `tests/`, workflow `.github/workflows/ci.yml`; czerwone CI = brak merge (`docs/standards/ci-cd.md`).
- **Zależności i zasoby zewnętrzne:** każdy dodatek `addons/*` ma plik licencji i wiersz w `docs/THIRD_PARTY_INVENTORY.md`; `python tools/third_party_check.py` musi przejść; nieznana licencja = nie dodawać (`docs/standards/third-party-and-licenses.md`).
- **Braki danych:** producent kieruje lukę do właściciela wg `docs/standards/missing-data-routing.md` (w tym kroki Blender → glTF → Godot); niczego nie zgaduj ani nie generuj bez źródła.
- **Sekrety:** nigdy w repo; `.godot/export_credentials.cfg` poza VCS.
