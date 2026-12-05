# CCGS development plan for UE → UE 5.7.4 (AAA direction)

> User order (project owner, 2026-11-07): "save all of this in a file in CCGS and carry out every step in order".
> For the implementer: each stage has its own brief in `docs/plans/aaa-ue574/task-N-brief.md`. There is no need to read the chat history.
> Plan status (update 2026-11-07 08:31 UTC+1, PC clock): all 5 areas have delivered programs and instructions. Stages 1/2: diagnostics and metadata checking, without quality/compilation PASS. Stage 3: assessment of the delivered CSV in the stated scope, without active budgets. Stage 4: `--assets` verified by CLI on fixtures (PASS/FAIL/NOT ASSESSED), legal verdict NOT ASSESSED. Stage 5: experimental static-fixture import library, manual opt-in, UE 5.7.4/Windows runtime NOT VERIFIED. Full stage 5 OPEN. Gaps for UE/PerfReportTool/thresholds/quality PASS in stages 1–3 remain OPEN. The AAA whole is NOT finished. Summary for the user: `docs/plans/aaa-ue574/WYNIK_WDROZENIA.md`.

## 0. Baseline (2026-11-07, ~04:55 GMT)
- Repo: `<REPO>`, branch `main`, HEAD `be8993bbc5a1f016bc770b2846ce06272d284526`.
- The working tree is VERY dirty: 574 entries in `git status`. Almost all of `tools/`, the `ue-*` skills, `ci.yml`, and `docs/THIRD_PARTY_INVENTORY.md` are UNTRACKED (`??`). `project.yaml`, `.gitignore`, `validate-assets.sh`, `perf-profile`, `smoke-check`, and `setup-engine/.../5.5-project-yaml.md` are modified (`M`). This is the user's work; it must not be touched.
- Snapshots: `<SCRATCH>\CCGS_AAA_20261107\BASELINE_HEAD.txt`, `BASELINE_GIT_STATUS.txt`, `BASELINE_MANIFEST.json` (SHA256 + size + mtime of the 16 files the stages may touch).
- Python on the PC: 3.14.6 (`python`; the `py` launcher is absent).
- Locks: `production/locks/` contains only `.gitkeep` (no active locks at the time of writing).

## 1. Isolation — decision (UPDATED 2026-11-07 06:15 UTC+1; replaces the version from ~04:55 GMT)
**History:** a working copy on `<SCRATCH>\CCGS_AAA_20261107\work\` was planned at first. That variant is WITHDRAWN. Writes to `<SCRATCH>\...\work\tools\` and reads of the copy on <SCRATCH> and of UE headers in `C:\Program Files` were rejected by access control. Those operations are not retried by any other route. No new operations on <SCRATCH> and no tests on the PC in temporary C: directories. The `BASELINE_*` snapshots written earlier on <SCRATCH> stay as a historical record and are no longer part of the flow.
**Note for the briefs:** every mention of work in `<SCRATCH>\...\work\`, and of fixtures and logs on <SCRATCH>, in `task-1…5-brief.md` is OUT OF DATE. This section applies.

**Current model:**
1. New scripts and tests are created and tested only in an isolated execution environment (Linux), without copying the user's repo. Stage 1: execution working directory `/workspace/ccgs-aaa-stage1`. We share only our new code; we do not send the user's files.
2. After an independent review, finished files go only into this folder: `<REPO>`. This is not a move onto <SCRATCH> and it does not widen the approved locations.
3. By default we publish only NEW files (for example `tools/ue_data_validation.py` and its test). The user's existing files and skills (status `M`/`??`) stay UNCHANGED until the original-protection from item 1a is confirmed.
4. Prohibitions unchanged: no `git add -A`, reset, stash, clean, or checkout of files. No commits without a separate request. No GitHub/cloud and no running CI. Files `.bak`, `VERSION`, and `framework.version` stay untouched.
5. Locks: before a write `python tools/locks.py acquire <path> --owner tools-programmer --task aaa-ue574-<stage> --ttl 30`, after the write `release`. Note from `--help`: without a caller identity (`CCGS_AGENT`) the guard is advisory only.

### 1a. Protecting originals with local Git (PROPOSAL — nothing has been done yet)
Repo state at the update: branch `main`, HEAD `be8993bbc5a1f016bc770b2846ce06272d284526`, 574 entries in `git status` (state from ~04:55 GMT; measure again before publication).
Before the first change to an EXISTING file (does not apply to new files):
1. Write to the register (item 5): `git branch --show-current`, `git rev-parse HEAD`, `git status --porcelain=v1 --untracked-files=all | Measure-Object`, and the status of the specific file.
2. Snapshot of the original without a commit: `git hash-object -w --no-filters -- <file>`. It stores the exact bytes as a blob in the repo's local object database in CCGS. It does not change the index or HEAD. Write the printed blob SHA-1 into the register together with the file's SHA256.
3. Restoring a specific file: `git cat-file blob <sha> > <file>`. Run it from Git Bash or `cmd /c`, NOT through PowerShell redirection (it changes the byte encoding). Check: SHA256 after restore = SHA256 from the register.
4. Limit: a blob not attached to a commit is an unreachable object and may be removed by `git gc`/`git prune` (the default `gc.pruneExpire` window is about 2 weeks). The snapshot is therefore short-term protection: the restore must be verified right after publication, and the register must be checked before `git gc`.
5. Optional branch isolation (we do NOT create it now): `git switch -c aaa-ue574` keeps the working tree, the index, and untracked files, does not move `main`, and does not require a commit of someone else's work. Risk: it changes the active branch for everyone working in this folder (for example another agent or an editor), and every commit must have an explicit file list. Return: `git switch main` (with the same working tree). Create the branch only on a separate order.
6. If the snapshot from step 2 cannot be made with the approved tools on this path, the user's existing files stay unchanged, and we publish only new files after review. Changes to existing skills (`ue-asset-pipeline`, `smoke-check`, and so on) then wait as a description of the proposed diff.

**Safety assessment against the old plan:** publishing new files into the CCGS folder does not overwrite the user's work and does not require <SCRATCH>. Changing existing files is safe only with the snapshot from 1a and a SHA256 check immediately before the write (if the file changed since it was read: STOP).

## 2. Audit result (corrected — only these facts are the basis)
Exists:
- `.github/workflows/ci.yml` lines 55–84: `RunUAT BuildCookRun` and `Automation RunTests Project -nullrhi` with exit on a code ≠0. We do NOT run this CI (cloud); local equivalents are in `scripts/test-run.sh:250` and `setup-engine/references/5.5-project-yaml.md:381–413`.
- `tools/agent_mech.py:125` `BUDGETS` reads `performance.target_framerate|frame_budget_ms|draw_call_limit|memory_ceiling_mb`. Those keys are also used by `perf-profile`, `gate-check`, `team-polish`, and `scripts/migrate-v1-config.sh`. `project.yaml` has no `performance:` section.
- `tools/third_party_check.py`: licenses and inventory only for `Plugins/*` and `Source/ThirdParty/*`; codes 0/1/2.
- `step.py:178–182` and `team.py:459` load agents exactly as `.claude/agents/<name>.md`, so those tools do not take `.bak`. Claude Code host loader: not verified.
Gaps (in the searched scope `tools`, `.claude`, `.github`, `CCGS Skill Testing Framework`, `scripts`):
- G1 (global): no `-run=DataValidation` and no `.uasset` validation gate of any kind.
- G2 (global): no separate Blueprint/ABP compilation report (BuildCookRun compiles during cook, but it does not give a readable BP report).
- L3 (local): `validate-assets.sh` lines 84–109 checks only JSON in `Data/` for `Content/`. This is a PostToolUse hook, which by nature does not block.
- L4 (local): provenance does not cover `Content/` or `SourceArt/`.
- L5 (partial): budgets are in the code, but there are no values and no CSV measurement (`csvprofile` = 0 hits).
- L6: Interchange does not appear in any skill.
Inconsistency to explain (not a bug): `VERSION`=1.2.0, while `project.yaml framework.version`=1.1.3.

## 3. Shared rules (they apply to every stage)
- R1 TDD: first a test that fails for the expected reason, then the minimal implementation, then green. Record the RED and GREEN result (command, exit code, last lines) in the register (item 5).
- R2 Verdicts: `PASS` / `FAIL` / `NOT ASSESSED - <reason>`. Missing data, missing UE, and a missing column are NEVER PASS. Exit codes of the new tools: 0 PASS, 1 FAIL, 2 usage error, 3 NOT ASSESSED.
- R3 No invented UE API: every commandlet name, flag, `unreal.*` Python class, CSV column, and log format must come from the 5.7.4 install (grep in `Engine/Source`, `-help`, a real log from the fixture) or from the official documentation. Otherwise: `BLOCK: <test>` in the register.
- R4 Fixtures: only synthetic text files in `tools/fixtures/aaa_ue574/` and the isolated project `<SCRATCH>\CCGS_AAA_20261107\fixture_uproject\`. Negative tests NEVER on `ABP_ExampleHero` or on private-project assets
- R5 Running UE: only on the fixture, in the background, with the log under `<SCRATCH>\...\logs\`. `-NullRHI` and windowless mode do NOT guarantee that nothing is written (DDC, `Saved/`, `Intermediate/`, a possible resave), so we treat the fixture as single-use.
- R6 Performance: no thresholds announced as approved AAA. Example values only in an inactive opt-in profile. Active values are entered only by the user.
- R7 `VERSION` and `framework.version`: no changes. A possible cleanup stage after the contract in `.claude/docs/effects-map.md` is settled.
- R8 Review: after each stage an independent review (a different person than the code author) has the checklist from the brief. At the end, a final review of all stages and of the publication.

## 4. Stages (mandatory order: 1 → 2 → 3 → 4 → 5 → final review)
| # | Stage | Brief | Main files | Requires UE 5.7.4 | Status |
|---|------|-------|--------------|-----------------|--------|
| 1 | UE asset validation (DataValidation) — CLI tool/parser | `docs/plans/aaa-ue574/task-1-brief.md` | `tools/ue_data_validation.py` + test — DELIVERED 06:35 UTC+1 (skill changes only after 1a, not done) | yes (log from the fixture) | OPEN |
| 1b | Project validation rules: naming, missing material, skeleton assignment (C++/BP validators, `UEditorValidatorBase`) | the same section of brief 1 ("Acceptance") | delivered: `tools/mesh_metadata.py`, `tools/ue_metadata_export.py` + tests, `docs/mesh-metadata-v1.md` (a checker of metadata supplied from outside, this is not a UE attestation); C++/BP validators in UE: not done | yes (UE 5.7.4 headers + compilation) | unit core APPROVED; integration BLOCK |
| 2 | Separate BP/ABP compilation report | `task-2-brief.md` | new `tools/ue_bp_compile_report.py` + test; `ue-build-package/SKILL.md` | yes (commandlet name + log) | DELIVERED diagnostics (UE runtime not verified); integration OPEN/BLOCK; skill patch not applied |
| 3 | Budget configuration and measurements | `task-3-brief.md` | `project.yaml` (opt-in, inactive), new `tools/perf_csv_check.py` + test; `ue-insights-profile`, `perf-profile` | yes (a real CSV) | DELIVERED CSV checker in a limited scope (UE not verified, no active limits); UE/PerfReportTool/budgets OPEN; 3 patches not applied |
| 4 | Content/SourceArt provenance | `task-4-brief.md` | `tools/third_party_check.py` (+ `--assets` mode), `tools/test_third_party_check.py`, new `docs/ASSET_PROVENANCE.csv` | no | DELIVERED (checker + `--assets` dispatch + skill paragraph verified by CLI on the PC; legacy unit tests on the PC not run) |
| 5 | Repeatable import with validation | `task-5-brief.md` | new `tools/ue_import_manifest.py` + test; new skill `.claude/skills/ue-import-interchange/SKILL.md` | yes (Interchange API in Python) | DELIVERED as an experimental static-fixture library + read-only planner/adapter (manual opt-in); planner CLI verified on the PC; import in UE NOT RUN; full stage OPEN (skeletal/weights/LOD/materials/actual idempotence) |

Note: stage 4 can be done entirely without UE. Stages 1, 2, 3, and 5 have a pure-Python part (parsers, exit codes, contracts) that we test on synthetic data. Their log and CSV parsers still have to be calibrated on real output from the fixture. Until then the matching integration tests have status BLOCK.

## 5. Results register (filled in by the implementer and the reviewer)
| Time with zone | Stage | Step | Command | Code | Result (PASS/FAIL/NOT ASSESSED/BLOCK) | Evidence (log path) | Who |
|---|---|---|---|---|---|---|---|
| 2026-11-07 ~04:55 GMT | 0 | baseline | git rev-parse/status, SHA256 manifest | 0 | PASS (snapshot saved) | <SCRATCH>\CCGS_AAA_20261107\BASELINE_* | execution |
| 2026-11-07 (UTC+1) | 1 | unit tests | stage 1 test set in the Linux execution environment (`/workspace/ccgs-aaa-stage1`) | 0 | 33 tests passed. This does NOT mean the stage is finished | execution environment | execution |
| 2026-11-07 (UTC+1) | 1 | review | independent review of stage 1 code | — | FAIL: 2 bugs found, fixes in progress; stage OPEN, code not delivered to CCGS | review report | review |
| 2026-11-07 (UTC+1) | 1 | engine smoke | `-run=DataValidation` on a separate test project on <SCRATCH> | 0 | Exit code 0. This is NOT a quality PASS verdict (no project validators of our own and no negative case) | log on <SCRATCH> (historical) | execution |
| 2026-11-07 (UTC+1) | 1 | Windows/runtime | tool tests on Windows and parser calibration on a real log | — | BLOCK: write to `<SCRATCH>\...\work\tools\` rejected; no tests on the PC | — | execution |
| 2026-11-07 (UTC+1) | 1b | project validators | read of the `EditorValidatorBase.h` header in `C:\Program Files\...` | — | BLOCK: read rejected; naming/material/skeleton rules not implemented | — | execution |
| 2026-11-07 06:15 (UTC+1) | — | plan | plan update: execution isolation, 1a, 1b, register | 0 | saved (SHA before the write matched the author version) | this file | execution |
| 2026-11-07 ~06:30 UTC+1 | 1/1b | final code review | independent reviews of stages 1 and 1b | — | Critical 0, Important 0 (open); approved as a diagnostic prototype with explicit limits, not a ready gate | review reports in the execution environment | review |
| 2026-11-07 ~06:30 UTC+1 | 1/1b | unit tests | `python3 -m unittest discover -s tools -p 'test_*.py'` (Linux, simulated UE) | 0 | 80 tests passed (0.229 s). Not run on the PC | execution environment | execution |
| 2026-11-07 ~06:33 UTC+1 | — | isolation | `git switch -c ccgs-aaa-ue574-20261107` from `main` @ `be8993bb…` | 0 | new local branch; HEAD unchanged; `git status` entry count and its SHA256 digest identical before and after; no commits | git CLI | execution |
| 2026-11-07 ~06:35 UTC+1 | 1/1b | publication | copy of 14 NEW files (6 .py, 1 doc, 7 fixtures) into CCGS; no collisions beforehand, locks acquired and released | 0 | SHA256 14/14 matched the manifest; no existing file or skill changed; patches and internal reports unpublished | Get-FileHash | execution |
| 2026-11-07 ~06:36 UTC+1 | 1 | PC --help | `python -B tools/ue_data_validation.py --help` (PYTHONDONTWRITEBYTECODE=1), output cut by `Select -First` | -1 | help displayed, no `__pycache__`; the cause of code -1 was unconfirmed then. These are NOT unit tests or a UE approval | console | execution |
| 2026-11-07 ~06:36 UTC+1 | 1/1b | runtime | UE/Windows integration, own positive/negative validators | — | BLOCK (unchanged) | — | execution |
| 2026-11-07 ~06:40 UTC+1 | 1 | PC --help (repeat) | the same command without a pipe and without cutting the output | 0 | `$LASTEXITCODE`=0, full help. These are NOT unit tests or a UE approval | console | execution |
| 2026-11-07 ~06:40 UTC+1 | 1 | git check-ignore | `git check-ignore -v -- tools/fixtures/aaa_ue574/dv_smoke_excerpt.log` | 0 | ignored by `.gitignore:121:*.log`; explains the difference of 14 files / 13 entries; `.gitignore` unchanged, no force-add | git CLI | execution |
| 2026-11-07 ~06:40 UTC+1 | 2 | start | BP/ABP report code and tests in the execution environment | — | IN PROGRESS; nothing delivered to CCGS | — | execution |
| 2026-11-07 ~06:35 UTC+1 | 2 | review | independent review of stage 2 | — | APPROVED WITH LIMITATIONS; Critical 0, Important 0; diagnostics, not a quality gate; skill patch only as a proposal | review report in the execution environment | review |
| 2026-11-07 ~06:35 UTC+1 | 2 | unit tests | full set in the execution environment (Linux, simulated UE) | 0 | 105 tests passed; not run on the PC | execution environment | execution |
| 2026-11-07 06:37:45 UTC+1 | 2 | snapshot | `git hash-object -w --no-filters` for `tools/ue_data_validation.py` (SHA256 matched the stage 1 manifest); byte check through `git cat-file blob`; `git update-ref` only for creation | 0 | blob `53278b69…3597` (12733 B, SHA256 `7ec5113b…350f`) pinned under `refs/ccgs-backups/aaa-ue574-stage2/ue_data_validation.py`; HEAD, index, and branch unchanged | git CLI | execution |
| 2026-11-07 ~06:38 UTC+1 | 2 | publication | 9 new files + 1 refactor of our stage 1 file (`ue_data_validation.py`); no collisions before the write; locks acquired and released | 0 | SHA256 10/10 matched the stage 2 manifest. `ue-build-package` patch NOT APPLIED (review: proposal only). Other skills unchanged | Get-FileHash | execution |
| 2026-11-07 ~06:38 UTC+1 | 2 | PC --help | `python -B` with `--help` for `ue_bp_compile_report.py` and `ue_data_validation.py` (PYTHONDONTWRITEBYTECODE=1, no pipe) | 0/0 | full help; no new files in `__pycache__` (the user's existing directory unchanged). These are NOT tests on the PC or in UE | console | execution |
| 2026-11-07 ~06:38 UTC+1 | 3 | start | measurement code and tests in the execution environment | — | IN PROGRESS; budgets to calibrate; nothing delivered | — | execution |
| 2026-11-07 ~06:50 UTC+1 | 3 | review | independent review of stage 3 | — | APPROVED WITH LIMITATIONS; Critical 0, Important 0; Minor M1 (a missing profile file returns code 2 instead of the documented 3, still fail-closed); 3 patches only as proposals | review report in the execution environment | review |
| 2026-11-07 ~06:50 UTC+1 | 3 | unit tests | full set in the execution environment (Linux) | 0 | 137 tests passed; not run on the PC | execution environment | execution |
| 2026-11-07 06:53:24–06:53:56 UTC+1 | 3 | publication | 9 NEW files (`perf_csv_check.py`, test, `tools/PERF_CSV_CHECK.md`, 6 fixtures); no collisions before the write; locks acquired and released; existing modules unchanged | 0 | SHA256 9/9 matched the manifest; patches `perf-profile`, `project.yaml`, and `ue-insights-profile` NOT APPLIED | Get-FileHash | execution |
| 2026-11-07 06:53:56 UTC+1 | 3 | PC --help | `python -B tools/perf_csv_check.py --help` (PYTHONDONTWRITEBYTECODE=1, no pipe) | 0 | full help; file count in `tools/__pycache__` unchanged (24). These are NOT tests on the PC or in UE | console | execution |
| 2026-11-07 ~06:54 UTC+1 | 4 | start | asset provenance checker in the execution environment | — | IN PROGRESS; nothing delivered | — | execution |
| 2026-11-07 ~07:28 UTC+1 | 4 | review | independent review of stage 4 | — | core and documentation approved; Critical/Important/Minor 0; 195 tests passed (Linux) | review report in the execution environment | review |
| 2026-11-07 07:32:29 UTC+1 | 4 | publication | 15 NEW files (`asset_provenance.py`, 2 tests, `tools/ASSET_PROVENANCE.md`, header `docs/ASSET_PROVENANCE.csv`, `PROVENANCE_FIXTURES.md`, 9 synthetic fixtures); no collisions before the write; locks | 0 | SHA256 15/15 matched the manifest; 31 files from stages 1–3 unchanged | Get-FileHash | execution |
| 2026-11-07 07:33 UTC+1 | 4 | legacy baseline | `third_party_check.py` without `--assets`: 3 fixtures, `--root` with no value, `--help`, `--assets-other` | 0/0/0/2/0/0 | recorded before the change (read only) | console | execution |
| 2026-11-07 07:34:07 UTC+1 | 4 | snapshots | `git hash-object -w --no-filters`, control read `cat-file`, `update-ref` only for creation | 0 | `third_party_check.py` blob `33c9e7fd…` → `refs/ccgs-backups/aaa-ue574-stage4/third_party_check.py`; `ue-asset-pipeline/SKILL.md` blob `bfe70c11…` → `refs/ccgs-backups/aaa-ue574-stage4/ue-asset-pipeline.SKILL.md`; SHA256 matched | git CLI | execution |
| 2026-11-07 07:34 UTC+1 | 4 | dispatch patch | `git apply --check` + `git apply` (no index) for `tools/third_party_check.py` | 0 | SHA `EB8BBA6E…` → `F3933685…`; HEAD and index unchanged | git CLI | execution |
| 2026-11-07 07:34:32 UTC+1 | 4 | CLI after the change | the same 6 legacy commands; `--assets` on good/unregistered/empty; `--assets` without `--root`; `asset_provenance.py` for comparison; `--help` | legacy 0/0/0/2/0/0 (identical); `--assets` 0/1/3/2 = standalone 0/1/3 | PASS for CLI integration on fixed fixtures; no new `__pycache__`; legacy unit tests on the PC NOT run (they would have required writes to temp) | console | execution |
| 2026-11-07 07:34:55 UTC+1 | 4 | skill patch | `git apply --check` + `git apply` for `.claude/skills/ue-asset-pipeline/SKILL.md` (Provenance paragraph) | 0 | SHA `09A37489…` → `CEF13D63…`; section `## Provenance` before `## Output` | git CLI | execution |
| 2026-11-07 ~07:35 UTC+1 | 5 | start | code and tests in the execution environment | — | IN PROGRESS; nothing delivered | — | execution |
| 2026-11-07 08:00:21 UTC+1 | 1–3 | documentation integration | guards: 6 modules of stages 1–3 on the PC SHA256 = review hashes from the box; SKILL/project.yaml/README targets read as bytes; locks | 0 | matched 6/6; HEAD/index unchanged | Get-FileHash | execution |
| 2026-11-07 08:00:56–58 UTC+1 | 1–3 | snapshots + apply | create-only `refs/ccgs-backups/aaa-ue574-integration/*` (7 blobs, control read OK); `git apply --check`/`apply` of patches 01–05 (5 SKILL.md), 06 (`project.yaml`), 07 (README M1) | 0 | 01–05 inserts only, frontmatter/provenance/enforce unchanged; 06/07 turned LF into CRLF because of system `core.autocrlf=true`, so they were restored from the blobs | git CLI | execution |
| 2026-11-07 08:01:33 UTC+1 | 1–3 | re-apply 06/07 | `git -c core.autocrlf=false apply` | 0 | `project.yaml`: comments only (after removing the insert = the original), LF kept; README: section 1b correction per M1; new patches in `docs/plans/aaa-ue574/integration-patches/` | git CLI | execution |
| 2026-11-07 08:27:46 UTC+1 | 5/5b | publication | locks; 33 NEW files (5 tools, 6 tests, 2 contracts `tools/UE_*.md`, 2 public-source registers in `docs/`, skill `ue-import-interchange`, 17 synthetic fixtures `import.synthetic`); collisions 0/33 before the write | 0 | SHA256 33/33 matched the manifest; README and stage 1–4 files not overwritten | Get-FileHash | execution |
| 2026-11-07 08:29:17 UTC+1 | 5/5b | read-only CLI | `ue_import_manifest.py --help`/`diff` same/changed/`validate`/`plan`; `asset_provenance.py` on `import.synthetic` | 0/0/1/0/3/0 | `plan` = NOT ASSESSED ("stale/foreign ledger context": the fixture contains a path from the box); sources and hashes were not changed; no new `__pycache__`; UE not invoked | console | execution |
| 2026-11-07 08:31 UTC+1 | all | summary | added `docs/plans/aaa-ue574/WYNIK_WDROZENIA.md` | — | document for the user | — | execution |

## 5a. Final balance: functions checked vs blocks (2026-11-07 08:31 UTC+1)

| Area | Checked (evidence) | Block / OPEN |
|---|---|---|
| 1 DataValidation | `run --dry-run`/`parse` preparation and parser; Linux tests | no validator registration and no UE run; no calibration; never quality PASS |
| 1b metadata | `check-metadata` on synthetic data (supplied-metadata-only) | no real export from UE |
| 2 BP/ABP | diagnostic parser, Linux tests | no CompileAllBlueprints in UE; no list of compiled assets; no compilation PASS |
| 3 Perf CSV | sample checker with an explicit profile; Linux tests | no approved budgets, no real CSV, and no PerfReportTool; the example is disabled |
| 4 Provenance | CLI on the PC: `--assets` 0/1/3 on fixtures; previous behavior unchanged | the project register is empty; legal verdict NOT ASSESSED; unit tests on the PC not run |
| 5 Import | planner CLI on the PC (`diff` 0/1, `validate` 0, `plan` 3 NOT ASSESSED); 313 Linux tests with a UE stand-in | no import in UE 5.7.4/Windows; skeletal/weights/LOD/materials/idempotence not verified |
| Skill integration | 5 skills + comments in `project.yaml`, added paragraphs only; the Provenance paragraph kept | no new gates; documentation ≠ a working runtime integration |

## 6. Final review (after stage 5)
- All tests of the new tools green in the execution environment, and the existing tests `tools/test_*.py` (excluding the integration test from specification 24) no worse than before stage 1. Baseline of the existing tests: measure in stage 1, step 0.
- Every published file has an entry: SHA256 before and after. For changed existing files, also the SHA-1 snapshot from 1a and a restore test.
- No changes outside the manifest list and the new files of the stages. No changes in `VERSION`, `.bak`, D:, E:, I:, P.P.
- A list of BLOCKS with the specific test that requires them.
