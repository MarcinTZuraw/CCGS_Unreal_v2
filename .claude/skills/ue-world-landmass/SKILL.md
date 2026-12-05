---
name: ue-world-landmass
description: "MUST use when Landmass brushes or Landscape Patch components sculpt a landscape and a CCGS_WORLD LANDMASS proof is required. The Landmass plugin is Beta; do not invent ALandmass."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, level-designer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (World Partition, Landscape, Foliage, Level Instance, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** World building (official Beta Landmass actor and Landscape Patch components). Complements `ue-world-landscape-edit-layers` (layer counts) and `ue-landscape-and-foliage` (manual sculpt).

# Landmass brushes and Landscape Patch

Manual sculpt stays in `ue-landscape-and-foliage`. This skill is the brush/patch pass.

Plugin `Landmass` (`Engine/Plugins/Experimental/Landmass/Landmass.uplugin`) is Beta on both pins and has no `EnabledByDefault` field in the descriptor — treat it as off until the project enables it after sign-off, a lock, and "May I write this to [path]?". Record the Beta risk.

Official Landmass types on both pins (note the name):

- `ALandmassActor` (`LandmassActor.h`) — not `ALandmass` (that token is only a prefix of this class and of `ALandmassManagerBase`)
- `ALandmassManagerBase`, `ALandmassErosionBrushBase`, `ULandmassBlueprintFunctionLibrary`
- Brush host `ALandscapeBlueprintBrushBase` (and `ALandscapeBlueprintBrush`)
- `EBrushBlendMode`, `RenderLayer` / `RenderLayer_Native` on `ALandmassActor`

Plugin `LandscapePatch` (`Engine/Plugins/Editor/LandscapePatch`, both pins, no Beta/Experimental flag in the descriptor). It sits in the Editor plugin folder but has two modules: `LandscapePatch` (Runtime) and `LandscapePatchEditorOnly` (Editor); the patch logic is mostly inside `#if WITH_EDITOR`, so patches are an authoring tool whose result is the landscape data, not a runtime system.

- `ULandscapePatchComponent` (`USceneComponent`), subclasses `ULandscapeCircleHeightPatch` and `ULandscapeTexturePatch`
- `ULandscapeHeightTextureBackedRenderTarget`, `ULandscapeWeightTextureBackedRenderTarget` (base `ULandscapeTextureBackedRenderTargetBase`)
- Patch edit layer `ULandscapePatchEditLayer` (`ULandscapeEditLayerProcedural`) with `RegisterPatchForEditLayer`
- `ADEPRECATED_LandscapePatchManager` is deprecated on both pins ("patches are now fully handled by ULandscapePatchEditLayer and migration is automatic"); do not place new managers
- `ALandscapePatchActor` was not found

## Execution pack (re-checked 2026-11-28)

**C++.** Build.cs: `"LandscapePatch"`, `"Landscape"`; editor tooling adds `"LandscapePatchEditorOnly"`. Common patch calls (both pins): `SetLandscape`, `SetEditLayerGuid` / `GetEditLayerGuid`, `SetPriority`, `SetIsEnabled`, `RequestLandscapeUpdate`. 5.8.4 adds `AssignToLandscape`.

**Texture patch (`ULandscapeTexturePatch`).** Height from a texture or render target: `SetHeightSourceMode`, `SetHeightTextureAsset`, `SetHeightEncodingMode` / `SetHeightEncodingSettings`, `SetZeroHeightMeaning`, `SetResolution`, `SetUnscaledCoverage`, `SetFalloff` / `SetFalloffMode`, `SetBlendMode`, `SnapToLandscape`. Weight (paint layer) patches: `SetWeightPatchSourceMode`, `SetWeightPatchTextureAsset`, `SetWeightPatchBlendModeOverride`, `RemoveWeightPatch`, `RemoveAllWeightPatches`.

- 5.7.4 only: `AddWeightPatch`, `SetUseAlphaChannelForHeight`, `SetUseAlphaChannelForWeightPatch`.
- 5.8.4 only: `CreateWeightPatch`, height/weight alpha sources (`SetHeightAlphaSourceMode`, `SetHeightAlphaTextureChannel`, `SetWeightPatchAlphaSourceMode`, `SetWeightPatchAlphaTextureAsset`, ...), texture channels and transforms (`SetHeightTextureChannel`, `SetHeightTextureTransform`, `SetWeightPatchTextureChannel`, `SetWeightPatchTextureTransform`).

**Blueprint / Editor Utility.** All calls above are Blueprint-callable; placement tools for level designers are Editor Utility Widgets (`ue-riged-editor-utility-widget`). Gameplay Blueprints must not depend on patches at runtime.

**Data.** Heightmap and weight textures for texture patches come from `SourceArt` (Blender or another DCC in CCGS) and are imported as textures with the encoding written next to them (`SetHeightEncodingMode` must match the export). Patch priority order per landscape is data owned by `level-designer`.

**Python (editor, needs `PythonScriptPlugin` enabled in the project; allowlisted in `Q-ARCHITECTURE-002`).** Audit or batch placement through `python tools/ue_run.py python --script <file>`: list `unreal.LandscapePatchComponent` instances per level and report landscape, edit layer and priority; the count feeds `patches=` in the proof line.

**Test.** No LandscapePatch automation test was identified in this check; the proof line from an editor host is the evidence.

**Genre profiles.** `racing` (track bed flattening with texture patches, banking from authored heightmaps), `sandbox_building` and `sim_management` (build pads with circle height patches), `strategy` (base plateaus, ramps), `fps` and `tpp_action` (level-blockout plateaus and craters), open worlds of any genre (`ue-world-partition` cells; patches per region with priorities written down).

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.

Proof line:

`CCGS_WORLD LANDMASS pin=<5.7.4|5.8.4> brushes=<int> patches=<int>`

FAIL if the line is missing, if `brushes + patches` is 0, or if `ALandmass` (without Actor) was used as a class name.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `Enable the Beta Landmass plugin after sign-off and place an ALandmassActor brush on landscape <LANDSCAPE> in map <MAP> on pin <5.7.4|5.8.4>. Emit CCGS_WORLD LANDMASS brushes=<int> patches=<int> and FAIL if brushes+patches is 0. Do not invent ALandmass.`
2. `Add a ULandscapeCircleHeightPatch / ULandscapePatchComponent to <LANDSCAPE>. Register it with the patch edit layer. Do not invent ALandscapePatchActor.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Landmass brushes or Landscape Patch components sculpt a landscape and must emit `CCGS_WORLD LANDMASS`. Do NOT use it for: manual sculpt or foliage paint (`ue-landscape-and-foliage`), edit-layer counting only (`ue-world-landscape-edit-layers`), or 5.8 Mesh Terrain (`ue-mesh-terrain`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the landscape, whether a Landmass brush or a Landscape Patch is required, and the written minimum for `brushes + patches`.
3. Confirm plugin `Landmass` (Beta) and/or `LandscapePatch` on this pin. The official brush actor is `ALandmassActor`. Do not invent `ALandmass` or `ALandscapePatchActor`.
4. Place or verify brushes/patches (sign-off, lock, and "May I write this to [paths]?" before enabling a plugin or writing). On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_WORLD LANDMASS`. FAIL if `brushes + patches` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_WORLD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent the class `ALandmass`; the official type is `ALandmassActor`.
- NEVER invent `ALandscapePatchActor`; use `ULandscapePatchComponent` / `ULandscapeCircleHeightPatch`.
- NEVER enable Landmass without recording that it is Beta.
- NEVER treat a manual sculpt stroke as a brush/patch proof.
- NEVER call `AddWeightPatch` or `SetUseAlphaChannelFor*` on 5.8.4, or `CreateWeightPatch` and the alpha/channel/transform setters on 5.7.4; the weight-patch API changed between the pins.
- NEVER place a new `ADEPRECATED_LandscapePatchManager`; patches register with `ULandscapePatchEditLayer`.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin enable state (Beta risk recorded), brush and patch paths, and a `CCGS_WORLD LANDMASS pin=... brushes=... patches=...` line.
- FAIL if the line is missing, `brushes + patches` is 0, or `ALandmass` / `ALandscapePatchActor` was used as a class name.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Landmass, if used, is the Beta plugin and the actor is `ALandmassActor`
- [ ] Patches, if used, are `ULandscapePatchComponent` / `ULandscapeCircleHeightPatch`
- [ ] Texture patches use the weight-patch API of the active pin and a written height encoding
- [ ] Each patch has an edit layer and a written priority; no deprecated patch manager placed
- [ ] `brushes + patches` is at least 1
- [ ] `ALandmass` was not invented
- [ ] 5.7.4 editor hosts used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_WORLD LANDMASS` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `Landmass` is present and Beta (no EnabledByDefault field). `ALandmassActor`, manager/erosion-brush bases and Landscape Patch component types were found. `ALandmass` and `ALandscapePatchActor` are not official class names. A live brush/patch pass was not executed in this staging pass. |
| 5.8.4 | The same Landmass (still Beta) and Landscape Patch types are present. A live brush/patch pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: writing `ALandmass` in C++ will not match a UClass. Use `ALandmassActor`.
- 5.7.4: weight patches are added with `AddWeightPatch`; alpha comes from `SetUseAlphaChannelForHeight` / `SetUseAlphaChannelForWeightPatch`.
- 5.8.4: the same official names apply; do not invent a 5.8-only landmass actor. Weight patches are created with `CreateWeightPatch` and alpha has its own source mode; a 5.7.4 script that calls `AddWeightPatch` fails here.
- Both pins: counting edit layers is `ue-world-landscape-edit-layers`; this line counts brushes and patches.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Experimental/Landmass/Source/Editor/Public/LandmassActor.h`, `LandmassManagerBase.h`, `LandmassErosionBrushBase.h`, plugin `LandscapePatch` (`ULandscapePatchComponent`, `ULandscapeCircleHeightPatch`).
- `Engine/Plugins/Editor/LandscapePatch/LandscapePatch.uplugin`; `Source/LandscapePatch/Public/LandscapeTexturePatch.h`, `LandscapePatchComponent.h`, `LandscapePatchEditLayer.h`, `LandscapePatchManager.h` (re-checked 2026-11-28).

<!-- skill-contract:end -->
