---
paths:
  - "Source/**"
  - "Content/**"
  - "SourceArt/**"
  - "Plugins/**"
  - "tests/**"
  - "docs/**"
  - "production/**"
  - ".github/**"
---

> **Owner decision - local only:** no GitHub, no cloud, no remote. Use local Git only (`git init`, `git add`, `git commit`, branches, tags); never `git remote add`, `git push`, `gh`, pull requests, the GitHub API or GitHub Actions. Run tests locally: `python -m unittest discover -s tools -p "test_*.py"`. See `docs/standards/local-only-vcs.md`.

# Standardy PRO (skrót obowiązujący agentów)

Pełne dokumenty: `docs/standards/`. Te same standardy obowiązują wariant Godot.

- **Done** = dowód, nie deklaracja (`docs/standards/definition-of-done.md`). Brak danych do oceny = NOT ASSESSED + luka (`/gap-fill`), nigdy domyślne OK.
- **Wydajność:** budżety (FPS/ms, draw calls, RAM, VRAM, rozmiar buildu, ładowanie) ustawione przed bramką Pre-Production i mierzone na spakowanym buildzie (`docs/standards/performance-budgets.md`, `/ue-insights-profile`).
- **Testy i CI:** testy Automation/CQTest (`/ue-automation-tests`), workflow `.github/workflows/ci.yml`; czerwone CI = brak merge (`docs/standards/ci-cd.md`).
- **Zależności i zasoby zewnętrzne:** każdy plugin/biblioteka trzecia ma plik licencji i wiersz w `docs/THIRD_PARTY_INVENTORY.md`; `python tools/third_party_check.py` musi przejść; nieznana licencja = nie dodawać (`docs/standards/third-party-and-licenses.md`).
- **Zasoby i programy:** przed pracą nad zasobem `python tools/toolchain.py require` (kod 3 = nie zaczynaj; `.claude/rules/toolchain-protocol.md`).
- **Braki danych:** producent kieruje lukę do właściciela wg `docs/standards/missing-data-routing.md`; niczego nie zgaduj ani nie generuj bez źródła.
- **Sekrety:** nigdy w repo (certyfikaty, klucze platform, hasła do programów).
