# Directory Structure

```text
/
├── CLAUDE.md                    # Master configuration
├── project.yaml                 # Machine-readable project config — engine, modes, stage (source of truth)
├── .claude/                     # Agent definitions, skills, hooks, rules, docs
├── <code root>/                 # Game source code — THE PATH IS ENGINE-SPECIFIC, see below
├── assets/                      # Game assets (art, audio, vfx, shaders, data)
├── design/                      # Game design documents (gdd, narrative, levels, balance)
├── docs/                        # Technical documentation (architecture, api, postmortems)
│   └── engine-reference/        # Curated engine API snapshots (version-pinned)
├── tests/                       # Game test suites (unit, integration, performance, playtest)
├── tools/                       # Build and pipeline tools (ci, build, asset-pipeline, wgl_bridge)
├── prototypes/                  # Throwaway prototypes (outside the code root)
├── production/                  # Production management (sprints, milestones, releases)
│   ├── session-state/           # Ephemeral session state (active.md — gitignored)
│   ├── session-logs/            # Session audit trail (gitignored)
│   └── wgl-sync/                # Allowlisted WGL snapshot (Oko identifiers, licences)
└── CCGS Skill Testing Framework/ # QA for the skills/agents themselves — /skill-test, /skill-improve
```

Team system (`docs/TEAM-SYSTEM-SPEC.md`) adds under `production/`: `team/<agent>/` (workspaces + `hierarchy.json`),
`journal/` (daily work journal), `locks/` (file-lock registry, ignored by git), `handoffs/`, `reviews/`, `gaps/`,
`memory/previous-day.md`; and `tools/locks.py`, `tools/team.py`, `tools/team-init.py`.

## The code root (Unreal-only kit)

This variant is Unreal Engine 5.7.4 / 5.8.4 only. UnrealBuildTool discovers modules
under `Source/`; content lives in `Content/`. A module elsewhere is not built.
Automation tests that UBT must compile live under `Source/<Module>/Private/Tests/`.
Godot `src/` and Unity `Assets/` rows are not this kit.
