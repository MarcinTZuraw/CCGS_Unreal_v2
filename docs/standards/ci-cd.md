# CI/CD for an Unreal Engine 5.7 / 5.8 project — PRO standard

> **Owner decision (2026-12-05):** the kit may be published to GitHub. Agents still must not `git remote add`, `git push`, or `gh` unless the owner asks in that session. Tests stay local: `python -m unittest discover -s tools -p "test_*.py"`. See `docs/standards/local-only-vcs.md`.

Supported engine lines: 5.7.4 and 5.8.4 (`docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md`). The `BuildCookRun` and `UnrealEditor-Cmd` flags below are the same for both lines. A 5.7 runner needs VS 2022 17.14 (MSVC 14.50 from VS 2026 is not supported in 5.7); 5.8 recommends VS 2026 / MSVC 14.50, minimum VS 2022 17.14 / MSVC 14.38.

Workflow template: `.github/workflows/ci.yml` (GitHub Actions). **It has not been run** in this repository (no UE project and no Actions server in the build environment) — treat it as a starting point and verify it on the first PR.

## What it does
1. **team-system** (runner `ubuntu-latest`, always) — tests of team tools, toolchain, and security: `tools/test_locks.py`, `tools/test_team.py`, `tools/test_toolchain.py`, `tools/test_third_party_check.py`, `tools/test_step.py`, `tools/test_gate_precheck.py`, `tools/test_concurrency.py`, `tools/test_ask.py`, `tools/test_agent_mech.py`, `tools/test_boundaries.py`, `tools/test_memory_levels.py`, `tools/test_governance.py`, `tools/test_team_flow.py`, `tools/test_unrealclaude.py`, `tools/test_blender_mcp.py`, `tools/test_configure_blender_52.py`, `tools/test_agent_skills.py`; `tests/security/test_guard_paths.py`, `tests/security/test_third_party_check.py`; `python tools/team.py validate`, `python tools/toolchain.py validate`, `python tools/third_party_check.py`; repo regressions: `tests/lint/test_repo_lint.py`, `tests/lint/test_no_personal_refs.py`, `tools/test_repo_integrity.py` (requires `pyyaml`). The Godot job (`godot-tests`) from the nested line does not enter — Godot is disabled (`_wylaczone_agenci/`).
2. **unreal-build** (runner **self-hosted** `[self-hosted, windows, unreal]`, only when the repo contains `*.uproject`) — compile and package through UAT `BuildCookRun`, and Automation tests. UE cannot be installed on a hosted runner without an Epic license/account and tens of GB — hence a self-hosted runner. The engine path comes from the repository variable `UE_ROOT` (never hardcoded in the file).

## Building (commands to verify in UAT `-help`, see `/ue-build-package`)
- `RunUAT.bat BuildCookRun -project=<proj>.uproject -platform=Win64 -clientconfig=Development -build -cook -stage -pak -iostore -archive -archivedirectory=<out> -utf8output -unattended`
- **BuildGraph** (UAT): `RunUAT.bat BuildGraph -Script=<file>.xml -Target=<node>` (options `-Script`, `-Target`, `-ListOnly`, `-Set:<Property>=<Value>` confirmed in UAT 5.7.4 sources). The graph script is owned by the project (`Build/`); this repo does not impose one; for one platform `BuildCookRun` is enough.
- Tests: `UnrealEditor-Cmd.exe <proj>.uproject -ExecCmds="Automation RunTests <Filter>; Quit" -unattended -RenderOffScreen -muteaudio -log` (never `-nullrhi`; wrapper: `python tools/ue_run.py test`) — **unverified** in this install; pattern and test types: `/ue-automation-tests`. Gauntlet (`Engine/Source/Programs/AutomationTool/Gauntlet`) is present in the install — for tests on devices/sessions.
- After packaging: save the `.pak/.ucas` size as an artifact and compare it with the budget (`docs/standards/performance-budgets.md`), and review `Saved/Logs` for `Error`/`Fatal`.

## Rules
- The UE version is pinned in one place (`docs/engine-reference/unreal/VERSION.md`; the `UE_VERSION` variable in the workflow must match it).
- Pin actions to a full SHA before the first release (tags move — supply-chain risk).
- Red CI means no merge; register flaky tests through `/test-flakiness`, do not disable them quietly.
- Workflow permissions stay minimal (`contents: read`). Secrets (certificates, platform keys, Epic account) only through GitHub Secrets / the runner store; never in the repo. A self-hosted runner should not build PRs from forks without approval.
- Binary `.uasset/.umap`: Git LFS or Perforce/Plastic (`/ue-source-control`); CI clones with `lfs: true`.
