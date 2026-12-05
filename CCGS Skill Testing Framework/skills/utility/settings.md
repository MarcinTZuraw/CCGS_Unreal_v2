# Spec: /settings (project configuration)

**Contract:** Read the effective (merged) configuration or change a value: `project.yaml` (team, committed) or `project.local.yaml` (local, in `.gitignore`). A write to `project.yaml` is a `schema_changes` decision and needs confirmation even in `autonomous` mode.

## Cases
1. **`/settings` (no arguments):** view of the whole (Phase 2), no write.
2. **`/settings <key>`:** value of one key (Phase 3), no write.
3. **`/settings <key>=<value>`:** write to `project.yaml` after consent (Phase 4).
4. **`/settings --local <key>=<value>`:** write to `project.local.yaml` (Phase 5).
5. **Empty key or value (`=foo`, `key=`, including with `--local`):** does not write; shows usage (Phase 6).
6. **Unknown argument form:** usage (Phase 6).
7. **Confirmation refused:** file unchanged.
8. **Key `performance.*`:** write only after explicit consent; budget values come from the user (`docs/standards/performance-budgets.md`).

## Static criteria
- frontmatter: `name: settings`, `user-invocable: true`, `allowed-tools` contains `AskUserQuestion`.
- Describes all four call forms and validation of empty operands.

## Automatic tests
None (the skill uses `yaml-helper.sh`). Behavior in a session **was not tested**.
