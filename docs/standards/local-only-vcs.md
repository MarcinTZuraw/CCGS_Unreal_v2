# Version control and tests (owner decision)

Status: binding for every agent and skill in this kit.

- **Single kit tree.** All CCGS edits land in this repository folder only.
  Do not copy the kit to another drive, do not clone a second CCGS tree, and
  do not rsync/robocopy the repo to other volumes or network shares. The
  Unreal `.uproject` may sit in a neighbouring folder; engine installs stay
  on paths in gitignored `project.local.yaml` and are not a copy of this kit.
  Presentation files outside this folder are not a second kit.
- **No personal paths in tracked files.** Do not write home directories
  (`C:\Users\<name>\...`, `/Users/<name>/...`) or machine-specific asset
  volumes into docs, skills, or examples. Bind engines and WGL in
  `project.local.yaml` (gitignored). Examples use placeholders such as
  `<WGL Szkolenie folder>`.
- **GitHub is allowed for this edition (owner decision 2026-12-05).** The
  owner may create a public or private GitHub repository and push this tree.
  Prepare with `docs/GITHUB-PUBLISH.md` and
  `python tools/sanitize_for_github.py --mode tracked --json`.
- **Agents still do not publish.** Unless the owner asks in that session:
  no `git remote add`, no `git push`, no `gh`, no GitHub API writes, no
  commits. Integrate locally with branches and `git merge`; mark releases
  with local tags until the owner pushes.
- **Tests run locally.** Kit tool tests:
  `python -m unittest discover -s tools -p "test_*.py"` (from the repo root).
  Also: `python tools/team.py validate`, `python tools/toolchain.py validate`,
  `python tools/third_party_check.py`. Unreal Automation tests run locally
  with `UnrealEditor-Cmd` as described in `docs/standards/ci-cd.md` (only
  when the owner starts them).
- `.github/workflows/ci.yml` is a **template**. Enabling GitHub Actions after
  publish is an owner choice. Gates still pass on local tests
  (`tools/test_*.py` or `tests/**`); they do not require a live workflow.
  `python tools/agent_mech.py ci-check` reports the local test command
  (`commands.test` of `project.yaml`, else the unittest command above).
- The guard hooks and `permissions.deny` entries that block `git push --force`
  stay in place as a safety net.
