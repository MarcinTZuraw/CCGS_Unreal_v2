---
name: ue-import-interchange
description: "Inspect Interchange plans or explicitly run the experimental static-only importer in an already authorized isolated fixture; never on live assets. MUST use when content is imported through Interchange with a planner/executor split."
owners: [technical-artist, tools-programmer]
aliases: [ue-asset-import]
---
# Experimental static-fixture Interchange workflow

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

**RUNTIME UNVERIFIED / full phase OPEN. No automatic import after a plan.**
No global settings/plugin changes, rig/ABP generation, human fallback, slot setter,
force overwrite, redirector consolidation or asset deletion. This is NOT an AAA
or legal approver. Read `tools/UE_STATIC_FIXTURE_IMPORT.md` before any execution.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Interchange Framework" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7)). `Interchange` plugin present, enabled by default; FBX level import via Interchange is the 5.7 default. `-ExecutePythonScript=` (`EditorPythonExecuter.cpp`) and the `PythonScript` commandlet (`UPythonScriptCommandlet`, `-Script=`) are present in the 5.7.4 PythonScriptPlugin. The import MUST NOT be run through an MCP server or editor-bridge call on 5.7.4; it runs as a separate terminal process. `Interchange.FeatureFlags.Import.FBX` and `.FBX.ToLevel` exist and default to true in the installed source; the importer path MUST NOT be assumed, it is logged per file (rules table below). 1 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `UE_STATIC_FIXTURE_IMPORT` (example/project names or absent on this pin) - never use them as engine API here. |
| UE 5.8.4 | Epic page "Interchange Framework" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.8)). `Interchange` present, enabled by default; 5.8 dialog rework, uFBX Experimental and USD changes in `ue-interchange-58`. `-ExecutePythonScript=` and the `PythonScript` commandlet are present in the 5.8.4 PythonScriptPlugin. The import MUST NOT be run through an MCP server or editor-bridge call on 5.8.4 either. The same FBX console variables exist with default true, and the default Assets/Scene stacks add FBX/OBJ pipelines, so 5.7 stack assumptions MUST NOT be reused on 5.8.4. 1 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); not found there: `UE_STATIC_FIXTURE_IMPORT` (example/project names or absent on this pin) - never use them as engine API here. |

## Execution channel (binding): terminal only, never MCP
This import CANNOT be run through MCP. Do not call it through an MCP server, an
editor bridge (UnrealClaude, Unreal MCP, Python remote execution) or a running
editor session. When a run is separately authorized, it is a separate terminal
process using the CCGS engine binding (`UE_ROOT_5_7` / `UE_ROOT_5_8` or
`engine.path_5_7` / `engine.path_5_8` in `project.local.yaml`; check with
`python tools/ue_engine_path.py`):
`"<UE_ROOT>/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "<uproject>" -ExecutePythonScript="<script.py>" -unattended -nosplash -stdout -abslog="<log>"`
or `... "<uproject>" -run=PythonScript -Script="<script.py>" -unattended -nosplash`.
Proof is the command line, its exit code and the log, plus the receipt with the
licence/source tag written for every imported asset. A run through any other
channel is NOT ASSESSED. This section adds a channel rule only; it does not
authorize any run (see the procedure below).

## Interchange rules for the terminal script (checked per pin, 2026-11-16)

Topic list from Epic's 5.7 page "Importing Assets Using Interchange" (rewritten here, not quoted); each line was checked in the installed engine trees, and the result is given per engine. "Not checked" means only the 5.7 page says it and the source did not show it.

| # | Rule for the script and the report | 5.7.4 | 5.8.4 |
|---|---|---|---|
| 1 | Before running, read the `.uproject` `Plugins` list: `Interchange` (framework) and `InterchangeEditor` must not be disabled there. Both ship enabled by default. | Checked: `Plugins/Interchange/Runtime/Interchange.uplugin` and `Plugins/Interchange/Editor/InterchangeEditor.uplugin`, EnabledByDefault true. | Checked: same files, EnabledByDefault true. |
| 2 | Pick the pipeline stack by name (Project Settings > Interchange; `ContentImportSettings` / `SceneImportSettings` in `[/Script/InterchangeEngine.InterchangeProjectSettings]`) and write the chosen stack name into the receipt. Never rely on the default silently. | Checked: `BaseEngine.ini` stacks `Assets` (default), `Materials`, `Textures`, `Audio`; scene stack `Scene`. | Checked: same stack names; the defaults differ: `Assets` and `Scene` gain dedicated FBX/OBJ pipelines (`DefaultFBXOBJAssetsPipeline`, `DefaultFBXOBJSceneAssetsPipeline`). Do not reuse a 5.7 stack assumption on 5.8. |
| 3 | Log which importer handled each file: Interchange (`UInterchangeManager` `CanTranslateSourceData` true, asset import data of class `InterchangeAssetImportData`) or the legacy importer. For FBX also log the values of `Interchange.FeatureFlags.Import.FBX` and `Interchange.FeatureFlags.Import.FBX.ToLevel`. | Checked: both console variables exist (`Plugins/Interchange/Runtime/Source/Import/Private/Fbx/InterchangeFbxTranslator.cpp`), and both default to **true** in the installed source; no `.ini` under `Engine/Config` overrides them. The 5.7 page calls FBX through Interchange experimental and opt-in; the installed source does not show that default, so the script MUST read and log the actual value instead of assuming either. | Checked: the same two console variables in the same file, both default true. The default Assets and Scene stacks list a per-translator pipeline for `InterchangeFbxTranslator`. The uFBX parser option is labelled "Experimental" (`InterchangeFbxTranslator.h`). Whether Epic still calls FBX through Interchange experimental on 5.8 is not stated in the source: not checked. |
| 4 | A file no Interchange translator accepts is imported by the legacy framework; the script logs that as `legacy` for that file, never as an Interchange import. | Checked: `UInterchangeManager::IsInterchangeImportEnabled` is used by the editor import paths (`Editor/UnrealEd/Private/Editor.cpp`, `FileHelpers.cpp`). Exact fallback per format: not checked. | Checked: same calls in the same files. Exact fallback per format: not checked. |
| 5 | Import into a level: use the scene stack, and only for formats whose translator supports scenes. | Not checked as a rule: the 5.7 page limits it to glTF and MaterialX, and the default `Scene` stack lists per-translator pipelines only for those two; but the source also has `Interchange.FeatureFlags.Import.FBX.ToLevel`. Treat FBX to level on 5.7.4 as unverified. | Checked difference: the default `Scene` stack also lists `InterchangeFbxTranslator`, so the 5.7 restriction does not carry over unchanged. |
| 6 | Characters (skeletal meshes, animations) are imported only by the editor terminal script, never through the Blueprint/runtime import path (`CreateSourceData`, `GetInterchangeManagerScripted`). The current executor still rejects skeletal input (see below); this rule only fixes the channel. | Functions checked (`InterchangeManager.h`, BlueprintCallable). The "no skeletal mesh or animation at runtime" limit: not checked (page only). | Functions checked. The limit: not checked. |
| 7 | Reimport conflicts: a **Skeleton** conflict is `FAIL` (it breaks animations and retargeting); a **Materials** conflict alone is a warning, and the report then lists every material slot before and after. Fix materials in the source file or the Static Mesh Editor; the conflict preview cannot keep the old assignment. | Checked: `InterchangeGenericAssetsPipeline.cpp` builds conflict infos "Materials" and "Skeleton" ("Imported skeleton is incompatible with the asset skeleton"). "Cannot keep the old assignment": not checked. | Checked: same conflict infos. "Cannot keep the old assignment": not checked. |
| 8 | Reimport reuses the stored pipelines and options; store the stack name and pipeline options in the receipt next to the licence/source tag, and read them back from `InterchangeAssetImportData.GetPipelines()` after the import. | Checked: `InterchangeAssetImportData.h`, `GetPipelines()` BlueprintCallable. | Checked: same. |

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
5. Only a later explicitly authorized editor invocation (a terminal process as in
   "Execution channel" above, never MCP or an editor bridge) may call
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

## Naming and pipeline pack (DCC sources, both pins)

This pack states what the generic Interchange pipeline reads from node names and which pipeline properties differ between pins. It does not authorize an import; the executor rules above still apply. The Blender side of these rules (export parameters, receipts) is `docs/prompty/blender.md`.

| Topic | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| FBX axis/unit conversion | `bConvertScene=true`, `bConvertSceneUnit=true`, `bForceFrontXAxis=false`, `bUseUfbxParser=false` | same, plus `bConsiderClusterBeforePoseForMeshBindPose=false` | `Plugins/Interchange/Runtime/Source/Import/Public/Fbx/InterchangeFbxTranslator.h` |
| Collision by name | prefixes `UBX_`, `UCX_` / `MCDCX_`, `USP_`, `UCP_`; `UBX_House` and `UBX_House_01` both match mesh `House`; `bImportCollisionAccordingToMeshName=true`, `bOneConvexHullPerUCX=true` | same | `Pipelines/Private/InterchangeGenericStaticMeshPipeline.cpp`, `Pipelines/Public/InterchangeGenericMeshPipeline.h` |
| LOD by name | sibling nodes named `LOD<digit>_...` (case-sensitive, fifth character `_`) under one parent with at least two children; a single child does not form a LOD group | same | `Pipelines/Private/InterchangePipelineMeshesUtilities.cpp` (`FindNamedLodGroup`) |
| Sockets | static mesh `SOCKET_<MeshName>_xx`; skeletal mesh: any leaf node under the skeleton root starting with `SOCKET_`; `bImportSockets=true` on `CommonMeshesProperties` | same | `Pipelines/Public/InterchangeGenericAssetsPipelineSharedSettings.h`, `FactoryNodes/Private/InterchangeMeshFactoryNode.cpp` |
| Texture compression | Not read from the node name. Interchange pipelines under `Engine/Plugins/Interchange` do not match `T_` or `MI_`. After import, `UTexture::CompressionSettings` (`UPROPERTY`, BlueprintReadWrite) is the setting. `TC_Masks` is "Masks (no sRGB)", tooltip "Same compression as Default". `TC_EditorIcon` is "Uncompressed (RGBA8)", tooltip "Very high memory use; prefer BC7 or Default instead", and `IsUncompressed` returns true for it. A mask map uses `TC_Masks`. Do not set a UI texture to `TC_EditorIcon` unless the card accepts the uncompressed cost. | same enum and the same tooltip | `Engine/Source/Runtime/Engine/Classes/Engine/TextureDefines.h` (5.7.4 enum line 391, `TC_EditorIcon` inside `IsUncompressed` line 567; 5.8.4 `TC_Masks` line 395, `IsUncompressed` line 568) and `Engine/Classes/Engine/Texture.h` (`CompressionSettings`, 5.7.4 line 1470, 5.8.4 line 1512) |
| Name sanitising | characters in `INVALID_OBJECTNAME_CHARACTERS` (including `.` and space) become `_`; for joints space becomes `-` and `+` becomes `_` | same | `Engine/Source/Runtime/Interchange/Core/Private/InterchangeHelper.cpp` (`SanitizeName`) |
| Combine meshes | `bCombineStaticMeshes=false` | `CombineStaticMeshesBehavior` (`All`, `VisibleOnly`, `DoNotCombine`; default `DoNotCombine`) and `CombineSkeletalMeshesBehavior` (`BySkeleton`, `BySkeletonVisibleOnly`, `DoNotCombine`; default `BySkeleton`); `bCombineStaticMeshes` is deprecated | `Pipelines/Public/InterchangeGenericMeshPipeline.h` |
| Animation frame snapping | `bSnapToClosestFrameBoundary=false` | `FrameAlignment` (`None`, `SnapToFloor`, `SnapToClosest`, `SnapToCeiling`; default `None`) | `Pipelines/Public/InterchangeGenericAnimationPipeline.h` |
| Pipeline subobjects | `CommonMeshesProperties`, `CommonSkeletalMeshesAndAnimationsProperties`, `MeshPipeline`, `AnimationPipeline`, `MaterialPipeline`, `GroomPipeline` | same | `Pipelines/Public/InterchangeGenericAssetsPipeline.h` |

C++ and Blueprint: the pipeline classes live in the `InterchangePipelines` module of the `Interchange` plugin; the properties above are `UPROPERTY(EditAnywhere, BlueprintReadWrite)`, so a Blueprint or Python pipeline override reads and writes them by name. Project code depends on the module only when it subclasses a pipeline; reading the receipt needs none.

Python audit (read-only, editor terminal process as above; confirm every property name with `dir()` on the active pin first):

```python
import unreal
pin = unreal.SystemLibrary.get_engine_version()
gp = unreal.InterchangeGenericAssetsPipeline()
mesh = gp.get_editor_property("mesh_pipeline")
anim = gp.get_editor_property("animation_pipeline")
common = gp.get_editor_property("common_meshes_properties")
combine = ("combine_static_meshes_behavior" if pin.startswith("5.8") else "combine_static_meshes")
snap = ("frame_alignment" if pin.startswith("5.8") else "snap_to_closest_frame_boundary")
unreal.log("CCGS_INTERCHANGE_SETTINGS pin={} combine={} collision_by_name={} ucx_one_hull={} sockets={} snap={}".format(
    pin, mesh.get_editor_property(combine),
    mesh.get_editor_property("import_collision_according_to_mesh_name"),
    mesh.get_editor_property("one_convex_hull_per_ucx"),
    common.get_editor_property("import_sockets"),
    anim.get_editor_property(snap)))
```

Test: the plugin ships no automated test for these name rules in this kit; the project proof is the import receipt plus the counts check (collision primitives, LODs, sockets per asset against the source list). Genre profiles: every genre imports through this path; the naming rules matter most for `fps`, `tpp_action`, `racing` and `sandbox_building` (collision-heavy props), and LOD naming for `rpg`, `action_adventure` and `sim_management` (large worlds, many instances).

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
6. Only a later explicitly authorized editor invocation (a terminal process as in
7. The executor validates all inputs/API/pipeline/state before persisted intent
8. NOOP needs current object metadata/source filename/inventory/disk hashes matching
9. Partial/exception/save/receipt/unknown-output failure => retain intent/recovery
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER import into a live project path without the plan and a lock; NEVER run the import through an MCP server or editor-bridge call (UnrealClaude, Unreal MCP, remote execution): it runs only as a separate terminal process, UnrealEditor-Cmd.exe <uproject> -ExecutePythonScript=<script.py> or -run=PythonScript -Script=<script.py>, with -unattended -nosplash; NEVER accept a reimport with a Skeleton conflict (verdict FAIL); NEVER assume the FBX importer path, log Interchange or legacy per file.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the terminal command line (UnrealEditor-Cmd.exe from UE_ROOT_5_7 / UE_ROOT_5_8 with -ExecutePythonScript or -run=PythonScript), its exit code and the editor log listing the created assets, plus the per-asset receipt with exactly one licence/source tag (producent_1_1, pochodny_od_producenta, wlasny_PP or licencja_nieznana), the pipeline stack name and options and the importer path (Interchange or legacy, FBX feature-flag values) per file; after a reimport the material slots before and after and no Skeleton conflict; `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Import settings are recorded
- [ ] Asset paths follow the folder rules
- [ ] Provenance is recorded
- [ ] Collision, LOD and socket counts in the imported asset match the source list (names checked against the naming pack)
- [ ] The pin-specific combine and frame-snapping properties are logged with `CCGS_INTERCHANGE_SETTINGS`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Interchange Framework" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7)). `Interchange` plugin present, enabled by default; FBX level import via Interchange is the 5.7 default. `-ExecutePythonScript=` (`EditorPythonExecuter.cpp`) and the `PythonScript` commandlet (`UPythonScriptCommandlet`, `-Script=`) are present in the 5.7.4 PythonScriptPlugin. The import MUST NOT be run through an MCP server or editor-bridge call on 5.7.4; it runs as a separate terminal process. `Interchange.FeatureFlags.Import.FBX` and `.FBX.ToLevel` exist and default to true in the installed source; the importer path MUST NOT be assumed, it is logged per file (rules table below). 1 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); not found there: `UE_STATIC_FIXTURE_IMPORT` (example/project names or absent on this pin) - never use them as engine API here. |
| 5.8.4 | Epic page "Interchange Framework" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.8)). `Interchange` present, enabled by default; 5.8 dialog rework, uFBX Experimental and USD changes in `ue-interchange-58`. `-ExecutePythonScript=` and the `PythonScript` commandlet are present in the 5.8.4 PythonScriptPlugin. The import MUST NOT be run through an MCP server or editor-bridge call on 5.8.4 either. The same FBX console variables exist with default true, and the default Assets/Scene stacks add FBX/OBJ pipelines, so 5.7 stack assumptions MUST NOT be reused on 5.8.4. 1 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); not found there: `UE_STATIC_FIXTURE_IMPORT` (example/project names or absent on this pin) - never use them as engine API here. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: NEVER call `UE_STATIC_FIXTURE_IMPORT` as engine API on this pin (not in the 5.7.4 tree; example or project names, or missing).
- 5.7.4: The import MUST NOT be run through an MCP server or editor-bridge call on 5.7.4; it runs as a separate terminal process.
- 5.7.4: `Interchange.FeatureFlags.Import.FBX` and `.FBX.ToLevel` exist and default to true in the installed source; the importer path MUST NOT be assumed, it is logged per file (rules table below).
- 5.8.4: NEVER call `UE_STATIC_FIXTURE_IMPORT` as engine API on this pin (not in the 5.8.4 tree; example or project names, or missing).
- 5.8.4: The import MUST NOT be run through an MCP server or editor-bridge call on 5.8.4 either.
- 5.7.4: `CombineStaticMeshesBehavior`, `CombineSkeletalMeshesBehavior` and `FrameAlignment` do not exist; use `bCombineStaticMeshes` and `bSnapToClosestFrameBoundary`.
- 5.8.4: `bCombineStaticMeshes` and `bSnapToClosestFrameBoundary` are deprecated; a script written for 5.7.4 that sets them silently does nothing useful.
- Both pins: LOD nodes are `LOD0_`, `LOD1_` ... (digit before the underscore), not `LOD_`; a lone `LOD0_` child is not a LOD group.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.8
- Repository: `tools/UE_STATIC_FIXTURE_IMPORT.md`
- Repository: `docs/prompty/blender.md` (Blender 5.2 export side of the naming pack)
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Interchange/Runtime/Source/Pipelines/Public/InterchangeGenericMeshPipeline.h`, `InterchangeGenericAnimationPipeline.h`, `InterchangeGenericAssetsPipelineSharedSettings.h`, `Pipelines/Private/InterchangePipelineMeshesUtilities.cpp`, `Engine/Source/Runtime/Interchange/Core/Private/InterchangeHelper.cpp`
<!-- skill-contract:end -->
