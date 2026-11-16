# Upstream sync: Claude Code Game Studios v1.3.0 (2026-11-16)

Base framework: Donchitos/Claude-Code-Game-Studios (MIT, `LICENSE`). This kit was forked at v1.1.3 and has since been
heavily changed (UE 5.7.4/5.8.4 pins, locks, team system, AAA tools). The sync is **selective**, not a merge.

## Method

For every file upstream changed between `v1.1.3` and `v1.3.0` (686 files), the kit's copy was compared with upstream
`v1.1.3` (line endings ignored):

- 116 files were never modified by this kit; 178 were modified by this kit; 352 are new upstream and 143 were deleted
  or renamed upstream (mostly the web "make me a game" route and the `studio-tests/` rename).
- Taken now: the hook and helper-script files the kit never modified, whose v1.3.0 version only calls helpers that exist
  here (`hook_warn`, `session_state_enabled` in `.claude/hooks/yaml-helper.sh`) and names no missing path.
- Not taken: `migrate-v1-config.sh` (needs `yaml_str`/`yaml_list`/`yaml_num`, which this kit's `yaml-helper.sh` does not
  have); the web prototype route, `studio-tests/` rename, templates and skill text (they reference upstream-only skills,
  folders and Godot 4.7 material and would break this kit's link and engine-line checks). Those need a per-file review.

## Files updated to upstream v1.3.0 (commit `abc0de7`)

- `.claude/hooks/log-agent-stop.sh`
- `.claude/hooks/log-agent.sh`
- `.claude/hooks/log-instructions.sh`
- `.claude/hooks/notify.sh`
- `.claude/hooks/session-stop.sh`
- `.claude/hooks/validate-push.sh`
- `.claude/hooks/validate-skill-change.sh`
- `.claude/scripts/adr-dep-graph.sh`
- `.claude/scripts/artifact-check.sh`
- `.claude/scripts/gdd-structure-check.sh`
- `.claude/scripts/review-receipts.sh`
- `.claude/scripts/review-scope.sh`
- `.claude/scripts/rotate-session-state.sh`
- `.claude/scripts/story-status.sh`

## Still open

- 101 other unmodified upstream files (docs, templates, skill references) - review per file against UE focus.
- 178 files changed on both sides - three-way review needed; keep this kit's hardening and UE pins.
- `framework.version` in `project.yaml` stays `1.1.3` until the remaining review is done.

- `.claude/hooks/pre-compact.sh` was tried at v1.3.0 and reverted: the upstream version drops our CRLF/Polish-path TODO detection (`tools/test_repo_integrity.py::BashQuoting`). Kept at the CCGS version.
