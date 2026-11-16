# Install

Requirements: Python 3.8+, Git, Claude Code (installed from Anthropic, unmodified), Unreal Engine 5.7 for engine work.
Windows: Git for Windows (bash) is required for the hooks.

## New project
1. Unpack the release zip; verify: compare the SHA-256 of the zip with the line in `SHA256SUMS`
   (PowerShell: `Get-FileHash <zip> -Algorithm SHA256`; Linux/macOS: `sha256sum -c SHA256SUMS`).
2. Open the folder in Claude Code. Run `/start`.
3. `python tools/team.py validate` should print `0 error(s)`.

## Existing project
`python tools/team-init.py --target <project> --dry-run`, then without `--dry-run`. Re-running changes nothing.
It adds the team tree, hooks, and a `.gitignore` block (`# team system runtime state`).

## Self-test
`python tools/test_team.py`, `test_locks.py`, `test_toolchain.py`, `test_third_party_check.py`, `test_repo_integrity.py`, `test_release.py`.

## Uninstall
Remove the added folders (`production/`, `tools/`, `.claude/`) from your project; nothing else is modified outside them
(`settings.json` and `.gitignore` keep `.bak-team-init` backups when changed).

Instalacja po polsku: rozpakuj zip, sprawdz SHA-256, otworz folder w Claude Code, `/start`, `python tools/team.py validate`.
