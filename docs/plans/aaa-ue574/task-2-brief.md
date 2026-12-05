# Stage 2 — Separate Blueprint / ABP compile report
> Part of the plan `PLAN_ROZWOJU_AAA_UE_5_7_4.md` (CCGS root). Rules R1–R8 and the isolation from point 1 of the plan apply: work in `<SCRATCH>\CCGS_AAA_20261107\work\`, sync to the desktop only when the SHA matches `BASELINE_MANIFEST.json`, no git add/commit/reset/stash, no integration tool from specification 24, no disks or personal projects of the owner. Verdicts and exit codes: 0 PASS, 1 FAIL, 2 usage error, 3 NOT ASSESSED. Every missing piece of data blocks that specific test; it is never PASS.

## Goal
A readable report of "which Blueprints/ABPs do not compile and why", independent of packaging. BuildCookRun compiles BPs during cook, but it does not give such a report (gap G2). A real-world example: `ABP_ExampleHero` (missing skeleton, nonexistent Mover functions). That asset is NOT used as a fixture.

## Preliminary block
The name and flags of the BP compile commandlet are not confirmed in any source of this session. Step 1 must establish them from the install: `Select-String` in `<UE_ROOT>\Engine\Source\Editor\UnrealEd\` for `Commandlet` and `CompileAllBlueprints`. If nothing is there, the stage ends blocked, and the skill describes only the manual procedure in the editor.

## Files
- Create: `tools/ue_bp_compile_report.py`, `tools/test_ue_bp_compile_report.py`, `tools/fixtures/aaa_ue574/bp_*.log`.
- Change: `.claude/skills/ue-build-package/SKILL.md` (new step "1b. Blueprint compile report" before Package).

## Interface
`python tools/ue_bp_compile_report.py run --uproject <p> [--ue-root] [--dry-run] [--allow-project]` and `parse --log <file> [--json]`.
Parse output: a list {asset, severity, message} and a verdict. The same engine, protection, and code rules as in stage 1. Split the shared logic (engine resolution, path protection) into `tools/ue_cmd_common.py` with a test `tools/test_ue_cmd_common.py`, and rewire stage 1 onto it while keeping its tests.

## Steps
1. Establish the commandlet and flags in the install. Record the result in the register with the exact source-file path.
2. RED/GREEN: CLI dry-run, missing engine, path protection.
3. Calibration on a fixture: a copy of the stage 1 fixture plus ONE test BP with a deliberate error (for example a call to a deleted function). Logs: `bp_pass.log` and `bp_fail.log`.
4. RED/GREEN parse: the list contains the test BP with severity Error; a clean log gives PASS; a truncated log gives NOT ASSESSED.
5. Skill + review + sync.

## Acceptance
A fixture with a faulty BP = FAIL with the asset name; a clean one = PASS. A run on the P.P. project only on a separate user order, with `--allow-project`, with the editor closed. Remember: `-NullRHI` can still write to the DDC and `Saved/`.
