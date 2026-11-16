---
name: ue-import-interchange
description: "Inspect Interchange plans or explicitly run the experimental static-only importer in an already authorized isolated fixture; never on live assets. MUST use when content is imported through Interchange with a planner/executor split."
owners: [technical-artist, tools-programmer]
---
# Experimental static-fixture Interchange workflow

**RUNTIME UNVERIFIED / full phase OPEN. No automatic import after a plan.**
No global settings/plugin changes, rig/ABP generation, human fallback, slot setter,
force overwrite, redirector consolidation or asset deletion. This is NOT an AAA
or legal approver. Read `tools/UE_STATIC_FIXTURE_IMPORT.md` before any execution.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Interchange Framework" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7)). `Interchange` plugin present, enabled by default; FBX level import via Interchange is the 5.7 default. 1 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `UE_STATIC_FIXTURE_IMPORT` (example/project names or absent on this pin) - never use them as engine API here. |
| UE 5.8.4 | Epic page "Interchange Framework" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.8)). `Interchange` present, enabled by default; 5.8 dialog rework, uFBX Experimental and USD changes in `ue-interchange-58`. 1 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); not found there: `UE_STATIC_FIXTURE_IMPORT` (example/project names or absent on this pin) - never use them as engine API here. |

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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when content is imported through Interchange with a planner/executor split.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Require separately authorized existing ISOLATED fixture project, canonical
3. Preserve source/working files, licence history, purchase/terms/evidence. Reuse
4. Require actual glTF bytes/hash, complete source dependency rejection/inspection,
5. Call `run(...,execute=False)` first: zero Unreal calls, zero writes. Exit0 is
6. Only a later explicitly authorized editor invocation may call
7. The executor validates all inputs/API/pipeline/state before persisted intent
8. NOOP needs current object metadata/source filename/inventory/disk hashes matching
9. Partial/exception/save/receipt/unknown-output failure => retain intent/recovery
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER import into a live project path without the plan and a lock.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the Interchange import log listing created assets and `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Import settings are recorded
- [ ] Asset paths follow the folder rules
- [ ] Provenance is recorded

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Interchange Framework" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7)). `Interchange` plugin present, enabled by default; FBX level import via Interchange is the 5.7 default. 1 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `UE_STATIC_FIXTURE_IMPORT` (example/project names or absent on this pin) - never use them as engine API here. |
| 5.8.4 | Epic page "Interchange Framework" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.8)). `Interchange` present, enabled by default; 5.8 dialog rework, uFBX Experimental and USD changes in `ue-interchange-58`. 1 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); not found there: `UE_STATIC_FIXTURE_IMPORT` (example/project names or absent on this pin) - never use them as engine API here. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: NEVER call `UE_STATIC_FIXTURE_IMPORT` as engine API on this pin (not in the 5.7.4 tree; example or project names, or missing).
- 5.8.4: NEVER call `UE_STATIC_FIXTURE_IMPORT` as engine API on this pin (not in the 5.8.4 tree; example or project names, or missing).

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.8
- Repository: `tools/UE_STATIC_FIXTURE_IMPORT.md`
<!-- skill-contract:end -->
