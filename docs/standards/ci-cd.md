# CI/CD dla projektu Unreal Engine 5.7 / 5.8 — standard PRO

> **Owner decision - local only:** no GitHub, no cloud, no remote. Use local Git only (`git init`, `git add`, `git commit`, branches, tags); never `git remote add`, `git push`, `gh`, pull requests, the GitHub API or GitHub Actions. Run tests locally: `python -m unittest discover -s tools -p "test_*.py"`. See `docs/standards/local-only-vcs.md`.

Obsługiwane linie silnika: 5.7.4 i 5.8.4 (`docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md`). Flagi `BuildCookRun` i `UnrealEditor-Cmd` poniżej są takie same dla obu linii. Runner dla 5.7 potrzebuje VS 2022 17.14 (MSVC 14.50 z VS 2026 nie jest wspierane w 5.7); 5.8 zaleca VS 2026 / MSVC 14.50, minimum VS 2022 17.14 / MSVC 14.38.

Szablon workflow: `.github/workflows/ci.yml` (GitHub Actions). **Nie był uruchomiony** w tym repozytorium (brak projektu UE i brak serwera Actions w środowisku budowania) — traktuj jako punkt wyjścia i zweryfikuj na pierwszym PR.

## Co robi
1. **team-system** (runner `ubuntu-latest`, zawsze) — testy narzędzi zespołu, toolchain i bezpieczeństwa: `tools/test_locks.py`, `tools/test_team.py`, `tools/test_toolchain.py`, `tools/test_third_party_check.py`, `tools/test_step.py`, `tools/test_gate_precheck.py`, `tools/test_concurrency.py`, `tools/test_ask.py`, `tools/test_agent_mech.py`, `tools/test_wgl.py`, `tools/test_boundaries.py`, `tools/test_memory_levels.py`, `tools/test_governance.py`, `tools/test_team_flow.py`, `tools/test_unrealclaude.py`, `tools/test_blender_mcp.py`, `tools/test_configure_blender_52.py`, `tools/test_agent_skills.py`; `tests/security/test_guard_paths.py`, `tests/security/test_third_party_check.py`; `python tools/team.py validate`, `python tools/toolchain.py validate`, `python tools/third_party_check.py`; regresje repo: `tests/lint/test_repo_lint.py`, `tests/lint/test_no_personal_refs.py`, `tools/test_repo_integrity.py` (wymaga `pyyaml`). Job Godot (`godot-tests`) z linii zagnieżdżonej nie wchodzi — Godot jest wyłączony (`_wylaczone_agenci/`).
2. **unreal-build** (runner **self-hosted** `[self-hosted, windows, unreal]`, tylko gdy w repo jest `*.uproject`) — kompilacja i pakowanie przez UAT `BuildCookRun` oraz testy Automation. UE nie da się zainstalować na hostowanym runnerze bez licencji/konta Epic i dziesiątek GB — dlatego runner własny. Ścieżka silnika pochodzi ze zmiennej repozytorium `UE_ROOT` (nigdy zaszyta w pliku).

## Budowanie (polecenia do zweryfikowania w UAT `-help`, patrz `/ue-build-package`)
- `RunUAT.bat BuildCookRun -project=<proj>.uproject -platform=Win64 -clientconfig=Development -build -cook -stage -pak -iostore -archive -archivedirectory=<out> -utf8output -unattended`
- **BuildGraph** (UAT): `RunUAT.bat BuildGraph -Script=<plik>.xml -Target=<węzeł>` (opcje `-Script`, `-Target`, `-ListOnly`, `-Set:<Property>=<Value>` potwierdzone w źródłach UAT 5.7.4). Skrypt grafu jest własnością projektu (`Build/`), tego repo nie narzuca; dla jednej platformy wystarcza `BuildCookRun`.
- Testy: `UnrealEditor-Cmd.exe <proj>.uproject -ExecCmds="Automation RunTests <Filtr>; Quit" -unattended -RenderOffScreen -muteaudio -log` (nigdy `-nullrhi`; opakowanie: `python tools/ue_run.py test`) — **niezweryfikowane** w tej instalacji; wzorzec i typy testów: `/ue-automation-tests`. Gauntlet (`Engine/Source/Programs/AutomationTool/Gauntlet`) obecny w instalacji — do testów na urządzeniach/sesjach.
- Po pakowaniu: rozmiar `.pak/.ucas` zapisz jako artefakt i porównaj z budżetem (`docs/standards/performance-budgets.md`), przejrzyj `Saved/Logs` pod kątem `Error`/`Fatal`.

## Zasady
- Wersja UE przypięta w jednym miejscu (`docs/engine-reference/unreal/VERSION.md`; zmienna `UE_VERSION` w workflow musi się z nią zgadzać).
- Akcje przypinaj do pełnego SHA przed pierwszym wydaniem (tagi są ruchome — ryzyko łańcucha dostaw).
- CI czerwone = brak merge; flaky testy rejestruj przez `/test-flakiness`, nie wyłączaj po cichu.
- Uprawnienia workflow minimalne (`contents: read`). Sekrety (certyfikaty, klucze platform, konto Epic) wyłącznie przez GitHub Secrets / magazyn runnera; nigdy w repo. Self-hosted runner nie powinien budować PR z forków bez zatwierdzenia.
- Binarne `.uasset/.umap`: Git LFS lub Perforce/Plastic (`/ue-source-control`); CI klonuje z `lfs: true`.
