# CCGS currency (allowlist, pins, roster)

**Owner:** `technical-director` (web research, then optional structure UPDATE, then START).

**Launch:** `python tools/td_launch.py allow-start` must exit 0 before `/start` or desk START.
Research: `python tools/td_launch.py research --by technical-director --notes "..." --source URL`.
Update: `python tools/td_launch.py update --by technical-director --kind none|applied`.

**Command:** `python tools/ccgs_currency.py` (optional `--write-status`).

This is the dated gate for “is the Unreal allowlist still the kit?”. It does **not**
claim that every skill Automation test has been run.

| Item | Rule |
|---|---|
| Pins | UE 5.7.4 and UE 5.8.4, one line per project |
| Plugins in use | 39 names in `project.yaml` `engine_plugins` (same in `production/toolchain.json`) |
| Presence | Each name has a `.uplugin` on both installed trees |
| Flags | `IsBetaVersion` / `IsExperimentalVersion` must match `docs/WYMAGANIA-CCGS-UE-AAA.md` |
| Source digest | `python tools/ue_plugin_fingerprint.py` vs `tools/ue_plugin_fingerprints.json` |
| Agents | 39 files in `.claude/agents/` |
| Algorithms | 12 seats in `production/team/algorithm-seats.json` and `studio-gui/algorithms.js` |
| Skill index | Agents pass `--allowlist`. A catalog skill whose `plugin` is outside the expanded allowlist is **not CCGS core** (Fab / study). It is not loaded for game work. |
| Skill execution | NOT ASSESSED until a test log / exit code exists (`docs/WYMAGANIA-CCGS-UE-AAA.md` DoD) |
| Open gaps | GAP-002 UnrealClaude `EngineVersion` 5.7.0; GAP-003 Geopogo; GAP-004 Blender login; GAP-005 UnrealMCP vs 5.8; GAP-006 Character Skills handbook |

Install paths stay in `project.local.yaml`. This file stores none.

**WGL training DB:** `python tools/wgl_bridge.py sync` writes allowlisted overlap to `production/wgl-sync/` (`docs/WGL-BRIDGE.md`). Do not copy the WGL tree, Polish prompts, or Engine source. Off-allowlist Oko cards stay study-only (`--all`).

Last structural recheck: **2026-12-05** (`tools/ue_plugin_status.json` after `--write-status`).
