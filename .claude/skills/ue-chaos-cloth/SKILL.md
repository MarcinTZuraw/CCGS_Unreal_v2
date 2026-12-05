---
name: ue-chaos-cloth
description: "Chaos Cloth Asset / panel Cloth Editor (Beta 5.7, production ready 5.8): skeletal mesh clothing data, ReferenceBone, accessory meshes; 5.8 CLO/Marvelous round-trip, USD constraints. MUST use when cloth is simulated or authored with Chaos Cloth."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Owners:** technical-artist, gameplay-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Chaos Cloth (panel cloth editor, outfits)

The panel-based Cloth Editor ingests DCC panel setups (CLO/Marvelous Designer) and builds cloth via Dataflow, replacing the legacy skeletal-mesh cloth workflow.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Cloth Editor Beta; accessory meshes Experimental. |
| UE 5.8.4 | Production ready (Epic: "Chaos cloth is production ready"). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `ChaosCloth` | Chaos Cloth | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |
| `ChaosClothAsset` | Chaos Cloth Asset | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `ChaosClothEditor` | Chaos Cloth Editor | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `ChaosOutfitAsset` | Chaos Outfit Asset | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `ChaosClothAssetDataflowNodes` | Chaos Cloth Asset Dataflow Nodes | 5.8.4 | 5.8.4: not set |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Character garments and capes; importing DCC panel cloth.

## When not to use

Cheap cosmetic secondary motion -> `ue-control-rig-physics` (Control Rig Dynamics, 5.8).

## Workflow

1. 5.7: add cloth/outfit assets as skeletal mesh clothing data so render sections deform without an extra cloth component; ReferenceBone node / Local Damping space for explicit reference frames.
2. 5.7 accessory meshes (Experimental): convert a sim mesh collection; Imported Vertex IDs help match reordered vertices.
3. 5.8: non-destructive round-trip with CLO/Marvelous; USD constraints and attributes import; panel structure and springs preserved; Cloth Interactor asset data to set property groups from Blueprints.
4. Keep garment source files and licences in the asset register.

## Verify

- Simulate in the editor and in PIE on the target character at target framerate; unmeasured = `NOT ASSESSED`.

## Gotchas

- 5.7 Cloth Editor is Beta - sign-off required.
- Garments need provenance tags like any imported asset.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Panel Cloth Editor Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview?application_version=5.8)
- [Panel Cloth Editor Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview?application_version=5.7)
- [UE 5.7 release notes - Chaos Cloth](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#chaoscloth)
- [UE 5.8 release notes - Chaos Cloth](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#chaoscloth)

## Related skills

- `ue-dataflow`
- `ue-mutable`
- `ue-metahuman-creator`

## Execution pack: C++, Blueprint, data, Python, engine tests (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Modules (`Build.cs`) | `ChaosCloth` (runtime), `ChaosClothEditor` | same | `Engine/Plugins/ChaosCloth/Source/*/*.Build.cs` |
| C++ project setup | add `"ChaosCloth"` to `PublicDependencyModuleNames` only when project code calls the interactor; cloth set up on a skeletal mesh needs no project module | same | `ChaosCloth.Build.cs` |
| Runtime control | `USkeletalMeshComponent::GetClothingSimulationInteractor` (BlueprintCallable), cast to `UChaosClothingInteractor` | same | `Engine/Classes/Components/SkeletalMeshComponent.h` |
| Blueprint on `UChaosClothingInteractor` | `SetMaterial`, `SetMaterialLinear`, `SetMaterialBuckling`, `SetLongRangeAttachment`, `SetLongRangeAttachmentLinear`, `SetCollision`, `SetBackstop`, `SetDamping`, `SetAerodynamics`, `SetWind`, `SetPressure`, `SetGravity`, `SetAnimDrive`, `SetAnimDriveLinear`, `SetVelocityScale`, `SetVelocityClamps`, `ResetAndTeleport` | same | `ChaosCloth/ChaosClothingSimulationInteractor.h` |
| Config data (`UChaosClothConfig`) | mass (`MassMode`, `UniformMass`, `TotalMass`, `Density`), stiffness (`EdgeStiffnessWeighted`, `BendingStiffnessWeighted`, `AreaStiffnessWeighted`, `TetherStiffness`), collision (`CollisionThickness`, `FrictionCoefficient`, `bUseCCD`, `bUseSelfCollisions`), damping, aerodynamics, gravity, `AnimDriveStiffness` | same plus `FictitiousForcesModel` | `ChaosCloth/ChaosClothConfig.h` |
| Mesh data | `USkeletalMesh::MeshClothingAssets` (EditAnywhere) and `UClothingAssetCommon::ClothConfigs` | `MeshClothingAssets` is VisibleAnywhere | `SkeletalMesh.h`, `ClothingSystemRuntimeCommon/Public/ClothingAsset.h` |
| Engine automation tests | 2: `Ispc.Physics.ChaosClothingSimulationSolver.AABB`, `Ispc.Physics.ChaosClothingSimulationSolver.PreSimulation` (ISPC against C++ results) | same 2 | plugin sources |

Python audit (read-only). This needs `PythonScriptPlugin`, which is on the `engine_plugins` allowlist for both pins (`Q-ARCHITECTURE-002`) but must be enabled in the project `.uproject`; without it the step is "not applicable" and the same values are read in the editor. Run through `python tools/ue_run.py python --script <file>`; confirm every property name with `dir()` on the pin. Only meshes under the path from the task card are loaded.

```python
import unreal
pin = unreal.SystemLibrary.get_engine_version()
ROOT = "/Game/Characters"  # path from the task card
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for a in reg.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "SkeletalMesh")):
    if not str(a.package_name).startswith(ROOT):
        continue
    for ca in a.get_asset().get_editor_property("mesh_clothing_assets"):
        for name, cfg in ca.get_editor_property("cloth_configs").items():
            if isinstance(cfg, unreal.ChaosClothConfig):
                unreal.log("CCGS_CLOTH_AUDIT pin={} mesh={} cloth={} config={} collision_thickness={} ccd={}".format(
                    pin, a.package_name, ca.get_name(), name, cfg.get_editor_property("collision_thickness"), cfg.get_editor_property("use_ccd")))
```

Engine tests on the pin: `python tools/ue_run.py test --filter Ispc.Physics.ChaosClothingSimulationSolver` (2 on both pins); they check the solver build, not the project garment. The project test is the PIE or capture proof in this skill, with the garment, the character move and the cloth state logged.

Genre profiles: `.claude/docs/genres/genres.json` lists no genre system for this skill. The plugin assignment in `docs/WYMAGANIA-CCGS-UE-AAA.md` names `rpg`, `narrative_adventure`, `action_adventure`, `tpp_action` and `fighting` as candidates; a profile is adopted only when the design document of that genre names the character feature.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when cloth is simulated or authored with Chaos Cloth. Do NOT use it for: Cheap cosmetic secondary motion -> `ue-control-rig-physics` (Control Rig Dynamics, 5.8).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. 5.7: add cloth/outfit assets as skeletal mesh clothing data so render sections deform without an extra cloth component; ReferenceBone node / Local ...
3. 5.7 accessory meshes (Experimental): convert a sim mesh collection; Imported Vertex IDs help match reordered vertices.
4. 5.8: non-destructive round-trip with CLO/Marvelous; USD constraints and attributes import; panel structure and springs preserved; Cloth Interactor ...
5. Keep garment source files and licences in the asset register.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER ship cloth without measuring its simulation cost.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a PIE or Standalone capture of the cloth under the test motion plus `stat unit` before and after enabling the cloth.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Collision with the body is tested in motion
- [ ] LODs reduce simulation cost
- [ ] Wind and physics settings are data-driven
- [ ] Simulate in the editor and in PIE on the target character at target framerate; unmeasured = `NOT ASSESSED`.
- [ ] 5.7 Cloth Editor is Beta - sign-off required.
- [ ] Garments need provenance tags like any imported asset.
- [ ] The Python audit or editor lists every clothed mesh with its Chaos cloth config and collision settings
- [ ] Runtime cloth changes go through `GetClothingSimulationInteractor` and `UChaosClothingInteractor`, not by editing the config at runtime

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Cloth Editor Beta; accessory meshes Experimental. |
| 5.8.4 | Production ready (Epic: "Chaos cloth is production ready"). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `ChaosCloth` (Chaos Cloth): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: true; 5.8.4: true - enable it explicitly when it is not on by default.
- Plugin `ChaosClothAsset` (Chaos Cloth Asset): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `ChaosClothEditor` (Chaos Cloth Editor): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `ChaosOutfitAsset` (Chaos Outfit Asset): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- 5.7.4: `UChaosClothConfig::FictitiousForcesModel` does not exist.
- Both pins: the two engine cloth tests only compare ISPC and C++ solver results; they are not proof of a project garment.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#chaoscloth
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#chaoscloth
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/ChaosCloth/Source/ChaosCloth/Public/ChaosCloth/ChaosClothConfig.h`, `ChaosClothingSimulationInteractor.h`; `Engine/Source/Runtime/Engine/Classes/Components/SkeletalMeshComponent.h`, `Engine/Classes/Engine/SkeletalMesh.h`, `Engine/Source/Runtime/ClothingSystemRuntimeCommon/Public/ClothingAsset.h`.
<!-- skill-contract:end -->
