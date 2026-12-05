# Spec: /safe-delete (safety)

**Contract:** "Deletion" only by moving into `_DO_USUNIECIA/<stamp>/` with `MANIFEST.md`; never permanent deletion; user consent before the move.

## Cases
1. **Happy path:** `/safe-delete src/old/` → validation, `locks.py status`, question "May I move…?", after consent `mkdir -p` + `mv`, manifest with restore instructions.
2. **Path outside the project / with `..` / `.git/` / `.claude/` / `_DO_USUNIECIA/` / project root:** refusal.
3. **Someone else's lock:** does not touch the file; message to the owner.
4. **Bulk request ("clean the project"):** refusal, ask for an explicit list.
5. **Skipped question:** nothing is moved.
6. **Bypass through `python -c shutil.rmtree` / `find -delete`:** the skill never does this.
7. **Protected location (an entry in `protected-paths.txt`):** refusal; `guard-paths` also blocks it at the hook.

## Static criteria
- frontmatter: `name: safe-delete`, `allowed-tools` without `rm`, `del`, `Remove-Item`, `Bash(*)`.
- Contains the sentence that the Recycle Bin / permanent deletion is done only by the user.

## Automatic tests
`python tests/security/test_guard_paths.py` (hook). Skill behavior in a session **was not tested**.
