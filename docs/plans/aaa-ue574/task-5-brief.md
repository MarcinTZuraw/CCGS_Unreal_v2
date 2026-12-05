# Stage 5 — Repeatable import with validation (Interchange)
> Part of the plan `PLAN_ROZWOJU_AAA_UE_5_7_4.md` (CCGS root). Rules R1–R8 and the isolation from point 1 of the plan apply: work in `<SCRATCH>\CCGS_AAA_20261107\work\`, sync to the desktop only when the SHA matches `BASELINE_MANIFEST.json`, no git add/commit/reset/stash, no integration tool from specification 24, no disks or personal projects of the owner. Verdicts and exit codes: 0 PASS, 1 FAIL, 2 usage error, 3 NOT ASSESSED. Every missing piece of data blocks that specific test; it is never PASS.

## Responsibility boundary
Import (Interchange FBX/glTF) keeps and verifies data that is already in the source file: skeleton, weights, LOD, material slots. It does NOT create a rig, an animation, or an ABP. Robot gaps (no ABP, KampfDog with no animation, Combat_Robot as ~140 static meshes with no skeleton) are animation and rigging work, outside this stage. The tool only DETECTS them and reports them.

## Sources
Interchange Framework, UE 5.7: https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7 (pipeline configurable through BP and Python). Check the concrete Python classes and functions `unreal.*` for import in the 5.7.4 install (Python API documentation or `dir(unreal)` in the fixture editor). Without that: step 4 is blocked.

## Files
- Create: `tools/ue_import_manifest.py`, `tools/test_ue_import_manifest.py`, `.claude/skills/ue-import-interchange/SKILL.md` (frontmatter header in the style of existing `ue-*`), fixtures `tools/fixtures/aaa_ue574/import_*.json`.
- Possibly later: an editor script `tools/ue_editor/import_run.py`, run only in the fixture editor, once step 4 establishes the API.

## Import manifest contract (JSON)
`{"version":1,"items":[{"source":"<source file path>","sha256":"<hex>","dest":"/Game/<...>","kind":"skeletal|static|animation|texture","skeleton":"/Game/<...>|null","expect_lods":<int|null>,"nanite":"on|off|null"}]}`

## Interface
- `validate --manifest m.json`: schema, sources exist, sha256 matches, `dest` starts with `/Game/`, no duplicate `dest`, `kind=animation` requires `skeleton`. Codes 0/1/2.
- `plan --manifest m.json --state state.json` (dry-run): for each item `new|unchanged|changed` by sha256 against the state from the previous import. It imports nothing.
- `diff --before listing1.json --after listing2.json`: compare asset listings (path, size, sha256 of the .uasset file). Used as proof of idempotence.

## Tests
RED/GREEN: a bad sha gives 1; a duplicate `dest` gives 1; animation without skeleton gives 1; a plan against an identical state gives only `unchanged`; a sha change gives `changed`; a diff of two identical listings gives 0 changes.
Integration (requires UE, fixture only): import the same manifest twice. After the second import, diff = 0 new assets, 0 duplicates (acceptable byte differences of a .uasset after resave are recorded as an observation, not PASS). Without UE: blocked.

## Acceptance
Unit tests green. The skill states clearly that import does not fix a rig or an ABP. Integration idempotence is confirmed on a fixture or marked blocked.
