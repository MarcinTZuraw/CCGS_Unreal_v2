# ccgs.mesh-metadata v1 — OUR format, not an Unreal log/schema

Stage 1b implements actual pure metadata rules and a documented-API UE adapter.
It does NOT register UE native/BP/Python validators or execute runtime checks
here. No bytes of .uasset are inspected by the pure checker. No AAA certificate.

## Explicit opt-in profile

`tools/fixtures/aaa_ue574/metadata/project-profile.example.json` is a usable,
EXPLICITLY SELECTED sample, not an active/default setting. It uses the official
Epic recommendations SM_ (StaticMesh), SK_ (SkeletalMesh), with configurable
prefixes and a declared ASCII identifier suffix policy. There is no universal
AAA naming law. A project's reviewed profile overrides these sample prefixes.
`id` is a user/project label, not a registered built-in profile lookup; a custom
ID is accepted only with the complete recognized versioned schema. Unknown
schema/version, missing file or incomplete profile is NOT ASSESSED. The old
`validator-profile.opt-in.json` remains an inactive historical specification;
it is NOT consumed by this checker and must not be confused with this profile.

Profile has exactly these keys:
- schema: `ccgs.mesh-profile`; version: integer 1 (not bool/float/string).
- id: nonempty string; scope: `/Game/CCGSTest` or ASCII-token descendants.
- prefixes: exactly StaticMesh and SkeletalMesh string prefixes, each starting
  with ASCII letter, ending with `_`, containing ASCII letters/digits/underscore.
- materials: exactly require_slot and require_assigned, both actual booleans.
  require_slot=true rejects zero slots; require_assigned=true rejects any known
  null interface. If both false, empty/null slots are explicitly permitted.

No arbitrary polygon/FPS/budget thresholds. Skeleton rule is always applicable
ONLY to SkeletalMesh; known null fails, absent/unknown field is NOT ASSESSED.

## Input report keys (all required, no unknown keys)

```json
{
  "schema": "ccgs.mesh-metadata",
  "version": 1,
  "scope": "/Game/CCGSTest",
  "provenance": "synthetic-contract",
  "complete": true,
  "enumerated": 1,
  "exported": 1,
  "assets": [{
    "path": "/Game/CCGSTest/SM_Cube.SM_Cube",
    "name": "SM_Cube",
    "type": "StaticMesh",
    "material_slots": ["/Game/Mat/M_Test.M_Test"]
  }],
  "errors": []
}
```

- Only `StaticMesh` and `SkeletalMesh`, case-sensitive. All asset fields above
  are required. SkeletalMesh additionally REQUIRES `skeleton` (reference or
  null). StaticMesh has NO skeleton field: skeleton is not applicable.
- Object references use normalized `/Mount/Folder/Asset.Asset` strings, ASCII
  alphanumeric/underscore components. Asset package leaf, object name and name
  must match exactly and be inside declared scope, not a sibling or `..` path.
  This deliberately small normalized schema cannot represent every valid UE
  object path; unknown/subobject/non-ASCII formats are NOT ASSESSED, not guessed.
- material_slots is an ordered array of reference strings or null. Null means
  positively observed absent interface; missing/invalid collection is UNKNOWN.
- References outside the fixture may be represented as presence strings; they
  are NOT independently loaded/validated by the pure checker. No guarantee of
  target type, existence, rig/mesh compatibility, binding or visual suitability.
- Report/profile scope must match. Case-insensitive duplicate asset identity
  is rejected. Export count must equal list length and enumeration count;
  booleans, negatives, floats and strings are invalid counts. Zero assets,
  errors or incomplete export cannot pass. Input `checked` counts are not
  accepted/copied. complete must be literal boolean true before evaluation.
- provenance is `synthetic-contract` or `ue-python-export`: an input assertion,
  not trusted runtime attestation. The assessment ALWAYS says runtime_attested
  false. An external JSON file cannot prove a UE test happened.
- Exporter errors are `{path, reason}` entries. Enumeration errors can exist
  before item count is known (enumerated/exported zero); complete remains false.
  Incomplete/error reports are not evaluated as passing coverage.
- Invalid JSON, duplicate keys, NaN/Infinity, unknown schema/fields, unavailable
  files, missing inputs or unsupported asset types yield NOT ASSESSED / exit 3.

## Executable metadata checks

```sh
python3 tools/ue_data_validation.py check-metadata \
  --report tools/fixtures/aaa_ue574/metadata/good.synthetic.json \
  --profile tools/fixtures/aaa_ue574/metadata/project-profile.example.json
```

Output is OUR `ccgs.mesh-assessment` v1 JSON with assessment
`supplied-metadata-only`, computed checked_assets and checked_rules, explicit
per-asset applied rules and violations. StaticMesh has two rules, SkeletalMesh
three. Schema/coverage uncertainty precedes aggregate FAIL and returns checked
counts zero; no partial collection is presented as fully assessed. With a valid
complete input, zero violations => metadata-only PASS (0), violations => FAIL
(1). CLI usage errors => 2. Missing/unknown data => 3.

The original `parse`/`run` modes remain engine-log diagnostics, with NO quality
PASS. A successful metadata check does not upgrade those diagnostics or prove
DataValidation/custom validator execution. Synthetic fixtures are not UE data.

## UE adapter API provenance (public 5.7 docs opened this turn)

Only these engine symbols/methods/properties are used:
- [EditorAssetLibrary](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/EditorAssetLibrary?application_version=5.7):
  list_assets(directory_path, recursive=True, include_folder=False),
  load_asset(asset_path). Page documents Package Name and Path Name forms.
- [StaticMesh](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StaticMesh?application_version=5.7):
  class identity and static_materials (Array[StaticMaterial]).
- [SkeletalMesh](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SkeletalMesh?application_version=5.7):
  class identity, materials (Array[SkeletalMaterial]), skeleton (read-only).
- [StaticMaterial](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StaticMaterial?application_version=5.7)
  and [SkeletalMaterial](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SkeletalMaterial?application_version=5.7): material_interface.
- [_ObjectBase](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/_ObjectBase?application_version=5.7):
  get_name(), get_path_name(), get_editor_property(name). Object inherits this base.
- [StructBase](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StructBase?application_version=5.7):
  get_editor_property(name) for slots. No setter is used.
- [Object](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Object?application_version=5.7) confirms inheritance.

Naming recommendation source: [Epic recommended asset naming conventions](https://dev.epicgames.com/documentation/ko-kr/unreal-engine/recommended-asset-naming-conventions-in-unreal-engine-projects).
The current fetched recommendation page shows 5.8 (search indexed 5.7);
SM_/SK_ are recommendations, NOT a 5.7.4 API/runtime certification. Pinned 5.7
and EN naming-page fetches returned 404. All adapter APIs above were explicitly
fetched with application_version=5.7. No refused engine source was read.

## Future runtime call — DOCUMENTATION ONLY, NOT EXECUTED / NOT AUTHORIZED HERE

After independent review, sanctioned installation/access and a separate fixture
with EditorScriptingUtilities + Python enabled, use its editor Python context:

```python
# Assumes reviewed tools directory already importable in this fixture's Python.
from ue_metadata_export import export_metadata
export_metadata("<separately-approved-new-report.json>", scope="/Game/CCGSTest")
```

No PC path or engine invocation is executed here. Scope is deliberately fixed
under /Game/CCGSTest; list paths are checked before direct load calls. Loaded
identity must match scope/listing; redirects are not accepted. Unknown asset
classes and API/property failures are explicitly errors, not silent exclusions.
The adapter never saves/imports/renames/deletes/resaves assets. It creates only
a NEW explicitly selected .json report (exclusive create), no parent directory
creation or overwrite. Approve the canonical disk output separately; project
scope is NOT a disk sandbox. UE can still load referenced dependencies via
asset loading and may write caches/temp. Rejecting redirect identity happens
after load and cannot prevent engine-side dependency reads.

Fake-unreal tests prove only the read/property/report contract. They do not
establish actual installed 5.7.4 extraction semantics, asset registry readiness,
redirect behavior or process lifecycle. Real good/bad mesh fixtures, extracted
coverage, checked rules and verified UE/Windows execution remain pending.
This adapter is a real implementation against documented APIs, not a stub,
but its runtime correctness is NOT yet confirmed. It is not an automatically
discovered UEditorValidatorBase and does not claim native validator registration.
