---
name: ue-metahuman-creator
description: "MetaHuman Creator in-engine (plugin MetaHumanCharacter): create, conform and assemble MetaHumans; 5.7 Python/Blueprint automation and Linux/macOS; 5.8 full-body Mesh to MetaHuman, unbaked materials. MUST use when MetaHumans are created or edited."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [art-director, technical-artist, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Owners:** art-director, technical-artist, unreal-specialist
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# MetaHuman Creator in Unreal Engine

MetaHuman Creator is the MetaHuman Character Editor inside Unreal Engine (fully integrated since 5.6): face, body, hair, clothing and materials, producing rigged, game-ready characters. Characters for UE 5.5 and earlier stay in the web application. Epic's quick start: install UE with *MetaHuman Creator Core Data*, enable the **MetaHuman Creator** plugin, create a MetaHuman character asset in the Content Browser, edit it, then assemble (e.g. with the UE Cine pipeline) to get a character Blueprint.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Available (in-engine since 5.6). 5.7 adds Linux/macOS, posed body conforming, Python/Blueprint API for editing and assembly. |
| UE 5.8.4 | Available. 5.8 adds combined head+body Mesh to MetaHuman from any topology, unbaked materials/textures, custom lighting preview scenes. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `MetaHumanCharacter` | MetaHuman Creator | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `MetaHumanSDK` | MetaHuman SDK | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |
| `MetaHumanCoreTech` | MetaHuman Core Tech | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Creating or converting hero/NPC humans.
- Automating character edits/assembly in a pipeline (5.7+ API).
- Converting a scan or DCC mesh into a MetaHuman (5.8 full-body).

## When not to use

Crowds -> `ue-metahuman-crowds`. Facial/body animation capture -> `ue-metahuman-animator`. Lore/appearance decisions are the user's - never invent a character's look.

## Workflow

1. Check the pin: full-body Mesh to MetaHuman, unbaked materials and custom lighting scenes are 5.8 features; do not plan them on 5.7.4.
2. Install Core Data with the engine and enable the plugin (edits `.uproject`; lock and ask).
3. Create the character asset, design it, then assemble. Upgrading characters across engine versions: follow Epic's "MetaHuman 5.8 Upgrade Scenarios" page on a copy first.
4. 5.7+: batch edits/assembly via Python or Blueprint (sculpting, conforming, wardrobe, rigging, textures).
5. 5.8 Mesh to MetaHuman: head and/or body of any topology, conformed in one step; humanoids only; result adopts MetaHuman topology and rig.
6. 5.8 unbaked assembly: author textures/materials in standard editors or export to a DCC; use overrides so default assemblies still bake.

## Verify

- Open the assembled Blueprint in a test level with the project's lighting (5.8: custom lighting scene in the Creator).
- Run `/ue-asset-pipeline` checks on the assembled assets.

## Gotchas

- Epic's page states the Unreal Engine EULA applies to MetaHuman characters upgraded from the web app; record licence terms in the asset register before any commercial use (unknown = `licencja_nieznana`).
- Fab MetaHuman-compatible content may be paid; agents never acquire Fab items.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [MetaHuman Creator in Unreal Engine](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-creator-in-unreal-engine?application_version=5.8)
- [From Custom Mesh (Mesh to MetaHuman)](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-creator-from-custom-mesh-tool-in-unreal-engine?application_version=5.8)
- [Unbaked assembly](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-creator-unbaked-assembly-in-unreal-engine?application_version=5.8)
- [UE 5.7 release notes - MetaHuman Creator](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#metahumancreator)
- [UE 5.8 release notes - MetaHuman Creator](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#metahumancreator)

## Related skills

- `ue-metahuman-animator`
- `ue-metahuman-crowds`
- `ue-skeletal-editor-blendshapes`
- `ue-chaos-hair`

## Execution pack: C++ modules, Blueprint, data, engine tests (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Modules (`.uplugin`) | runtime: `MetaHumanCharacter`, `MetaHumanCharacterPalette`, `MetaHumanDefaultPipeline`; editor: `MetaHumanCharacterEditor`, `MetaHumanCharacterPaletteEditor`, `MetaHumanDefaultEditorPipeline`, `MetaHumanCharacterMigrationEditor` | same | `Engine/Plugins/MetaHuman/MetaHumanCharacter/MetaHumanCharacter.uplugin` |
| Plugin dependencies the engine enables with it | `MeshModelingToolset`, `EditorScriptingUtilities`, `AppleARKit`, `AppleARKitFaceSupport`, `LiveLink`, `LiveLinkControlRig`, `RigLogic`, `MetaHumanSDK`, `HairStrands`, `Dataflow`, `MetaHuman`, `TextureGraph`, `ChaosClothAsset`, `ChaosClothAssetEditor`, `ChaosOutfitAsset`, `PerformanceCaptureCore` | same, but `ChaosClothAssetEditorCore` instead of `ChaosClothAssetEditor` | same `.uplugin` |
| Character data (`UMetaHumanCharacter`) | `EyesSettings`, `MakeupSettings`, `ViewportSettings`, `PreviewMaterialType` (EditAnywhere, BlueprintReadWrite); `SkinSettings`, `HeadModelSettings`, `FaceEvaluationSettings`, `bFixedBodyType`, texture info (VisibleAnywhere, BlueprintReadOnly) | same plus target-mesh key points and tracking collections | `MetaHumanCharacter/Public/MetaHumanCharacter.h` |
| Blueprint (editor) on `UMetaHumanCharacterEditorSubsystem` | `CanBuildMetaHuman`, `BuildMetaHuman`, `SpawnMetaHumanActor`, `CommitSkinSettings`, `CommitEyesSettings`, `CommitMakeupSettings`, `CommitHeadModelSettings`, `CommitFaceState`, `CommitBodyState`, `ConformBody`, `RequestAutoRigging`, `RequestTextureSources`, `ImportFromFaceDna`, `ImportFromTemplate` | same plus 23 more (for example `ConformToTargetMeshes`, `ImportFromIdentity`, `TrackFaceLandmarksFromImage`, `RemoveFaceRig`, `SetBodyMesh`) | `MetaHumanCharacterEditor/Public/MetaHumanCharacterEditorSubsystem.h` |
| Engine automation tests | 21: `MetaHuman.Creator.*` (3) and `MetaHumanCreator.*` (`Character`, `CoreTech`, `Regression.OpenAndClose`, `Service`, `TextureSynthesis`) | 29: the same plus `MetaHumanCreator.Build`, `DCCExport.*`, `EditorSubsystem`, `MaterialShaderCompilation`, `SkelMeshUtils.UpdateSkelMeshFromDNA`, `SkinMaterials`, `Character.TargetKeyPointsChangedBroadcast` | plugin test sources |

C++: game code depends only on the runtime modules (and on the assembled output, see `ue-metahuman-runtime`); editor-subsystem calls belong in editor modules or editor utility Blueprints, never in a game module. The Python audit for MetaHuman assets is in `ue-metahuman-python-validation`.

Engine tests on the pin: `python tools/ue_run.py test --filter MetaHumanCreator` and `--filter MetaHuman.Creator` (21 on 5.7.4, 29 on 5.8.4 together). The `Service.*` tests exercise the MetaHuman services by name (`AutoRigServiceTest`, `TexturesRequestService`); a test that cannot reach its service on the machine is reported NOT ASSESSED, not PASS.

Genre profiles: `.claude/docs/genres/genres.json` lists no genre system for this skill. The plugin assignment in `docs/WYMAGANIA-CCGS-UE-AAA.md` names `rpg`, `narrative_adventure`, `action_adventure`, `tpp_action` and `fighting` as candidates; a profile is adopted only when the design document of that genre names the character feature.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when MetaHumans are created or edited. Do NOT use it for: Crowds -> `ue-metahuman-crowds`. Facial/body animation capture -> `ue-metahuman-animator`. Lore/appearance decisions are the user's - never invent a ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Check the pin: full-body Mesh to MetaHuman, unbaked materials and custom lighting scenes are 5.8 features; do not plan them on 5.7.4.
3. Install Core Data with the engine and enable the plugin (edits `.uproject`; lock and ask).
4. Create the character asset, design it, then assemble. Upgrading characters across engine versions: follow Epic's "MetaHuman 5.8 Upgrade Scenarios" ...
5. 5.7+: batch edits/assembly via Python or Blueprint (sculpting, conforming, wardrobe, rigging, textures).
6. 5.8 Mesh to MetaHuman: head and/or body of any topology, conformed in one step; humanoids only; result adopts MetaHuman topology and rig.
7. 5.8 unbaked assembly: author textures/materials in standard editors or export to a DCC; use overrides so default assemblies still bake.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use a MetaHuman outside the MetaHuman licence terms.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the assembled MetaHuman assets list and the licence check recorded in docs/ASSET_PROVENANCE.csv.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] LODs and grooms fit the budget
- [ ] Licence terms are recorded
- [ ] Assets are in the right folders
- [ ] Open the assembled Blueprint in a test level with the project's lighting (5.8: custom lighting scene in the Creator).
- [ ] Run `/ue-asset-pipeline` checks on the assembled assets.
- [ ] Epic's page states the Unreal Engine EULA applies to MetaHuman characters upgraded from the web app; record licence terms in the asset register ...
- [ ] Engine tests `MetaHumanCreator` and `MetaHuman.Creator` were run on the active pin, with service tests that could not run reported as NOT ASSESSED
- [ ] No game module includes `MetaHumanCharacterEditor` headers; editor-subsystem calls stay in editor code or editor utilities

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Available (in-engine since 5.6). 5.7 adds Linux/macOS, posed body conforming, Python/Blueprint API for editing and assembly. |
| 5.8.4 | Available. 5.8 adds combined head+body Mesh to MetaHuman from any topology, unbaked materials/textures, custom lighting preview scenes. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `MetaHumanCharacter` (MetaHuman Creator): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `MetaHumanSDK` (MetaHuman SDK): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: true; 5.8.4: true - enable it explicitly when it is not on by default.
- Plugin `MetaHumanCoreTech` (MetaHuman Core Tech): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- 5.7.4: the 23 editor-subsystem functions added in 5.8.4 (for example `ConformToTargetMeshes`, `ImportFromIdentity`, `TrackFaceLandmarksFromImage`) do not exist.
- 5.8.4: the dependency `ChaosClothAssetEditor` is replaced by `ChaosClothAssetEditorCore`; a project that names the old plugin by hand breaks on this pin.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-creator-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-creator-from-custom-mesh-tool-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-creator-unbaked-assembly-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#metahumancreator
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#metahumancreator
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/MetaHuman/MetaHumanCharacter/MetaHumanCharacter.uplugin`, `Source/MetaHumanCharacter/Public/MetaHumanCharacter.h`, `Source/MetaHumanCharacterEditor/Public/MetaHumanCharacterEditorSubsystem.h`, plugin test sources.
<!-- skill-contract:end -->
