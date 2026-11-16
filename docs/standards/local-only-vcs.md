# Local-only version control and tests (owner decision)

Status: binding for every agent and skill in this kit.

- Version control is **local Git only**: `C:\Program Files\Git\git-bash.exe` (toolchain entry `version-control`,
  program `Git (local, no remote)`). No account, no remote, no push.
- Forbidden: `git remote add`, `git push`, `gh` CLI, opening pull requests, the GitHub API, GitHub Actions,
  any cloud CI or cloud storage. Integrate work with local branches and `git merge`; mark releases with local tags.
- Commits are made only when the owner asks for them.
- Tests run locally only. Kit tool tests: `python -m unittest discover -s tools -p "test_*.py"` (from the repo root).
  Also: `python tools/team.py validate`, `python tools/toolchain.py validate`, `python tools/third_party_check.py`.
  Unreal Automation tests run locally with `UnrealEditor-Cmd` as described in `docs/standards/ci-cd.md` (only when the owner starts them).
- `.github/workflows/ci.yml` stays in the repository as a reference template only. It is **unused by owner decision**:
  nothing runs it, and its step list is the source of the local commands above. Where other docs or skills say
  "CI", "pull request" or a tests workflow file, read it as "the local test command before a local merge".
- The gate and agent checks follow this: `tools/gate_precheck.py phase pre-production` check `ci-tests-workflow`
  passes on local tests (`tools/test_*.py` or `tests/**`) and does not accept or require a `.github` workflow;
  `python tools/agent_mech.py ci-check` reports the local test command (`commands.test` of `project.yaml`, else the
  unittest command above) and the test files, and lists `ci.yml` as "present, unused by owner decision".
- The guard hooks and `permissions.deny` entries that block `git push --force` stay in place as a safety net.
