# CI/CD dla projektu Godot 4.6 — standard PRO

Szablon workflow: `.github/workflows/ci.yml` (GitHub Actions). **Nie był uruchomiony** w tym repozytorium (brak projektu Godot i brak serwera Actions w środowisku budowania) — traktuj jako punkt wyjścia i zweryfikuj na pierwszym PR.

## Co robi
1. **team-system** — testy narzędzi zespołu i hooka bezpieczeństwa (`tools/test_locks.py`, `tools/test_team.py`, `tools/test_boundaries.py`, `tools/test_memory_levels.py`, `tools/test_governance.py`, `tools/test_unrealclaude.py`, `tools/test_blender_mcp.py`, `tools/test_configure_blender_52.py`, `tools/test_agent_skills.py`, `tools/test_team_flow.py`, `tools/test_toolchain.py`, `tools/test_repo_integrity.py`, `tests/security/test_guard_paths.py`, `tests/lint/test_repo_lint.py`, `tests/lint/test_no_personal_refs.py`, `tests/security/test_third_party_check.py`) oraz `python tools/team.py validate`. Działa zawsze.
2. **godot-tests** — gdUnit4 headless przez `godot-gdunit-labs/gdUnit4-action@v1` (Godot 4.6.3, `paths: res://tests`, `lfs: true`). Uruchamia się tylko, gdy w repo jest `project.godot`.

Źródła: dokumentacja gdUnit4 (https://godot-gdunit-labs.github.io/gdUnit4/latest/faq/ci/), akcja (https://github.com/godot-gdunit-labs/gdUnit4-action), wydanie 4.6.3 (https://github.com/godotengine/godot-builds/releases/tag/4.6.3-stable).

## Eksport builda (do dodania po utworzeniu presetów)
- Eksport z linii poleceń wymaga presetu w `export_presets.cfg`: `godot --headless --export-release "<Preset>" <plik>` (`--export-release <preset> <ścieżka>` i `--headless` opisane w https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html; presety: https://docs.godotengine.org/en/4.6/tutorials/export/exporting_projects.html). Wymagane są szablony eksportu tej samej wersji co edytor (asset `Godot_v4.6.3-stable_export_templates.tpz`; wydanie z listy assetów godot-builds).
- `export_presets.cfg` można commitować; `.godot/export_credentials.cfg` (hasła, klucze) — **nie** (ta sama strona docs). Sekrety w CI wyłącznie przez GitHub Secrets.
- Po eksporcie: zmierz rozmiar paczki i porównaj z budżetem (`docs/standards/performance-budgets.md`); zapisz jako artefakt.
- Skill: `gd-export-pipeline`; agent: `godot-build-export-engineer`.

## Zasady
- Przypięta wersja Godot w jednym miejscu (zmienna `GODOT_VERSION` w workflow = `docs/engine-reference/godot/VERSION.md`).
- Akcje są przypięte do pełnych SHA (komentarz `# vN` = tag, z którego wzięto SHA; sprawdzone `git ls-remote` 2026-10-18). Aktualizuj świadomie i weryfikuj SHA przy każdej zmianie.
- CI czerwone = brak merge; flaky testy rejestruj przez `/test-flakiness`, nie wyłączaj po cichu.
- Uprawnienia workflow minimalne (`contents: read`).
