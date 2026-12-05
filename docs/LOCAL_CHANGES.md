# LOCAL_CHANGES — local changes relative to upstream 1.1.3 (Godot)

Goal: after an upstream update (`UPGRADING.md`), recreate the overlay. Everything below is an addition or an explicitly described modification.

| Layer | Files | How to recreate |
|---|---|---|
| Unity disabled | `_wylaczone_agenci/` | stays outside the directory; this edition has no Godot tree |
| Knowledge skills | `docs/UE_SKILLS_IMPORTED.md`, `docs/third-party-licenses/` | copy the directories (they do not collide with upstream) |
| Team | module `dziennik-prac` (`DZIENNIK_PRAC_modul.zip`): `tools/`, 7 skills, 2 hooks, a rule; `production/team/hierarchy.json` (our own) | `bash install.sh <project>`; then `python tools/team-init.py`; merge hook entries in `settings.json` |
| Position section in agents | block `<!-- DZIENNIK-PRACY:BEGIN/END -->` in 44 agent files | generated from hierarchy.json — recreate after a merge |
| Security | `.claude/hooks/guard-paths.*`, `.claude/security/protected-paths.txt`, skill `safe-delete`, `deny`/`allow` in `settings.json`, `tests/security/` | copy + merge `settings.json` (PreToolUse guard-paths entry first) |
| Language | `.claude/rules/polish.md`, sections in `CLAUDE.md` | copy |
| Skill tests | entries in `catalog.yaml` (gd-*, team, safe-delete), specifications in `skills/utility/` and `skills/reference/` | merge the catalog |

Overlay tests: `python tools/test_locks.py && python tools/test_team_flow.py && python tests/security/test_guard_paths.py`.
