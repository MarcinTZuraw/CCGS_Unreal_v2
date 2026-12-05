# PRO audit — CCGS_Unreal_v2 (UE 5.7)

Date: 2026-10-18. Scope: completeness of the production cycle, documentation, tests, hooks, security, errors, installation, versioning, licenses.
The document does not claim "zero errors": it lists what was checked, what was found, and what stays unconfirmed.

## 1. Production-cycle matrix (idea → release → live-ops)

| Phase | Agents (role) | Skills | Standard |
|---|---|---|---|
| Idea / concept | creative-director, game-designer | brainstorm, design-system, map-systems | — |
| Pre-production | producer, technical-director | setup-engine, architecture-decision, toolchain-setup | missing-data-routing |
| Production | programmers, art-director, technical-artist, sound-designer, level-designer, ue-* specialists | dev-story, story-done, ue-plugin-dev, ue-build-package, toolchain-check | performance-budgets, definition-of-done |
| QA / performance | qa-lead, qa-tester, performance-analyst | smoke-check, qa-plan, ue-automation-tests, test-flakiness, soak-test, perf-profile | performance-budgets (Insights), ci-cd |
| Release | release-manager, devops-engineer | gate-check, release-checklist, launch-checklist, team-release, day-one-patch, ue-build-package | ci-cd (UAT/BuildGraph), third-party-and-licenses |
| Live-ops | live-ops-designer, community-manager, analytics-engineer | team-live-ops, patch-notes, hotfix | definition-of-done |

Known gap: there is no separate animator agent — animation is covered by technical-artist (category `animation` in the toolchain).

## 2. Errors found in the audit and fixed

| # | Source | Error | Fix | Regression test |
|---|---|---|---|---|
| 1 | Claude Code documentation (permissions) + review of `settings.json` | No `Bash(python|py tools/toolchain.py *)` rules in `permissions.allow` — toolchain skills would ask for consent on every call | 2 rules added | `Frontmatter.test_skill_allowed_tools_scripts_exist_and_permitted` |
| 2 | Program self-containment requirement | `ue-build-package/SKILL.md` contained a sentence about a specific drive letter (a reference to the author's environment) | Replaced with: "Never write to a drive or folder the user has not named." | `Hygiene.test_no_personal_paths_projects_or_drives` |
| 3 | Own audit of `patch.py` | Earlier patches were not idempotent (duplicated blocks in `team.py`, the hook, skills) | Deduplicated; the hook prints the toolchain line once | `test_toolchain` (hook), `Hygiene.test_team_start_hook_is_fast_and_fail_open` |
| 4 | Claude Code documentation (permissions, wildcard) | `Bash(bash .claude/scripts/story-status.sh*)` in the `help` and `sprint-status` skills with no space before `*` | Form with a space | `PermissionRuleSyntax.*` |
| 5 | GitHub Actions security hardening | Actions on moving tags (`@v4`, `@v5`), checkout saved the token, `vars` in script content | Full SHA + version comment, `persist-credentials: false`, `env:` | `CiWorkflowHardening.*` |
| 6 | PowerShell 5.1 (encoding) | 3 parked `.ps1` files with non-ASCII and no BOM | UTF-8 BOM | `PowerShellScripts.*` |
| 7 | Hook review | `lock-guard.sh`/`team-start.sh` did not check the Python version; `$(find)` in `project-coherence.sh` and `for ... in $(grep)` in `validate-commit.sh` | Version >= 3.8; `-print0`/`read -r` | `BashQuoting.*` |
| 8 | Documentation links | Old domain `docs.unrealengine.com/5.7/...` and links without `application_version` | `?application_version=5.7` | `DocLinks.*` |

Extra checks with no error: `project.yaml` values with CRLF read correctly (`get_yaml_key`); hooks on a path with spaces and diacritics work (`detect-gaps`, `pre-compact`, `session-*`, `validate-assets`).

## 3. What was checked and showed no error (this is not proof that there are no errors)

- Frontmatter of 100 skills and 39 agents against the Claude Code documentation (fields, `name` = directory, no `:` in the agent name).
- `catalog.yaml` matches the disk (skills, agents, spec paths).
- All JSON files (parse), all `.py` (`py_compile`), all `.sh` (`bash -n`), 9 YAML files (PyYAML).
- UTF-8 encoding without BOM, no mojibake; LF in `.sh` and `.claude/**/*.md` (per `.gitattributes`).
- Internal links in `docs/` and the main READMEs; repo paths mentioned in the standards documents exist.
- No secrets (key patterns), no personal paths/drives/project names.
- Hooks: event types, `Bash|PowerShell` matchers, timeouts, exit 2 blocks; `additionalContext` from PreToolUse is supported.
- Startup-hook performance: one `team.py brief` call + one `toolchain.py brief` call (about 100 ms extra; a possible optimization: merge them).

## 4. Tests (final state)

test_locks 22, test_team 36 (1 skipped), test_toolchain 33, test_third_party_check 6, test_repo_integrity 33 = 130 tests, all OK. Validators: `team.py validate`, `toolchain.py validate`, `third_party_check.py` - 0 errors.
`team.py validate` 0/0, `toolchain.py validate` 0/0, `third_party_check.py` OK.

## 5. Unconfirmed / open

- No run in a live Claude Code session (hooks and skills checked statically and by script).
- `.github/workflows/ci.yml` was not run on GitHub (YAML syntax correct; `actionlint` unavailable).
- `shellcheck` unavailable — only `bash -n` was checked.
- UE commands `stat ...` and the flags `-ExecCmds="Automation RunTests"` were not verified in the installed engine; UAT BuildGraph, UnrealInsights, and Gauntlet exist locally.
- License compliance is a technical inventory, not a legal review.
- Known upstream issues (CCGS #128, #131, #133) — closed or about an upstream version; they were not reproduced locally.
- The `toolchain` registry enforces the producer cooperatively (variable `CCGS_AGENT`), not cryptographically.
- dev.epicgames.com page slugs (UE 5.7): 21 of 49 used in docs/engine-reference do not return the target page, only the documentation root (for example `upgrading-projects-to-newer-versions-of-unreal-engine`, `ai-in-unreal-engine`, `rpcs-in-unreal-engine`, `animation-in-unreal-engine`, `deprecated-and-removed-features`, `commonui-*`, `pcg-quick-start-in-unreal-engine`, `umg-ui-designer-for-unreal-engine`, `geometry-scripting-in-unreal-engine`, `openxr-in-unreal-engine`...). They need a manual check (the slug is probably different on 5.7).
- Newer action versions exist (checkout v6/v7, setup-python v6); the major versions used so far (v4, v5) were pinned — the decision to bump them belongs to the user.
- `deny` rules with no space before `*` were left on purpose (a wider match = safer). The `validate-commit.sh` hook still splits `assets/...` paths on whitespace in the raw command text (a path with a space in the command may be checked only in part).
- Format v1.2 (hierarchy.json, toolchain.json) was not changed — the spec is unchanged.
