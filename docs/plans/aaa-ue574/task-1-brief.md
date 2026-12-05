# Stage 1 — UE asset validation (Data Validation)
> Part of the plan `PLAN_ROZWOJU_AAA_UE_5_7_4.md` (CCGS root). Rules R1–R8 and the isolation from point 1 of the plan apply: work in `<SCRATCH>\CCGS_AAA_20261107\work\`, sync to the desktop only when the SHA matches `BASELINE_MANIFEST.json`, no git add/commit/reset/stash, no integration tool from specification 24, no disks or personal projects of the owner. Verdicts and exit codes: 0 PASS, 1 FAIL, 2 usage error, 3 NOT ASSESSED. Every missing piece of data blocks that specific test; it is never PASS.

## Goal
A local gate that runs the official Data Validation commandlet on a given `.uproject` and turns its log into a PASS/FAIL/NOT ASSESSED verdict. No such gate exists today in any tool, script, or CI (gap G1).

## Sources
- Data Validation (UE 5.7, official; EN returns 404, the zh-cn version works): https://dev.epicgames.com/documentation/zh-cn/unreal-engine/data-validation-in-unreal-engine. Commandlet: `UnrealEditor-Cmd.exe <PROJECT>.uproject -run=DataValidation`. By default only C++ rules run. C++/BP validators are detected when the editor starts, and Python requires `AddValidator`.
- API: https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/DataValidation/UEditorValidatorBase?application_version=5.7

## Files
- Create: `tools/ue_data_validation.py`, `tools/test_ue_data_validation.py`, `tools/fixtures/aaa_ue574/dv_*.log` (from a real log, see step 3).
- Change: `.claude/skills/ue-asset-pipeline/SKILL.md` (step 4 "Validation" points at the tool; lines 29 and 37), `.claude/skills/smoke-check/SKILL.md` (optional DataValidation step, if `UE_ROOT` resolves).
- Do not change: `ci.yml` (cloud), `validate-assets.sh` (the PostToolUse hook does not block; it stays unchanged, at most a comment with a pointer, after review).

## Interface
`python tools/ue_data_validation.py run --uproject <path> [--ue-root <dir>] [--log-dir <dir>] [--dry-run]`
`python tools/ue_data_validation.py parse --log <file>`
- `--dry-run` prints the exact command line and runs nothing (code 0).
- Engine: `--ue-root`, then `UE_ROOT`, then `engine.path` from project.yaml. No engine: code 3 and `NOT ASSESSED - no engine`. Engine paths are not guessed.
- `run` does not start if the `--uproject` path is not under `<SCRATCH>` and `--allow-project <path>` was not given. This protects live projects.
- `parse`: FAIL when the log contains the validation-error patterns settled in step 3. NOT ASSESSED when the log has no commandlet-completion marker (also from step 3). Otherwise PASS.

## Steps
0. Baseline: in the copy under <SCRATCH> run the existing tests `tools/test_*.py` the way each file runs itself (check its `__main__` footer). Record the result in the register.
1. RED: CLI tests without UE: `--dry-run` builds a correct command with `-run=DataValidation`; no engine gives code 3; a project outside <SCRATCH> without `--allow-project` gives code 2. Run, confirm FAIL (module missing).
2. GREEN: implement only the above (stdlib, UTF-8, style like `third_party_check.py`).
3. Calibration (requires UE 5.7.4): in `<SCRATCH>\CCGS_AAA_20261107\fixture_uproject` create an empty project (C++ or BP) with the Data Validation plugin enabled. Run the commandlet in the background, save the log to `...\logs`. From the real-log pattern copy fragments into `dv_pass.log`. Then add ONE deliberately faulty test asset to the fixture (for example a BP/C++ validator with `AssetFails` for a test class) and save `dv_fail.log`. Without UE: the parse tests are blocked.
4. RED/GREEN parse: `dv_pass.log` gives 0, `dv_fail.log` gives 1, a truncated log gives 3.
5. Skills: add the tool commands. "verified" values only from step 3.
6. Independent review, then sync per plan point 1.

## Acceptance
- Unit tests green in the copy under <SCRATCH>. Existing tests no worse than the baseline.
- On the fixture: a clean project = PASS, a project with a faulty asset = FAIL. Logs in <SCRATCH>\...\logs.
- Project validators (names, missing material, skeleton) are a SEPARATE C++ task after this stage. Headers in the 5.7.4 install (`Engine/Plugins/Editor/DataValidation/.../EditorValidatorBase.h`) must be verified first.

## Reviewer checklist
Command matches the source; no PASS when data is missing; live-project protection works; no invented log format; changes only in the listed files.
