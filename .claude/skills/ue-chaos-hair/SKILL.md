---
name: ue-chaos-hair
description: "MUST use when hair or fur is authored, bound, simulated or budgeted with the Groom plugin (HairStrands): Alembic groom import, UGroomComponent, groom binding, Dataflow groom setup, guide simulation, strands vs cards LOD; 5.8 Nanite grooms."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (2026-11-16, deepened 2026-11-28). Feature status from Epic's versioned release notes (References); identifiers from checks in the installed 5.7.4 and 5.8.4 trees (`Engine/Plugins/Runtime/HairStrands`, `Engine/Plugins/Importers/AlembicHairImporter`, `Engine/Source/Runtime/Renderer/Private/HairStrands`). Facts not found there are `NOT SOURCEABLE`.
> **Owners:** technical-artist
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Groom and Chaos Hair

The Hair and Groom initiative builds a hair simulation pipeline with Dataflow, skeletal meshes and guide splines: animation-driven simulation, blending kinematic and simulated strands, guide deformers and painting.

## Plugins (descriptor check 2026-11-28, same on both pins)

| Plugin | Modules | Status | EnabledByDefault | On allowlist |
|---|---|---|---|---|
| `HairStrands` (Groom) | `HairStrandsCore`, `HairStrandsRuntime`, `HairStrandsDeformer`, `HairStrandsSolver` (Runtime); `HairStrandsEditor`, `HairCardGeneratorFramework`, `HairStrandsDataflow` (Editor) | no Beta/Experimental flag | false | yes |
| `AlembicHairImporter` | `AlembicHairTranslatorModule` (Editor), implements `IGroomTranslator` as `FAlembicHairTranslator` | no Beta/Experimental flag | false | **no** - owner decision needed before import |

`HairStrands` depends on `Niagara`, `GeometryCache`, `DeformerGraph`, `Dataflow` and `ComputeFramework`; the engine enables them with it. Release notes still describe parts of Chaos Hair (Dataflow groom nodes, 5.8 Nanite grooms, prototype strand rendering) as in development; production use of those parts needs `technical-director` sign-off through `/architecture-decision`.

## Execution pack

**DCC (Blender in CCGS).** Grooms enter Unreal as Alembic (`.abc`) curves through `FAlembicHairTranslator`. Strand groups, guides and root UVs are prepared in the DCC; this skill does not define the Blender export settings (they belong to the Blender prompt pack). The skinned body mesh comes separately through `ue-import-interchange`.

**Assets.** `UGroomAsset` (strands, cards and meshes LODs, physics settings; `CreateGroomDataflow` builds the Dataflow setup), `UGroomBindingAsset` (`Build`) binds a groom to a skeletal mesh or geometry cache. Create bindings from Blueprint/Python with `UGroomBlueprintLibrary::CreateNewGroomBindingAsset` / `...WithPath` or the geometry-cache variants.

**C++.** Build.cs: `"HairStrandsCore"` (component and assets). `UGroomComponent` attaches to the skeletal mesh component: `SetGroomAsset`, `SetBindingAsset`, `SetPhysicsAsset`, `AddCollisionComponent`, `ResetCollisionComponents`, `SetEnableSimulation`, `ResetSimulation` (call after a teleport or cut), `SetHairLengthScale` / `SetHairLengthScaleEnable`, `SetMeshDeformer`, `SetGroomCache` (cinematics), `GetNiagaraComponent`. Shared solver: `UGroomSolverComponent` in module `HairStrandsSolver` (`AddGroomComponent`, `AddCollisionComponent`, `SetDeformerSolver`). Platform guard: `UGroomBlueprintLibrary::IsHairStrandsSupportedInWorld`.

**Blueprint.** Every call above is Blueprint-callable on both pins. Typical graph: on possess or customise, `SetGroomAsset` + `SetBindingAsset`; on teleport, `ResetSimulation`; if `IsHairStrandsSupportedInWorld` is false, keep the cards/mesh LOD.

**Config / CVars (both pins unless marked).** `r.HairStrands.Simulation` (global sim toggle for budget tests), `r.HairStrands.Simulation.ResetAll`, `r.HairStrands.EnableAdaptiveSubsteps`, `r.HairStrands.Visibility.MSAA.SamplePerPixel`, `r.HairStrands.ScatterSceneLighting`. 5.8.4 only: `r.HairStrands.Nanite`, `r.HairStrands.Nanite.MaxPointPerCurve`, `r.HairStrands.Nanite.ProceduralShape`; `UGroomAsset::UsesNanite`, `HasValidNaniteData`, `HasNaniteFallbackMesh`.

**Python (editor, needs `PythonScriptPlugin` enabled in the project; allowlisted in `Q-ARCHITECTURE-002`).** Audit: list `unreal.GroomAsset` and `unreal.GroomBindingAsset`, check that every groom used by a character blueprint has a binding for that skeletal mesh; run through `python tools/ue_run.py python --script <file>`.

**Test.** No groom automation test was identified in this check. Evidence is a Standalone capture per LOD with `stat gpu`, plus a teleport test that calls `ResetSimulation` and shows no stretched strands.

**Genre profiles.** `rpg`, `narrative_adventure`, `action_adventure`, `tpp_action`: hero hair with strands at close LODs and cards beyond, collision with the body physics asset. `fighting`: cards or meshes for both fighters within the frame budget, strands only in close-ups. `sports`, crowds and open worlds with many characters: cards or meshes only (`ue-metahuman-crowds`). Any genre: `IsHairStrandsSupportedInWorld` fallback on platforms without strands.

## Availability (from release notes)

| Pin | Status |
|---|---|
| UE 5.7.4 | Dataflow-based groom nodes (selection-aware, cached), guide simulation, blending, painting/skin weights/guide swapping. |
| UE 5.8.4 | Adds Nanite-compatible rendering and simulation, card generation to skeletal mesh, groom cut/curl tools, prototype strand rendering (not production). |

## References

- [UE 5.7 release notes - Chaos Hair](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#chaoshair)
- [UE 5.8 release notes - Chaos Hair](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#chaoshair)

## Related skills

- `ue-dataflow`
- `ue-metahuman-creator`
- `ue-metahuman-crowds`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when hair or fur is imported, bound to a mesh, simulated, or given a strands/cards LOD budget with the Groom plugin (`HairStrands`). Do NOT use it for: crowds that use cards or meshes only (`ue-metahuman-crowds`); MetaHuman character assembly (`ue-metahuman-creator`); cloth (`ue-chaos-cloth`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the groom source files in `SourceArt`, the target skeletal mesh, the per-character GPU budget and the target platforms.
3. Confirm `HairStrands` is on the allowlist for the pin; for import, confirm the owner approved `AlembicHairImporter` (editor only). If not, stop and log a gap.
4. Import the `.abc` groom, create the `UGroomBindingAsset` for the skeletal mesh, and set strands, cards and mesh LODs on the `UGroomAsset`. Lock and ask before writing assets.
5. Attach `UGroomComponent` (asset, binding, physics asset, collision components), enable simulation only where the budget allows, and call `ResetSimulation` on teleports.
6. Capture each LOD in Standalone with `stat gpu`, and test the fallback with `IsHairStrandsSupportedInWorld` on platforms without strands. On 5.8.4, record whether Nanite grooms (`r.HairStrands.Nanite`) were used.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use `r.HairStrands.Nanite*` or the `UGroomAsset` Nanite queries on 5.7.4; they exist only on 5.8.4.
- NEVER enable `AlembicHairImporter` without the owner's allowlist decision; it is not in `engine_plugins`.
- NEVER enable hair simulation without a cost budget per character.
- NEVER ship strands without a cards or mesh LOD fallback.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the groom and binding asset paths, a Standalone capture per LOD with `stat gpu` numbers before and after the groom, the teleport `ResetSimulation` capture, and the fallback result on a platform without strands.
- FAIL if any LOD exceeds the written GPU budget, if strands have no fallback, or if a 5.8-only Nanite groom feature is used on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Groom imported from `SourceArt` through the Alembic translator, binding built for the target mesh
- [ ] Strands, cards and mesh LODs exist and switch at written distances
- [ ] Simulation cost per character is measured with `stat gpu`
- [ ] Body collision uses the physics asset or collision components
- [ ] `ResetSimulation` is called after teleports and cuts
- [ ] `IsHairStrandsSupportedInWorld` fallback tested

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `HairStrands` and `AlembicHairImporter` present (both off by default); `UGroomComponent`, `UGroomSolverComponent`, `UGroomBindingAsset`, `UGroomBlueprintLibrary` identical to 5.8.4; Dataflow groom nodes, guide simulation, blending, painting per release notes. No Nanite groom path. |
| 5.8.4 | Same API plus Nanite grooms (`r.HairStrands.Nanite`, `UGroomAsset::UsesNanite` / `HasValidNaniteData`), card generation to skeletal mesh, groom cut/curl tools, prototype strand rendering (not production). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Nanite grooms do not exist; a 5.8.4 groom asset saved with Nanite data is not a valid 5.7.4 input.
- 5.8.4: "prototype strand rendering" is a release-notes prototype; do not ship it without sign-off. Check `HasNaniteFallbackMesh` per shader platform.
- Both pins: a groom without a matching `UGroomBindingAsset` for the actual skeletal mesh renders at the wrong place or not at all; rebuild the binding after mesh changes (`Build`).
- Both pins: the importer plugin is editor-only; cooked builds do not need it, but it must be enabled for the import step.

### 8. Sources

- CCGS-authored skill (this repository); identifier checks in the installed 5.7.4 and 5.8.4 trees on 2026-11-28.
- `Engine/Plugins/Runtime/HairStrands/HairStrands.uplugin`; `GroomComponent.h`, `GroomSolverComponent.h`, `GroomAsset.h`, `GroomBindingAsset.h`, `GroomBlueprintLibrary.h` under `Engine/Plugins/Runtime/HairStrands/Source`.
- `Engine/Plugins/Importers/AlembicHairImporter/AlembicHairImporter.uplugin`; `Source/AlembicHairTranslator/Private/AlembicHairTranslator.h`.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#chaoshair
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#chaoshair
<!-- skill-contract:end -->
