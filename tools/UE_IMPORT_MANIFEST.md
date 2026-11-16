# Bounded Interchange planning — stage 5 prototype

**Mutating import NOT IMPLEMENTED / BLOCKED. UE 5.7.4 runtime unverified.**
The useful implemented part is deterministic planning, byte hashing, provenance
preflight, normalized declaration validation and supplied-state conflict detection.
It is not a source geometry reader, rig/ABP/animation generator, asset-quality
approver, legal opinion or AAA certification. No engine process is started.

## Boundary and execution
`ue_import_manifest.py` uses only stdlib plus the unchanged project-local
`asset_provenance.py`. All inputs resolve inside an explicit project root. The
exact absolute existing `.uproject` must be repeated with `--allow-project`.
Sources must be canonical case-exact, non-symlink files below `SourceArt/` and
have one of `.fbx`, `.gltf`, `.glb`. This is an explicit narrow profile, NOT a
claim that Interchange supports no other formats. Target packages and pipeline
references are restricted to `/Game/CCGSTest/…`; exact target-root boundary is
checked. It does not inspect another project or recursively search the machine.
Windows behavior is contract-only on Linux; actual Windows execution is pending.

`validate` checks manifest/source hashes/provenance/declarations only.
`plan` also requires ledger, complete observation and explicit observation age.
Exit 0 = declarations/plan PREPARED (or identical supplied listing), NEVER an
asset quality/import/runtime PASS. Exit 1 = known hash/policy/declaration mismatch
or different supplied listings. Exit 2 = usage/exact-opt-in problem. Exit 3 =
NOT ASSESSED, missing/unknown/partial/stale context or conflict.
All planner commands are dry-run, even with `--allow-reimport`; this flag records
exact-ID consent on a proposal, not execution authority for any current adapter.
`logs/cli-examples.json` records ten actual Linux subprocess argv/stdout/stderr/exits.

## Version 1 contracts (strict JSON, no duplicate keys/NaN/Infinity)
Manifest exact fields: `schema: ccgs.interchange-manifest`, `version: 1`,
`project` (root-relative exact selected filename), `scope` (exact selected target
root), `pipeline: {asset, config}`, `items` (nonempty).
Each item has exactly `id, source, sha256, dest, kind, source_metadata, expected`.
IDs and slot names use ASCII letters/digits/underscore in this conservative profile.
`kind` is static or skeletal; no unknown-class/human fallback. `config` is an
opaque fingerprinted declaration, NOT applied engine settings. Every listed source
is read and SHA256 compared. **Only that file's bytes are hashed: external GLTF
buffers/textures/dependencies are NOT covered.** Such dependency closure is one
reason mutating import remains blocked. Provenance audit inventories supported
Content/SourceArt types using the unchanged stage4 checker, including unknown/Daz
policy; no licence is invented and `commercial_release_authorized` stays false.

Normalized metadata exact fields (BOTH source_metadata and expected):
`kind, skeleton, weights, lods, nanite, material_slots, rig, abp, animations`.
LOD is a positive exact integer (not bool/float/string). `nanite` is on/off.
`material_slots` is nonempty ordered unique names, not material object references.
Static: skeleton/weights/rig/abp null, animations []. Skeletal: canonical object
skeleton reference, weights and rig literal `present`, canonical ABP reference,
nonempty canonical animation references. Object refs are bounded package.object
with matching object name. Skeletal Nanite-on is uncalibrated by THIS adapter and
blocked, not a statement of universal UE incompatibility. Source and expected
metadata must be exactly equal. They are **assertions**, not extracted FBX truth;
no vertex weight values, topology or assignment preservation is proven here.

Ledger exact fields: `schema: ccgs.interchange-ledger`, `version: 1`, `project`
(absolute canonical selected file), `scope`, `history` (explicit list, may be empty).
Each history row has `id,dest,fingerprint,metadata_digest,receipt_id,status,
recorded_at`. Status is verified or partial; timestamps nonnegative integer seconds.
A supplied verified label is NOT attestation by this implementation. History is
ordered, receipt IDs unique, ownership case-consistent and targets not silently
moved. History is never rewritten/deleted by the planner, including orphans.
Every latest receipt, including orphans, needs an exact matching observed owner,
destination, receipt ID and metadata digest; partial/missing/foreign is conflict3.

Observation exact fields: `schema: ccgs.interchange-observation`, `version: 1`,
`project`, `scope`, `captured_at`, `complete: true`, `assets` (list).
Each asset: `id,dest,receipt_id,metadata`. Exact context and max-age/now checked;
future, stale, ambiguous or incomplete observations cannot approve a plan.
Completeness/freshness here are supplied assertions, not proof from the editor.
Never refresh a real timestamp to disguise stale measurements.

Fingerprint is SHA256 of sorted compact JSON `{project,scope,pipeline,item}`.
Same fingerprint plus matching receipt/observation/expected metadata => NOOP plan.
Changed source hash/pipeline/config/item => REIMPORT proposal; exact IDs only in
allowlist. Untracked occupied target or missing expected target => conflict3.
This does NOT demonstrate a second real UE import is idempotent.

`diff` compares two explicit supplied listings:
`{schema: ccgs.asset-file-listing,version:1,files:[{path,size,sha256}]}`.
Paths must be bounded `Content/` relative entries, counts/types/hashes valid and
nonempty; duplicates/case aliases blocked. Any added/removed/byte-hash/size change
=>1. Identical listings =>0 only for supplied data; no engine listing is fabricated.

## Read-only editor adapter and recovery contract
`ue_interchange_adapter.preflight(manifest, ledger, observation, unreal=unreal,
dry_run=True, **context)` first validates ALL planner inputs and then returns with
zero UE calls on dry-run. With dry_run=False it checks documented API surfaces,
compares active editor project BEFORE other probes, checks translator availability,
and lists only the exact target scope. Mismatch with supplied observation blocks.
It NEVER calls import_asset/reimport_asset, saves, edits settings, deletes,
consolidates redirectors, replaces slots, enables plugins or changes global state.
Read-only probe always returns 3 with concrete blockers. Public API support is
not 5.7.4 runtime calibration. No editor command/flags are invented here.

`capture_attempt` is a separate fake-testable callback protocol, NOT reachable
from any enabled UE import execution path. Intent must be acknowledged before a
callback; exception/receipt/journal failure retains partial/recovery information
and does not delete assets or promote an import ledger. Callback-contract success
is not UE success. A literal True from an emitter is merely a caller assertion;
power-loss/crash durability and actual import side effects are unverified.

## Stage1 metadata relationship
After a future reviewed real import, `ue_metadata_export.py` emits the existing
stage1 schema consumed by `mesh_metadata.py` / `check-metadata`. Do not pass this
stage5 manifest as that report. Stage1 material object/null slots differ from stage5
ordered slot names; actual exported material/skeleton data must be assessed with
that checker. Do not fabricate checked counts/metadata or add a second approver.

## Examples and remaining calibration
The `fixtures/aaa_ue574/import.synthetic/` project is NOT loadable/real FBX content;
all receipts/evidence/licence fields are MOCKS, not real grants. Bound paths are
local to this workspace; observations intentionally expire after 600 seconds in
recorded CLI examples. Regenerate synthetic context only for fixture reproduction.

Future, only in a separately permitted isolated fixture: inspect real source graph,
prove source and produced dependency closure, calibrate an explicit project pipeline,
verify class/skeleton/weights/LOD/Nanite/slots against real data BEFORE mutation,
obtain exact reimport consent, persist intent, import narrowly, inspect actual outputs,
write verified receipt only after postchecks. Keep partial recovery on any failure.
Run twice and compare actual bounded Content byte listings and object counts; NOOP
planning and fake APIs are NOT substitutes. Until then mutation and full stage5 stay OPEN.
