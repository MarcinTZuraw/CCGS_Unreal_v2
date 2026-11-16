---
name: ue-master-material-authoring
description: "Master (parent) material and instance architecture: parameterization, M_/MI_ naming, Material Instance Constants, layered materials via functions, recompile cost. MUST use when a project defines shared parent materials or material libraries."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, art-director, world-builder, performance-analyst, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic was suggested by the topic list of an unlicensed third-party skill collection, whose text was not read into or copied into this file. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Master material authoring

Epic's material-instance model is a parent-child hierarchy: an instance inherits everything from its parent and only values exposed as parameters can be changed, without recompiling shaders. Epic recommends `M_` for parent materials and `MI_` for instances. Creating instances is a two-step process: build a parameterized parent, then create a Material Instance Constant and edit it in the Material Instance Editor. The original Layered Materials workflow puts each surface type in a Material Function (Make/Break Material Attributes) and blends them with Material Layer Blend functions inside a base material; the newer Material Layers feature lives in the Material Instance Editor.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Material Instances, Creating and Using Material Instances, Layered Materials; text identical to 5.8). `UMaterialInstanceConstant`, `UMaterialInstanceDynamic`, `UMaterialFunctionMaterialLayer`, `UMaterialFunctionMaterialLayerBlend` present. |
| UE 5.8.4 | Documented (same text); same identifiers present. |

## When to use

- Setting up the shared parent materials for an art style or a level kit.
- Converting duplicated materials into one parent plus instances.
- Choosing between graph layering with functions and Material Layers.

## When not to use

Single bespoke effects (`ue-material-graph-effects`); landscape materials (`ue-auto-landscape-materials`); C++ runtime parameter changes (`ue-cpp-materials-rendering`).

## Workflow

1. Inventory the surface types the art bible needs and group them into a small number of parents (opaque, masked, translucent, special).
2. Name parents `M_` and instances `MI_` (Epic convention); record the parent list in the art bible or tech-art doc.
3. Expose only the values artists must change as parameters, with descriptive unique names, defaults and Slider Min/Max; put parameters in groups.
4. Use static switches only where a feature is truly optional; each combination is a separate shader permutation to budget.
5. Build surfaces as Material Functions (Make Material Attributes) when they must be reused or layered; blend with Material Layer Blend functions.
6. Create Material Instance Constants for every asset use; never assign the parent directly to production meshes.
7. Measure shader count and instruction cost per parent on each target platform and record the budget.
8. Lock parent edits behind review: a parent change recompiles and can change every instance.

## Verify

- A list of parents with instance counts and shader statistics per target platform, from the active pin.
- No production mesh references a parent directly (Reference Viewer or asset audit output).

## Gotchas

- Parameters with the same name in different functions collide in the instance UI: name them uniquely.
- Changing a parameter type or name in the parent silently resets overrides in instances.
- Too many static switch combinations inflate shader compile time and memory.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Material Instances (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine?application_version=5.8)
- [Material Instances (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine?application_version=5.7)
- [Creating and Using Material Instances (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-and-using-material-instances-in-unreal-engine?application_version=5.8)
- [Creating and Using Material Instances (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-and-using-material-instances-in-unreal-engine?application_version=5.7)
- [Layered Materials Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/layered-materials-in-unreal-engine?application_version=5.8)
- [Layered Materials Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/layered-materials-in-unreal-engine?application_version=5.7)
- [Material Functions (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/material-functions-in-unreal-engine?application_version=5.8)
- [Material Functions (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/material-functions-in-unreal-engine?application_version=5.7)

## Related skills

- `ue-material-graph-effects`
- `ue-cpp-materials-rendering`
- `ue-substrate`
- `asset-audit`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a project defines or changes shared parent materials and their instances. Do NOT use it for: Single bespoke effects (`ue-material-graph-effects`); landscape materials (`ue-auto-landscape-materials`); C++ runtime parameter changes ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Inventory the surface types the art bible needs and group them into a small number of parents (opaque, masked, translucent, special).
3. Name parents `M_` and instances `MI_` (Epic convention); record the parent list in the art bible or tech-art doc.
4. Expose only the values artists must change as parameters, with descriptive unique names, defaults and Slider Min/Max; put parameters in groups.
5. Use static switches only where a feature is truly optional; each combination is a separate shader permutation to budget.
6. Build surfaces as Material Functions (Make Material Attributes) when they must be reused or layered; blend with Material Layer Blend functions.
7. Create Material Instance Constants for every asset use; never assign the parent directly to production meshes.
8. Measure shader count and instruction cost per parent on each target platform and record the budget.
9. Lock parent edits behind review: a parent change recompiles and can change every instance.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER assign a parent material directly to production meshes; NEVER rename parent parameters without checking instances.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the parent list with instance counts, Material Editor Stats per platform and `rg` audit showing no direct parent use in levels.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Parents follow M_ and instances MI_ naming
- [ ] Static switch permutations are budgeted
- [ ] Parent edits go through review
- [ ] A list of parents with instance counts and shader statistics per target platform, from the active pin.
- [ ] No production mesh references a parent directly (Reference Viewer or asset audit output).
- [ ] Parameters with the same name in different functions collide in the instance UI: name them uniquely.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Material Instances, Creating and Using Material Instances, Layered Materials; text identical to 5.8). `UMaterialInstanceConstant`, `UMaterialInstanceDynamic`, `UMaterialFunctionMaterialLayer`, `UMaterialFunctionMaterialLayerBlend` present. |
| 5.8.4 | Documented (same text); same identifiers present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written from the Epic pages below and the installed engine trees; no third-party text or code. Topic suggested by kevinpbuckley/unreal-engine-skills (no licence; nothing copied).
- https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-and-using-material-instances-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-and-using-material-instances-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/layered-materials-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/layered-materials-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/material-functions-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/material-functions-in-unreal-engine?application_version=5.7
<!-- skill-contract:end -->
