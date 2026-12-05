# CCGS_Unreal – Unreal Engine-only variant

Standalone CCGS 1.1.3 for Unreal Engine 5.7 / 5.8 (5.7.4 and 5.8.4, see `docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md`) with the team system (work journal, file locks, hierarchy). No ties to any project on this computer. The `.git` folder was copied together with the history. Generated files `production/qa/evidence` were omitted.
`.claude/settings.local.json`: in this copy `Bash(git *)` was replaced with `git status *`, `git diff *`, `git log *`.

## Outside the active roster
- Unity agents stay disabled in `_wylaczone_agenci/` and are not in the catalog.
- This edition runs only on Unreal Engine 5.7.4 and 5.8.4. It does not contain the Godot tree.
- Corrected references (CLAUDE.md engine-version import -> unreal, agent-roster, quick-start, model-tiers, README, WORKFLOW-GUIDE, skills code-review/design-review/team-audio/team-combat/team-ui/dev-story/architecture-*, counts 49 -> 39).
- Hook scripts and `/setup-engine` were not touched (multi-engine branches remain in them – harmless).

## Updates
This edition is local. It does not add a remote repository and does not pull changes from an internet account. Compare with another copy on disk.

## Restore
Move the contents of `_wylaczone_agenci/` back onto the same paths (for example `Move-Item _wylaczone_agenci\.claude\agents\* .claude\agents\`), or `git restore .` for tracked files (note: that also reverts your changes in tracked files, for example project.yaml – restore selectively). Revert text edits with `git diff` / `git checkout -- <file>`.

## CCGS_Unreal_v2 (2026-10-18)
Copy of `CCGS_Unreal` with added: team system (`docs/TEAM-SYSTEM.md`, spec `docs/TEAM-SYSTEM-SPEC.md`: agent workspaces, journal, file locks, handoffs, reviews, gaps, previous-day memory),
7 system skills and 17 Unreal 5.7 skills (`docs/UNREAL-SKILLS.md`), 2 hooks (`team-start.sh`, `lock-guard.sh`), `tools/{locks,team,team-init}.py`, `THIRD_PARTY_NOTICES.md`.
Counts for this edition: 39 agents, 557 skills (109 slash commands). The numbers 98 and 100 below are the 2026-10-18 state, not the current roster.
Counts: 39 agents, 98 skills (after v1.2: 100), 14 hooks. Original `CCGS_Unreal` unchanged. Adding the system to another project: `python tools/team-init.py --target <folder> --patch-agents`.

## Windows: Git Bash
Hooks (`.claude/hooks/*.sh`) require bash. On Windows install Git for Windows (Git Bash) or set the environment variable `CLAUDE_CODE_GIT_BASH_PATH` to the full path of `bash.exe` (for example `C:\Program Files\Git\bin\bash.exe`).

## Hooking programs up to assets (v1.2, 2026-10-18)
Added `production/toolchain.json`, `tools/toolchain.py` (+ `test_toolchain.py`), rule `.claude/rules/toolchain-protocol.md`, skills `/toolchain-setup` and `/toolchain-check`, and the `tools` field in `hierarchy.json`. An agent does not start asset work until the producer hooks up the program and confirms login (`toolchain.py require` -> code 3). A paid or free program is not a blocker (reminder only). **UE note:** Unreal is more demanding (Blender/Maya + FBX/glTF export, Substance, Quixel/Fab) – but the standard is the same as in Godot. Description: `docs/TEAM-SYSTEM.md`, format: `docs/TEAM-SYSTEM-SPEC.md` section 17.
Counts after the 2026-10-18 change: 39 agents, 100 skills. The current roster is in the line at the top of this section.
