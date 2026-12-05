# Onboarding a new person / a new project (Unreal Engine 5.7 / 5.8)

Goal: from zero to the first `/day-start` in under an hour. Details: `.claude/docs/setup-requirements.md`, `README_WARIANT.md`, `docs/TEAM-SYSTEM.md`, `docs/UNREAL-SKILLS.md`.

## Day 0 — environment
1. Install: Git (on Windows with Git Bash), Python ≥ 3.8, Claude Code, Unreal Engine **5.7.4** or **5.8.4** through the Epic Games Launcher (project version: `project.yaml` `engine.version`; differences: `docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md`), Visual Studio with the game C++ workload: for 5.7, VS 2022 17.14 (MSVC 14.50 from VS 2026 is not supported in 5.7); for 5.8, VS 2026 is recommended, minimum VS 2022 17.14. Optionally `jq`.
2. Clone the repo (with Git LFS for binary assets).
3. Run `python tools/team-init.py` (idempotent: agent workspaces, hooks, `.gitignore`), then `python tools/team.py validate` and `python tools/toolchain.py validate`.
4. Run the tests: `python tools/test_locks.py && python tools/test_team.py && python tools/test_toolchain.py && python tools/test_third_party_check.py`.

## Day 1 — project
1. `/start` (or `/onboard`) — detects the project stage.
2. `/setup-engine` — sets UE 5.7 or 5.8, **performance budgets** (`docs/standards/performance-budgets.md`).
3. `/toolchain-setup` — you hook up programs for creating assets (Blender/Maya, Substance, DAW...) and log in to them; without that, agents will not start asset work.
4. `/brainstorm` → `/design-system` … → `/gate-check` (gates: `docs/standards/definition-of-done.md`).

## Daily routine
`/day-start` (yesterday's memory + team state + toolchain gaps) → work with locks (`/lock-status`) → `/handoff`, `/peer-review`, `/gap-fill` as needed → `/day-end`.

## Update
Folders with `.git`: `git fetch origin` and `git merge origin/main` (resolve conflicts in locally changed files by hand). Team system into another project: `python tools/team-init.py --target <folder> --patch-agents` (does not overwrite existing files). Changes: `CHANGELOG.md`.

## Security rules (short)
Do not commit secrets (certificates, platform keys, program passwords — those last ones are never saved anywhere); the `lock-guard` hook watches locks; delete files only on an explicit instruction; third-party dependencies only with the license registry (`docs/standards/third-party-and-licenses.md`).
