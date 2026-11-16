# Onboarding nowej osoby / nowego projektu (Unreal Engine 5.7 / 5.8)

Cel: od zera do pierwszego `/day-start` w mniej niż godzinę. Szczegóły: `.claude/docs/setup-requirements.md`, `README_WARIANT.md`, `docs/TEAM-SYSTEM.md`, `docs/UNREAL-SKILLS.md`.

## Dzień 0 — środowisko
1. Zainstaluj: Git (na Windows z Git Bash), Python ≥ 3.8, Claude Code, Unreal Engine **5.7.4** albo **5.8.4** przez Epic Games Launcher (wersja projektu: `project.yaml` `engine.version`; różnice: `docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md`), Visual Studio z obciążeniem C++ do gier: dla 5.7 VS 2022 17.14 (MSVC 14.50 z VS 2026 nie jest wspierane w 5.7), dla 5.8 zalecane VS 2026, minimum VS 2022 17.14. Opcjonalnie `jq`.
2. Sklonuj repo (z Git LFS dla zasobów binarnych).
3. Uruchom `python tools/team-init.py` (idempotentny: workspace’y agentów, hooki, `.gitignore`), potem `python tools/team.py validate` i `python tools/toolchain.py validate`.
4. Uruchom testy: `python tools/test_locks.py && python tools/test_team.py && python tools/test_toolchain.py && python tools/test_third_party_check.py`.

## Dzień 1 — projekt
1. `/start` (lub `/onboard`) — wykrywa etap projektu.
2. `/setup-engine` — ustawia UE 5.7 lub 5.8, **budżety wydajności** (`docs/standards/performance-budgets.md`).
3. `/toolchain-setup` — podpinasz programy do tworzenia zasobów (Blender/Maya, Substance, DAW...) i logujesz się w nich; bez tego agenci nie ruszą prac nad zasobami.
4. `/brainstorm` → `/design-system` … → `/gate-check` (bramki: `docs/standards/definition-of-done.md`).

## Codzienna rutyna
`/day-start` (pamięć wczoraj + stan zespołu + braki toolchain) → praca z blokadami (`/lock-status`) → `/handoff`, `/peer-review`, `/gap-fill` wg potrzeby → `/day-end`.

## Aktualizacja
Foldery z `.git`: `git fetch origin` i `git merge origin/main` (konflikty w plikach zmienionych lokalnie rozstrzygnij ręcznie). System zespołu do innego projektu: `python tools/team-init.py --target <folder> --patch-agents` (nie nadpisuje istniejących plików). Zmiany: `CHANGELOG.md`.

## Zasady bezpieczeństwa (skrót)
Nie commituj sekretów (certyfikaty, klucze platform, hasła do programów — te ostatnie nigdzie nie są zapisywane); hook `lock-guard` pilnuje blokad; usuwanie plików wyłącznie na wyraźne polecenie; zależności zewnętrzne tylko z rejestrem licencji (`docs/standards/third-party-and-licenses.md`).
