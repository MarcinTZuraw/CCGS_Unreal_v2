---
name: ue-riged-material-functions
description: "MUST use when material function assets are identified or instanced and proven with a CCGS_RIGED MATFUNC line (UMaterialFunctionInterface, UMaterialFunction, UMaterialFunctionInstance). Complements ue-master-material-authoring."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, art-director, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Materials / engine (official material function asset types). Complements `ue-master-material-authoring` (parent/instance architecture) and `ue-material-graph-effects` (graph-side effects using functions).

# Material functions and function instances

This skill proves official material-function **types**, not a panner/Fresnel cookbook.

Owning types (both pins, `Engine/Source/Runtime/Engine/Public/Materials`):

- `UMaterialFunctionInterface` is declared in `MaterialFunctionInterface.h` as `class UMaterialFunctionInterface : public UObject`. Do not treat a forward-declare in `MaterialExpressionLayerStack.h` as the owner.
- `UMaterialFunction` is declared in `MaterialFunction.h` as `class UMaterialFunction : public UMaterialFunctionInterface`.
- `UMaterialFunctionInstance` is declared in `MaterialFunctionInstance.h` as `class UMaterialFunctionInstance : public UMaterialFunctionInterface` (it subclasses the interface, **not** `UMaterialFunction`).

`UMaterialExpressionMaterialFunctionCall` is the graph expression that calls a function; it is not the function asset. Layer asset types stay in `ue-riged-material-layers`.

On 5.7.4 use `-RenderOffScreen` if the editor is launched, never `-nullrhi`.

Proof line:

`CCGS_RIGED MATFUNC pin=<5.7.4|5.8.4> function=<path> type=<UMaterialFunction|UMaterialFunctionInstance> interface=UMaterialFunctionInterface`

FAIL if the line is missing, if `UMaterialFunctionInstance` was quoted as a subclass of `UMaterialFunction`, if `UMaterialFunction` was attached to `MaterialExpressionMaterialFunctionCall.h` as its owner, or if a graph-effect cookbook was used as this proof.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, identify or create material function asset <PATH> as UMaterialFunction or UMaterialFunctionInstance, both under UMaterialFunctionInterface. Do not treat UMaterialExpressionMaterialFunctionCall as the asset class. Emit CCGS_RIGED MATFUNC and FAIL if a function instance is quoted as a UMaterialFunction subclass.`
2. `Leave layered materials to ue-riged-material-layers. Leave panner/Fresnel graph recipes to ue-material-graph-effects. Leave master material naming to ue-master-material-authoring.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official material function assets must be identified or instanced and emit `CCGS_RIGED MATFUNC`. Do NOT use it for: master material parameterization (`ue-master-material-authoring`), graph effects (`ue-material-graph-effects`), or material layers (`ue-riged-material-layers`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the function or function-instance asset path and the expected type.
3. Confirm owning headers on this pin: `MaterialFunctionInterface.h`, `MaterialFunction.h`, `MaterialFunctionInstance.h`. `UMaterialFunctionInstance` subclasses `UMaterialFunctionInterface`, not `UMaterialFunction`.
4. After a lock and "May I write this to [paths]?", create or reference only approved assets. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RIGED MATFUNC`. FAIL if the instance type was mis-parented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER quote `UMaterialFunctionInstance` as a subclass of `UMaterialFunction`; its parent is `UMaterialFunctionInterface`.
- NEVER treat `UMaterialExpressionMaterialFunctionCall` as the function asset class.
- NEVER use this skill as a substitute for `ue-material-graph-effects`.

### 4. Definition of Done (evidence required)

- Required evidence: the asset path, the exact UClass and parent, and a `CCGS_RIGED MATFUNC pin=... function=... type=<UMaterialFunction|UMaterialFunctionInstance> interface=UMaterialFunctionInterface` line.
- FAIL if the line is missing, `UMaterialFunctionInstance` was mis-parented, the expression node was used as the asset class, or a graph cookbook was used as this proof.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `UMaterialFunction` parent is `UMaterialFunctionInterface`
- [ ] `UMaterialFunctionInstance` parent is `UMaterialFunctionInterface`
- [ ] Expression call node was not used as the asset class
- [ ] Layer types were left to `ue-riged-material-layers`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UMaterialFunctionInterface`, `UMaterialFunction` and `UMaterialFunctionInstance` are present. A live function asset was not authored in this staging pass. |
| 5.8.4 | The same types are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: function instances do not derive from `UMaterialFunction`.
- Forward-declares in expression headers are not the owning class definition.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Public/Materials/MaterialFunctionInterface.h`
- `Engine/Source/Runtime/Engine/Public/Materials/MaterialFunction.h`
- `Engine/Source/Runtime/Engine/Public/Materials/MaterialFunctionInstance.h`
<!-- skill-contract:end -->
