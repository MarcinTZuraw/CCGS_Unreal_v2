---
name: ue-import-interchange
description: Inspect Interchange plans or explicitly run the experimental static-only importer in an already authorized isolated fixture; never on live assets.
owners: [technical-artist, tools-programmer]
---
# Experimental static-fixture Interchange workflow

**RUNTIME UNVERIFIED / full phase OPEN. No automatic import after a plan.**
No global settings/plugin changes, rig/ABP generation, human fallback, slot setter,
force overwrite, redirector consolidation or asset deletion. This is NOT an AAA
or legal approver. Read `tools/UE_STATIC_FIXTURE_IMPORT.md` before any execution.

## Separate planner and executor contracts
- `ue_import_manifest.py` remains supplied-metadata planning/read-only probing.
  Static declarations REQUIRE skeleton/weights/rig/ABP null and animations [].
  They do NOT require a rig/ABP. Skeletal declarations require appropriate existing
  skeleton/weights/rig/ABP/animations; missing data blocks, never generates a fallback.
- The NEW `ue_fixture_import.run` executor supports ONLY the strict embedded-static-
  glTF profile, one mesh/material, LOD1/Nanite-off. Skeletal, skin weights, rigs,
  ABP, animations, arbitrary FBX/GLB, external resources and unknown cases are
  unsupported and rejected BEFORE write. Planner support is not executor support.

## Ordered procedure
1. Require separately authorized existing ISOLATED fixture project, canonical
   exact project and source allow, exact two-output allowlist, explicit marker
   including partial-risk acknowledgement, and existing explicit empty/owned
   versioned ledger. Never create/migrate a project or broaden allowed roots.
2. Preserve source/working files, licence history, purchase/terms/evidence. Reuse
   stage4 provenance inventory; exactly one tag: producent_1_1,
   pochodny_od_producenta, wlasny_PP or licencja_nieznana. Unknown cannot authorize
   commercial release. Daz offline is permitted with per-asset Interactive Licence
   and commercial-use evidence, not a blanket prohibition. Do not auto-tag assets.
3. Require actual glTF bytes/hash, complete source dependency rejection/inspection,
   pinned standard pipeline file SHA/version and inspected documented settings.
   Pipeline already exists; the tool does not edit it. Observe current Game and
   Content inventory only AFTER exact active project check. All must be fixture-owned.
4. Call `run(...,execute=False)` first: zero Unreal calls, zero writes. Exit0 is
   PREPARED, not evidence of current editor state or asset quality. Keep raw report.
5. Only a later explicitly authorized editor invocation may call
   `run(...,execute=True,unreal=unreal)` with the same exact opt-ins. Nothing here
   authorizes running it on today's PC or live project. The current delivery is
   code under review, not permission or evidence of an actual UE import.
6. The executor validates all inputs/API/pipeline/state before persisted intent
   and the first actual `import_asset` call. It validates actual outputs, saves only
   expected mesh/material, re-observes AFTER saves, emits existing stage1 raw mesh
   report and atomically appends an observed receipt. Exit0 here means supported
   postchecks observed, NEVER a generic quality/legal/runtime PASS.
7. NOOP needs current object metadata/source filename/inventory/disk hashes matching
   the receipt. Changed bytes at the SAME source path require exact `allow_reimport=True`;
   this only operates on the explicitly allowed owned pair. Changed source path or
   pipeline is unsupported in this executor. Do not retarget implicitly.
8. Partial/exception/save/receipt/unknown-output failure => retain intent/recovery
   and assets, stop. Never auto-delete/retry/clear a pending or stale lock. Atomic
   local JSON is NOT an engine transaction or proof of crash durability on Windows.

## Verification still required
Mock call recording is not installed API or preservation proof. After independent
code review, actual authorized fixture tests must establish first import, repeated
NOOP, same-file controlled reimport, object counts/bytes, expected material naming,
pipeline behavior and failure recovery in UE5.7.4/Windows. Stage1 mesh export scope
is `<scope>/StaticMeshes`; feed the actual raw report to the existing metadata checker
with an explicit project profile. No duplicate approver/fabricated checked counts.
