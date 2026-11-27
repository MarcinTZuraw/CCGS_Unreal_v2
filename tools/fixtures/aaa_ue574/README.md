# Stage 1 fixture provenance and limits

`dv_smoke_excerpt_log.txt` (named `*_log.txt` because `*.log` is gitignored; it was `dv_smoke_excerpt.log` and never reached git) contains four exact relevant log lines from the real
UE 5.7.4 DataValidation run already performed on the isolated PC fixture.
It is an EXCERPT, not the entire log. It does not establish checked coverage.
Original: `D:\_SCRATCH_AI\CCGS_AAA_20261107\logs\dv-empty.log`.
Terminal evidence: `C:\Users\marci\terminals\638986.txt`, lines 171–185.
Log timestamp strings retain their original UTC zone; e.g. 04:58:49 UTC means
05:58:49 UTC+1 on 2026-11-07. Smoke engine exit was 0 with four plugin warnings.
No dv_pass.log or dv_fail.log was obtained. Do not rename the excerpt to PASS.

Synthetic severity/error cases are constructed in the test module, labelled
contract-only. No invented checked-count syntax is accepted by the parser.
The runner has deliberately NO asset-quality PASS branch until checked-count
and good/bad custom-validator evidence are calibrated against UE 5.7.4.
Its dry-run exit 0 means preparation only, explicitly NOT EXECUTED.

`validator-profile.opt-in.json` is an inactive review specification, NOT a UE
plugin/config format, NOT automatically consumed by the runner, and NOT a
verified runtime validator. It covers naming, missing material and skeleton.
No binary asset, model, texture, sound or external asset is included/imported.

## Stage 1b — still inside stage 1, integration pending

Normalized metadata checker and read-only-assets UE Python exporter are
implemented; native validator registration, real UE export and actual
checked-count calibration remain pending. check-metadata is
supplied-metadata-only, not a commandlet quality gate.

Do not use any rejected paths through another tool. Official docs establish:
- C++ / Blueprint EditorValidatorBase subclasses are gathered at editor startup.
- Python validators require explicit EditorValidatorSubsystem.add_validator.
- asset_passes must be called to report that a validator actually checked an asset.
- SkeletalMesh exposes skeleton and materials; StaticMesh exposes static_materials.

They do NOT prove startup timing of a custom Python script in DataValidation,
Python subclass override behavior on this installation, or actual custom-rule
coverage. First verify those details on a separate fixture, never on P.P.
If native code becomes necessary, document the specific blocker and build a
small reviewed native fixture implementation; do not invent UE signatures.

For each opted-in rule run a good and bad fixture through actual registration
and validation. Preserve full logs and engine exit; record rule applicability,
actual checked counts, invalid counts and completion. Only then calibrate
parser PASS/failure patterns. Missing data and empty smoke remain NOT ASSESSED.

Official docs consulted (5.7 line, not independently runtime-verified 5.7.4):
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/EditorValidatorBase?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/EditorValidatorSubsystem?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SkeletalMesh?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StaticMesh?application_version=5.7

## Runner boundaries (review clarifications)

Project canonical ancestry / exact-file opt-in protects PROJECT SELECTION only.
It is not a sandbox, does not confine caller-supplied --log-dir, and does not
prove UE writes all Saved/cache/temp under the fixture. Approve canonical
output locations and process environment separately for runtime integration.
Never use this parameter to write to a path a sanctioned tool already refused.

The Linux timeout test verifies status/diagnostic only, not PID termination;
its renamed test does not claim process-lifecycle integration. subprocess.run
provides normal direct-child timeout kill/wait semantics, but engine process
trees, KeyboardInterrupt cleanup and shared-service ownership remain pending.

Config fallback supports one plain top-level engine block with two-space
scalar member keys and one nonempty literal string path. It scans before
selecting, rejects duplicate root/member keys, typed null/boolean/numeric
path scalars, YAML merges/multi-document/quoted or nonliteral mapping keys and
unsupported engine syntax. Other engine settings are not interpreted. For
unsupported config use explicit --ue-root; never guess first/last wins.

## I3 record-boundary correction (box contracts only)

All marker/error classification now uses a full line record, optionally prefixed
by the timestamp+frame shape present in the real smoke. Message text remains
opaque: quoted categories, severity names, starts/enumerations/summaries do not
become nested records. Standalone completion is matched on its entire line in
the observed unprefixed form. LF/CRLF are handled; indented continuation text
is not a record. A genuine separate category/severity line at column zero is
a new record, even if adjacent text discusses an example; the log has no
trusted multiline-message metadata to prove otherwise. Unknown log formats
remain uncalibrated and never produce quality PASS. No new checked-count or
success schema has been introduced.
