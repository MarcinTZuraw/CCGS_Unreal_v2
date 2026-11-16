# Explicit CSV sample budget checker — review candidate

This is a pure stdlib read-only checker, not an engine profiler. It compares
provided CSV values to an operator-approved profile and reports ONLY the stated
sample scope. No runtime/trace/CSV provenance authentication, hardware approval,
AAA certification, source asset claim or automatic project configuration.

## CLI and exits

```
python tools/perf_csv_check.py --csv "<supplied.csv>" --profile "<explicit-profile.json>"
```

stdout: one JSON `ccgs.perf-csv-assessment`, version1. Exit0 means all four
required metrics were actually checked and met their selected aggregate budgets
in the stated supplied samples. Exit1 means complete coverage with a breach.
Exit2 means invalid configuration/usage. Exit3 means NOT ASSESSED: absent data,
unapproved/missing profile, missing metric/unit/map/budget, invalid/incomplete
CSV or insufficient samples. Partial per-metric PASS/FAIL remains visible but
any missing required metric prevents overall PASS/FAIL (overall3). Checker exits
are findings, not a replacement for the project's separately resolved
performance.enforce warn/block/off policy.

There is deliberately no legacy --project-yaml reader/private agent_mech import:
private source/dependencies are not copied here. The approved JSON must match
committed project-wide budget values/directions; later approved integration must
check agent_mech.BUDGETS and resolved configuration without new silent defaults.
No optional --map shortcut can bypass the unit/aggregate/approval contract.

## Profile schema (our own normalized contract, not a UE format)

`schema=ccgs.perf-csv-profile`, integer version1, nonempty profile_id,
boolean approved, explicit delimiter (comma/semicolon/tab/pipe), numeric
nonnegative timing_consistency_tolerance_ms; scope and metrics below. Unknown
keys/schema/version and wrong types are rejected, not guessed. Setting approved
true is an operator attestation, not a signature or automatic authorization.
The supplied disabled example has null thresholds/maps/counts and approved=false;
merely flipping that flag is insufficient to create a valid profile.

scope: nonempty scenario, build (Development|Test|synthetic-contract), nonempty
measurement_schema describing origin/window/exporter semantics, integer
warmup_rows>=0, integer sample_count>0. No PIE budget evidence. CSV data rows
must equal warmup_rows+sample_count EXACTLY. No silent clipping, later sections,
implicit warmup or aggregate. Warmup is validated numerically but not compared
to budgets. Row bounds refer to logical data rows, excluding the header, not
physical lines when a quoted cell spans lines.

metrics maps ALL four required semantic budget keys to objects containing exact
column, unit, measurement, budget and aggregate:

| Key | Unit | Required meaning | Comparison |
|---|---|---|---|
| target_framerate | fps | presented-frame-rate | aggregate >= budget |
| frame_budget_ms | ms | total-frame-duration | aggregate <= budget |
| draw_call_limit | count/frame | draw-calls-per-frame | aggregate <= budget |
| memory_ceiling_mb | MB | total-memory | aggregate <= budget |

In THIS schema MB means decimal 1,000,000 bytes (not MiB), total defined memory
for the stated measurement schema, not free memory. The exporter/budget producer
must document which memory domain is measured and perform reviewed conversion
before supplying CSV if needed. There is NO implied compatibility with a UE
memory column or the private helper's undocumented byte convention. Draw calls
are per-frame integral counts; the budget must be an actual nonnegative JSON
integer. Other budgets must be finite positive numbers. Measurements must be
finite and nonnegative; total frame duration must be >0. CSV integral count
representations such as 5.0 are allowed; fractional/negative counts are not.

FPS budget and frame budget must satisfy exact
abs(1000 / target_framerate - frame_budget_ms) <= explicitly approved tolerance
in ms. No rounded reciprocal or implicit tolerance. This compares BUDGETS, not
an automatic per-row FPS/frame conversion. Declared measurement meanings and
sample alignment remain the data producer's responsibility. Column names alone
cannot prove meanings; ThreadGame/GPU are never automatically frame/FPS.

aggregate: {method:min|max|mean}, or {method:percentile,p:numeric >0 and <=100}.
Percentile is nearest-rank ceil(p*n/100), one-based in sorted ascending samples,
NOT interpolated. Only the selected aggregate is computed/reported. No default
p95, extra hidden mean/max, or inferred lower/upper tail. For FPS minimum, a low
percentile is usually more conservative than p95; select policy explicitly.
Tiny sample sizes are visible, not turned into a certification/confidence claim.

Inputs use ASCII numeric syntax (optional sign/decimal/exponent), finite values
within nonzero float-representable range, max1000 coefficient digits (parser
support bound, NOT a performance budget). Comparisons, means, percentile rank
and target consistency use exact rational arithmetic, avoiding rounding a breach
into PASS. JSON value/budget/p are approximate numeric displays; value_exact,
budget_exact and percentile p_exact are authoritative rational strings (n or
n/d). timing_consistency_tolerance_ms_exact is also retained. No NaN/Infinity
JSON output. Strict duplicate-key JSON; no execution/evaluation of cell strings.

## CSV / report coverage

One rectangular table, first logical row header, UTF-8 with at most one optional
BOM (double BOM is unsupported), LF/CRLF,
CSV quoting via stdlib strict reader, explicit delimiter. Exact column mapping,
no unit inference or default names. Duplicate/case-duplicate/empty headers,
ragged/blank/repeated-header/multi-section tables, empty/header-only data, invalid
numeric cells including warmup are NOT ASSESSED. Unknown extra columns may
contain inert text and are NOT checked as metrics. Profile mappings cannot
reuse one column for different meanings. Formula strings are never evaluated.
Raw UE metadata/footer/header layouts and compressed files are not normalized
here: actual UE5.7.4 CSV interoperability remains unverified. Keep originals;
any later normalizer needs its own reviewed real-export schema/fixtures.

Report: verdict/reason, scope + logical data_row_start/end, profile_id,
assessment_scope=supplied-csv-samples-only, runtime_verified=false,
interoperability=UE5.7.4-unverified, coverage (required_metrics, metrics_checked,
source_rows, warmup_rows, sample_count), per-metric verdict/reason,
samples_checked and, when evaluated, column/unit/measurement, selected aggregate,
value/budget/exact strings/comparison. Coverage.sample_count counts selected
rows; each metric's samples_checked proves values were validated and compared.
A partial/incomplete report is not a whole-input verdict of compliance.

## Capture documentation — NOT EXECUTED / no runtime permission

Official UE5.7 command-line reference documents csvCaptureFrames (number of
frames), csvCompression=0 (uncompressed) and ExitAfterCsvProfiling. A future
separately reviewed capture template can use ONLY these documented options:

```
"<approved Development/Test executable>" -csvCaptureFrames=<explicit total frames including warmup> -csvCompression=0 -ExitAfterCsvProfiling
```

This is documentation, not a generated/executed command or an output-root
sandbox. Startup capture may include warmup; choose the scenario explicitly.
Do not substitute real paths/start UE without environment/output approval.
UE4.27 official legacy docs describe csvprofile start/stop/frames=N and
Saved/Profiling/CSV; those facts do NOT establish the 5.7.4 output path/schema.
Two nominal UE5.7 CSV Profiler URLs returned empty shells; they are not evidence.

PerfReportTool: installed path and exact UE5.7 flags remain NOT SOURCEABLE /
MANUAL CONFIGURATION REQUIRED. No guessed command/path emitted, no disk scan.
Supply a separately approved explicit tool path within an approved root later;
review installed help/actual tool version only after runtime is permitted.
A community forum/third-party example is not official installed-path proof.

## Example provenance / integration

perf_*.synthetic.csv and perf_profile.synthetic.json are invented TEST data and
toy budgets, not user hardware measurements/approval. The disabled example has
no usable thresholds. Patches are unapplied proposals only: project.yaml gets
comments, not a new active performance key. Existing effects-map budget locking,
unset=no budget and separate enforcement are preserved; comments are skipped
by the observed yaml-helper parser. No runtime/audit of that private helper was
performed here. The framework 1.2.0/1.1.3 discrepancy is not repaired by this work.
Stage2's known textual BP log-path minor remains unchanged. Stop for review.
