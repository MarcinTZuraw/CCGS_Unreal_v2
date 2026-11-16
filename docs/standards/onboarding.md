# Onboarding nowej osoby / nowego projektu (Godot 4.6)

Cel: od zera do pierwszego `/day-start` w mniej niż godzinę. Szczegóły: `.claude/docs/setup-requirements.md`, `README_GODOT_EDITION.md`, `docs/TEAM-SYSTEM.md`.

## Dzień 0 — środowisko
1. Zainstaluj: Git (na Windows z Git Bash), Python ≥ 3.8, Claude Code, Godot **4.6.x** (przypięta wersja: `docs/engine-reference/godot/VERSION.md`; wersja Mono tylko przy C#). Opcjonalnie `jq`.
2. Sklonuj repo (z Git LFS, jeśli zasoby binarne).
3. Uruchom `python tools/team-init.py` (idempotentny: workspace’y agentów, hooki, `.gitignore`), potem `python tools/team.py validate`.
4. Uruchom testy: `python tools/test_locks.py && python tools/test_team.py && python tools/test_team_flow.py && python tests/security/test_guard_paths.py`.

## Dzień 1 — projekt
1. `/start` (lub `/onboard`) — wykrywa etap projektu.
2. `/setup-engine` — ustawia Godot 4.6, język (domyślnie GDScript), **budżety wydajności** (`docs/standards/performance-budgets.md`).
3. `/brainstorm` → `/design-system` … → `/gate-check` (bramki: `docs/standards/definition-of-done.md`).
4. Opcjonalnie `.claude/security/protected-paths.txt` — własne chronione ścieżki (domyślnie pusty).

## Codzienna rutyna
`/day-start` (pamięć wczoraj + stan zespołu) → praca z blokadami (`/lock-status`) → `/handoff`, `/peer-review`, `/gap-fill` wg potrzeby → `/day-end`.

## Zasady bezpieczeństwa (skrót)
Hook `guard-paths` blokuje chronione ścieżki i komendy destrukcyjne; usuwanie = `/safe-delete`; `Bash(git *)` jest zawężone; nie commituj `.godot/export_credentials.cfg`; zależności zewnętrzne tylko z rejestrem licencji.
