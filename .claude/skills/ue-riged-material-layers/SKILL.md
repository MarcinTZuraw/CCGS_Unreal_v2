---
name: ue-riged-material-layers
description: "MUST use when material layer or layer-blend assets are proven with a CCGS_RIGED MATLAYER line (UMaterialFunctionMaterialLayer, UMaterialFunctionMaterialLayerBlend and instances). Complements ue-riged-material-functions."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [art-director, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Art / materials (official material layer function asset types). Complements `ue-riged-material-functions` (generic function/instance types) and `ue-master-material-authoring` (layered materials mentioned at architecture level).

# Material layers and layer blends

Official layer asset types (both pins):

- `UMaterialFunctionMaterialLayer` is declared in `MaterialFunctionMaterialLayer.h` as `class UMaterialFunctionMaterialLayer : public UMaterialFunction`.
- `UMaterialFunctionMaterialLayerBlend` is declared in `MaterialFunctionMaterialLayerBlend.h` as `class UMaterialFunctionMaterialLayerBlend : public UMaterialFunction`.
- Instance types `UMaterialFunctionMaterialLayerInstance` and `UMaterialFunctionMaterialLayerBlendInstance` are present in those same headers on both pins.

These layer classes subclass `UMaterialFunction` (unlike `UMaterialFunctionInstance`, which subclasses only `UMaterialFunctionInterface`). Do not swap that hierarchy.

Do not invent a `UMaterialLayer` or `UMaterialLayerBlend` type. Stack/blend graph expressions (`UMaterialExpressionMaterialAttributeLayers` and related) are not the layer assets.

On 5.7.4 use `-RenderOffScreen` if the editor is launched, never `-nullrhi`.

Proof line:

`CCGS_RIGED MATLAYER pin=<5.7.4|5.8.4> layer=<path|-> blend=<path|-> layer_class=<UMaterialFunctionMaterialLayer|...>`

FAIL if the line is missing, if a layer class was quoted as a direct `UMaterialFunctionInterface` child without `UMaterialFunction`, if `UMaterialLayer` was invented, or if a generic function proof was used as a layer proof.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, prove material layer assets: UMaterialFunctionMaterialLayer and/or UMaterialFunctionMaterialLayerBlend (subclasses of UMaterialFunction) at <LAYER> / <BLEND>. Do not invent UMaterialLayer. Emit CCGS_RIGED MATLAYER and FAIL if the parent class is wrong.`
2. `Leave generic UMaterialFunction / UMaterialFunctionInstance to ue-riged-material-functions. Leave master-material library rules to ue-master-material-authoring.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official material layer or layer-blend function assets must be proven with `CCGS_RIGED MATLAYER`. Do NOT use it for: generic material functions (`ue-riged-material-functions`), or master material architecture only (`ue-master-material-authoring`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the layer and/or blend asset paths and whether instances are required.
3. Confirm `UMaterialFunctionMaterialLayer` / `UMaterialFunctionMaterialLayerBlend` subclass `UMaterialFunction` on this pin. Do not invent `UMaterialLayer`.
4. After a lock and "May I write this to [paths]?", create or assign only approved layer assets. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RIGED MATLAYER`. FAIL if the parent class was wrong or a type was invented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UMaterialLayer` or `UMaterialLayerBlend`.
- NEVER quote `UMaterialFunctionMaterialLayer` as subclassing only `UMaterialFunctionInterface` and skipping `UMaterialFunction`.
- NEVER use a generic `UMaterialFunction` proof as a layer proof.

### 4. Definition of Done (evidence required)

- Required evidence: the layer and blend asset paths and exact UClasses, and a `CCGS_RIGED MATLAYER pin=... layer=... blend=... layer_class=...` line.
- FAIL if the line is missing, a layer class was mis-parented, `UMaterialLayer` was invented, or a generic function proof was substituted.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Layer type subclasses `UMaterialFunction`
- [ ] Blend type subclasses `UMaterialFunction`
- [ ] No invented `UMaterialLayer` name
- [ ] Generic function types were left to `ue-riged-material-functions`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UMaterialFunctionMaterialLayer`, `UMaterialFunctionMaterialLayerBlend` and their instance types are present. A live layer stack was not authored in this staging pass. |
| 5.8.4 | The same types are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: layer assets subclass `UMaterialFunction`; generic function instances do not.
- Graph layer-stack expressions are not the asset classes.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Public/Materials/MaterialFunctionMaterialLayer.h`
- `Engine/Source/Runtime/Engine/Public/Materials/MaterialFunctionMaterialLayerBlend.h`
<!-- skill-contract:end -->
