# BP/ABP diagnostic wrapper — review candidate, not compiler certification

`ue_bp_compile_report.py` has run/parse subcommands. Stdlib only. It invokes the
documented UCompileAllBlueprintsCommandlet class via convention-derived
`-run=CompileAllBlueprints`. The modern -run convention, class, and common flags
are supported by public UE 5.7 docs (see report). That is NOT a successful
5.7.4 execution. No commandlet-specific filters are invented or passed. Scope
may include engine/plugin Blueprints; actual scope and ABP inclusion await
runtime calibration. NullRHI is headless mode, not proof every plugin supports it.

## Separate verdicts

- BP/ABP: diagnostic only. Parse/run with unknown compiled coverage returns 3,
  including when real severity records are extracted. It does not return 1
  merely for an Error record, nor 0 for zero errors. Diagnostic counts count
  records, not unique assets or compiler results. Missing log => UNAVAILABLE.
- Dry-run returns 0 for prepared command only; verdict NOT ASSESSED and explicit
  DRY RUN / NOT EXECUTED. Usage/project policy => 2. Process failure/timeout,
  missing/stale/future log, unknown/truncated/multiple runs => 3. Exit1 remains
  reserved for an evidenced validation FAIL, not implemented as a BP claim.
- Copied stage1 check-metadata still permits PASS/FAIL for supplied normalized
  metadata and its computed rule counts only. No .uasset, runtime or AAA PASS.

## Output schema (our own, not a guessed UE export)

JSON object `schema=ccgs.bp-compile-diagnostic`, integer `version=1`:
- verdict, reason, assessment=engine-log-diagnostic-only, commandlet;
- diagnostics_status=UNAVAILABLE|NO_DIAGNOSTICS|WARNINGS_ONLY|ERRORS_FOUND;
- counts.errors/warnings: nonnegative observed record counts;
- coverage.complete=false (not confirmed), compiled_assets=null (unknown),
  runtime_verified=false. No threshold/AAA/compiled count is fabricated;
- markers.start_lines/summary_lines/completion_lines: one-based locations;
  ordered_single_run: only chronological generic marker syntax, NOT coverage;
- issues: one-based line, category, actual severity, message (including indented
  continuations), asset_candidates, asset, asset_association, asset_kind_hint.
  A unique lexical package/object reference is a hint only. Ambiguity does not
  choose first; BP_/ABP_ prefixes are hints, not UClass checks. Unknown filename
  payloads remain in message without inventing a package-path mapping;
- source_log when readable; execution for run: process state/code, command argv,
  unique absolute engine log and console capture paths, engine_exit, fresh_log.
  Missing log does not imply no errors. Reports do not authenticate edited logs.

Supported record form: optional exact `[YYYY.MM.DD-HH.MM.SS:mmm][  N]` prefix,
then `LogCategory: [Display|Warning|Error|Fatal: ]message`, at column zero.
Full-line matching only. Payload quotations never become records/markers.
Indented continuations attach only to a preceding issue until a record/break;
other forms remain only in raw artifacts. Categories/payloads in BP fixtures are
explicitly synthetic; no specific compiler serialization is docs-verified.
Generic markers from other-commandlet smoke cannot certify BP completion.

## Guarded execution boundaries

Shared ue_cmd_common.py: explicit --ue-root > UE_ROOT > strict simple
project.yaml engine.path. Ambiguous/unsupported YAML => NOT ASSESSED; no PC scan.
Canonical ancestry/exact-file opt-in protects project selection, NOT output/cache
confinement. Linux rejects Windows drive paths; Windows path tests are lexical
contracts, Windows junction/case/process behavior PENDING. Windows executable
layout is intentional; Linux tests generate a fake executable at that layout.

No shell invocation. Unique log path must not preexist. Console capture uses
exclusive create. Freshness compares engine log mtime to console-create mtime
in the same filesystem timestamp domain, with a wall-clock upper bound to reject
future evidence; this avoids coarse-filesystem false stale results. Clock jumps,
Windows filesystem semantics and adversarial concurrent mutations are not
certified. Caller must approve canonical output paths and UE caches separately.
subprocess.run timeout handles the direct child, not UE/shared-worker trees.
Do not kill unrelated editors/services. Windows lifecycle remains OPEN.

## Examples (documentation, not permission to run real UE)

Box fixture parser:
```
python3 tools/ue_bp_compile_report.py parse --log tools/fixtures/aaa_ue574/bp/errors.synthetic.log --json
```
Expected 3, 2 diagnostic errors +1 warning, unknown compiled coverage.

Future approved Windows environment, PREPARATION first (not executed here):
```
python tools/ue_bp_compile_report.py run --uproject "<exact>.uproject" --allow-project "<exact>.uproject" --ue-root "<UE_ROOT>" --log-dir "<separately-approved-log-dir>" --timeout 300 --dry-run --json
```
Only after independent environment/output review may dry-run be removed. Retain
JSON and both raw log paths. A code3 cannot silently unlock cook. First obtain
real clean, bad function/node, broken ABP, zero-asset and truncated fixture logs,
with engine exits, exact actual compiled asset inventory and order/completion.
Document actual category/payload forms and commandlet flags before adding any
positive coverage verdict. No real fixture or integration was run in stage2.
