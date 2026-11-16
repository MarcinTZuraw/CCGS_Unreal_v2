# Experimental bounded static import — runtime UNVERIFIED

The stage5b module `ue_fixture_import.py` now contains real documented synchronous
`import_asset` / `reimport_asset` calls and expected-object saves. It is not the old
always-blocked read-only adapter. No actual engine call has been executed here.
Only fake Unreal call recording and real local source/journal tests were run.
Existing broad planner and read-only adapter remain separate; planner I1 was fixed
in this workspace only. See the copied feasibility analysis and public source audit.

## Exactly supported source and output
Own profile `embedded-static-gltf-v1`: UTF-8 glTF2 JSON <=8MiB (resource cap, NOT
AAA budget), one scene/identity node, one named mesh `SM_Fixture`, one primitive,
TRIANGLES, POSITION float32 VEC3 and uint16 SCALAR indices, one named default
material, embedded base64 buffer, two explicit views/accessors. Validates actual
binary bytes, ranges, alignment, typed counts, index bounds/restart, triangles,
finiteness and min/max. No skins, JOINTS/WEIGHTS, morphs, animations, transforms,
external buffers/images/textures, sparse/interleaved accessors, unknown fields or
GLB/FBX fallback. This is intentionally narrower than glTF compliance. Normal/
tangent/UV/PBR customization is unsupported; no skeletal/rig/ABP promise.

Material is an explicit second output, not an unnoticed import dependency:
`<scope>/StaticMeshes/SM_Fixture` and `<scope>/Materials/<slot>` (plain Material).
The scope must equal `/Game/CCGSTest/<fixture_id>`, and exact allow_targets repeats
both packages. `asset_type_sub_folders=True` is required in the existing pipeline.
Actual naming/behavior may differ in UE; then postcheck fails PARTIAL rather than
silently adopting another name. No material slot replacement/repair is performed.

## Explicit inputs, no defaults/initialization of a project
Python library entry point (inside a later separately permitted editor ONLY):
```
code, report = ue_fixture_import.run(
    manifest, root=selected_fixture_root,
    allow_project=exact_absolute_uproject, allow_source=exact_absolute_gltf,
    allow_targets=[manifest['mesh'], manifest['material']],
    execute=False, unreal=unreal)  # pure preparation, ZERO UE calls/writes
```
`execute=True` is the separate opt-in mutation branch; default False. For changed
bytes at the same approved path only, `allow_reimport=True` is additionally required.
There is deliberately no startup hook/automatic CLI execution/engine launcher.
Today's permissions do NOT allow editor execution, PC writes or project creation.

Manifest exact fields:
`schema:ccgs.static-fixture-import, version:1, profile:embedded-static-gltf-v1,
fixture_id, project(root-relative filename), scope, source(SourceArt/*.gltf),
sha256, mesh, material, slot, pipeline:{asset,version,sha256}`.
Project must exist directly in canonical root; exact absolute allow-project and
source file must match. Case, relative traversal, symlinks, duplicate targets,
unknown fields/profile/version and mismatched hashes are rejected. Resource/schema
rejections are NOT ASSESSED, not fake successful validation.

Existing `.ccgs-fixture.json` exact fields:
`schema:ccgs.fixture-optin,version:1,isolated:true,acknowledge_partial:true,
fixture_id,project,scope,source,mesh,material,pipeline`.
Last fields must match manifest exactly. This marker is explicit user assertion,
NOT OS sandbox proof. Complete fixture Game/Content inventory may contain ONLY
pinned pipeline and the receipt-owned output pair. Unknown/unowned files/objects
block, even if proposed destination itself is empty. Engine/plugin caches/logs and
arbitrary engine bugs are not confined by this Python destination check.

Existing `.ccgs-import/ledger.json` exact top-level fields:
`schema:ccgs.fixture-ledger,version:1,context:{project:absolute,fixture_id,scope},
pending:null,history:[]` for an explicit first import. The tool never assumes missing
or corrupt ledger means empty. No marker/ledger/pipeline/project is created by it.
Real provenance CSV must already register source/pipeline/expected output scope;
all fixture approvals in tests are synthetic, not grants. No automatic CSV changes.

Receipts append `receipt_id,recorded_at,status:observed,source,source_sha256,pipeline,
fingerprint,observation:{metadata,files}`. Historical source hash/fingerprint,
metadata schema and complete expected file coverage are checked. Current actual
metadata, exact previous import source filename, object inventory and disk hashes
must agree before NOOP or changed-source reimport. A matching historical label
alone is never enough. Different pipeline/version/source path is rejected, not
implicitly switched. Metadata covers class, LOD1, Nanite-off, one slot name/material
reference and observed vertex count; it does NOT prove unchanged vertex geometry,
shading, UVs or any skeletal weights. Source coordinates and UE vertex counts are
separate observations; vertex merging/splitting is not certified.

## Pipeline/API guard
Only exact standard generic pipeline/nested mesh/material/animation/texture/common
mesh classes. Inspect existing loaded settings, do NOT modify/save the pipeline.
The module defines the precise supported boolean settings; require static-only,
no auto type detection/force conversion/import LODs/sockets, Nanite/collision/
physics generation off; material import as plain materials, LOCAL search,
no duplicate/reference material-instance generation, no textures/animations or
curve deletion. Unknown/missing API/property/setting rejects before first mutator.
Pipeline file SHA/version + actual supported property checks bind the configuration;
this is NOT full engine/project-settings attestation or immutable cache proof.

`ImportAssetParameters`: automated, follow_redirectors=False,
replace_existing=False, force_show_dialog=False, destination_name=SM_Fixture,
override_pipelines=[SoftObjectPath(canonical object path)]. No guessed enum values
or force-overwrite flag. Reimport passes the actual owned StaticMesh and index0;
`can_reimport` must return exactly the same canonical absolute source path.
Relative/multiple/unknown previous sources are unsupported, not guessed/resolved.

## Lifecycle / exit / recovery
0 = PREPARED, current NOOP conformance, or supported postchecks observed. Every
report says runtime UNVERIFIED, asset_quality_pass=false, legal NOT ASSESSED,
commercial_release_authorized=false. 1 = known byte/provenance failure; 2 = usage/
exact opt-in; 3 = unsupported/missing/conflict/partial failure. No broad asset PASS.

PIE must be absent, and SourceControl.is_enabled() must return literal False.
No provider/checkout/query operations are called. The tool refuses rather than
disables source control: save_loaded_asset can attempt checkout when enabled.

All preflight precedes intent and UE mutations. Cooperative exclusive `.lock`,
ledger CAS, same-directory temporary write+file fsync+replace, POSIX directory
fsync. The authoritative ledger atomically holds pending intent AND history.
Before action persist intent; inspect all outputs, save only expected objects,
reinspect after saves, export actual stage1 raw mesh data; then commit observed
receipt and clear pending. Exception/unexpected output/save/journal failure retains
recovery/pending wherever storage remains writable. No auto asset deletion, reset,
retry or stale-lock breaking. A process dying leaves pending and/or stale lock;
manual inspection/recovery is required. Lock/CAS protects cooperating callers, not
hostile concurrent editors. File/path rechecks do not eliminate all TOCTOU races.
No guarantee of UE rollback, hardware power-loss durability or Windows directory
flush semantics. Storage failure may prevent even recovery persistence; report
retains recovery details and must be kept externally by the future operator.

Stage1 bridge uses unchanged `ue_metadata_export.build_report` on only
`<scope>/StaticMeshes` AFTER saves. Actual enumerated/exported count1 is required;
material lives outside that export scope. Raw metadata report is not a quality
verdict. The existing explicit-profile checker is still the single rules gate.

## Acceptance still OPEN
No PC execution/transfer, real UE project/asset import, Windows runtime or engine
header read occurred. Actual first/second import, reimport, material naming, package
persistence, pipeline and failure behavior need authorized fixture integration
AFTER independent code review. Existing fixture means one explicitly permitted
by the operator; these instructions do not authorize creating/moving one today.

Source size is checked BEFORE hashing; parser reads at most MAX_BYTES+1 and binds
the actual inspected byte hash. Asset/pipeline/ledger SHA reads use1MiB streaming
chunks rather than loading whole .uasset files. Pipeline and output packages must
be three distinct case-folded identities; no pipeline may occupy an import target.

## Review5b I2/I3/M2 corrections (box/fake evidence only)
- Prepare checks future Content filenames, including missing leaves and every
  existing parent, before dry-run success, journal intent or any UE mutator.
  The same canonical/portable relative policy covers project/source/pipeline and
  historical receipt file prefixes; source/pipeline identities and receipt object
  refs must match the validated manifest. Device names CON/PRN/AUX/NUL,
  COM1..9/LPT1..9 are case-insensitive, including extensions and trailing dot/space;
  basename spaces before an extension and Windows superscript port digits also
  reject. Existing traversal/link/case/parent boundaries remain enforced.
- UE package `/Game/.../Name` is mapped to `Content/.../Name.uasset` FIRST.
  An object reference `.../Name.Name` is not a raw Windows filename: it remains a
  valid UE reference. Names CONductor, SM_CON, COM10/LPT10 remain valid; no new
  general-purpose naming restriction or supported asset type is introduced.
- Inventory closure repeats AFTER all expected saves, stage1 export and provenance
  audit, immediately before the observed receipt. It combines global Game listing,
  actual disk files and `ObjectIterator(Object)` across loaded Game objects, not
  registry-on-disk alone. A not-yet-registered unsaved Material is still rejected.
  Known loaded roots must be present, have expected exact classes and names;
  Package roots and `Root.Root:Subobject` are distinguished from extra assets.
  Unknown package-level exports (even unmodelled native bookkeeping) fail closed,
  not silently adopted. Missing/failed/incomplete iterator => no success receipt.
- `get_dirty_content_packages()` must be a known empty array; Interchange must be
  inactive. Registry initial loading must report False (`is_loading_assets` guards
  initial search ONLY; it is NOT a claim of no later native gathering/concurrency).
  No scans/flushes/waits, dirty-package saves, retries, cleanup/deletes or new UE
  mutating APIs are used. Preflight unknown state causes zero import/save/intent.
- Post-mutation uncertainty leaves partial/pending and retains assets/history, with
  no new success receipt and no automatic retry. Journal diagnostics now query
  global Game, and unexpected loaded object paths are retained in the reason.
- The same exact singleton canonical `can_reimport` source contract is checked
  before first/reimport receipt as well as before NOOP/reimport (M2).

These are conservative cooperative snapshot checks, NOT atomic UE transactions,
protection against hostile concurrent work or a real-UE completeness certificate.
ObjectIterator/loaded bookkeeping, Windows serialization and real 5.7.4 execution
remain UNVERIFIED. Independent re-review is still required before delivery/use.
