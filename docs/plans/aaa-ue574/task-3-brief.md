# Stage 3 — Performance-budget configuration and measurements
> Part of the plan `PLAN_ROZWOJU_AAA_UE_5_7_4.md` (CCGS root). Rules R1–R8 and the isolation from point 1 of the plan apply: work in `<SCRATCH>\CCGS_AAA_20261107\work\`, sync to the desktop only when the SHA matches `BASELINE_MANIFEST.json`, no git add/commit/reset/stash, no integration tool from specification 24, no disks or personal projects of the owner. Verdicts and exit codes: 0 PASS, 1 FAIL, 2 usage error, 3 NOT ASSESSED. Every missing piece of data blocks that specific test; it is never PASS.

## Facts
`tools/agent_mech.py:125` already reads `performance.target_framerate|frame_budget_ms|draw_call_limit|memory_ceiling_mb`. The values are missing in `project.yaml` (which has status `M`, meaning user changes: edit only when the SHA matches) and a CSV measurement is missing.

## Files
- Change: `project.yaml`. Add an INACTIVE, commented example block `# performance_profile_example (opt-in, NOT APPROVED): ...` for RTX 3060 12 GB / i7-7700K / 32 GB RAM, with the note "values for the user to approve". Do NOT add an active `performance:` section. Check first in `.claude/docs/effects-map.md` (lines 137, 1550–1600, 2408) whether a comment or a new key breaks the contract (`yaml-helper.sh`, `agent_mech.py`).
- Create: `tools/perf_csv_check.py`, `tools/test_perf_csv_check.py`, `tools/fixtures/aaa_ue574/perf_*.csv`.
- Change: `.claude/skills/ue-insights-profile/SKILL.md` (CSV step), `.claude/skills/perf-profile/SKILL.md` (status M: only when the SHA matches).

## Interface
`python tools/perf_csv_check.py --csv <file> [--project-yaml project.yaml] [--map <csv_column>=<budget_key>]...`
- Budgets come from the active `performance:` section (the same 4 keys, the same min/max direction as `agent_mech.BUDGETS`; import the constant, do not copy it).
- A missing section or key gives `NOT ASSESSED - no budget` for that indicator (code 3 when none were assessed).
- A missing CSV column gives NOT ASSESSED for the indicator. The column-to-budget mapping comes from a real CSV (step 2); column names are not guessed.
- Statistics: report mean, p95, and max per indicator. The verdict is counted from p95 (this is a proposal to approve; record it in the skill).

## Steps
1. RED/GREEN on a synthetic CSV with explicitly named test columns and `--map`: no budget gives 3; an overrun gives 1; staying inside gives 0; a missing column gives NOT ASSESSED.
2. Calibration (requires UE): a Development build of the stage 1 fixture, run with the CSV Profiler (`CsvProfile Start/Stop` or a startup flag; check the flags in the install). Put the real column names into the skill and the default mapping. Without UE: blocked.
3. Skills: the measurement procedure, where the CSV lives (`Saved/Profiling/CSV`, check in the install), and PerfReportTool (check the path in the install).

## Sources
CSV: the main official EN page was not found (404). Use the Epic snippet https://dev.epicgames.com/community/snippets/9gGE/unreal-engine-add-a-custom-csv-stat and verification in the install. Insights: the existing skill `ue-insights-profile`.

## Acceptance
Tests green. No active thresholds in `project.yaml` until the user writes them. A result on the user's hardware = NOT ASSESSED until there is a real CSV from a Development or Test build (PIE does not count).
