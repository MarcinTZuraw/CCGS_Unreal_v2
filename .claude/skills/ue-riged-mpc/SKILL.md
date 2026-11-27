---
name: ue-riged-mpc
description: "MUST use when a Material Parameter Collection is set or read at runtime and proven with a CCGS_RIGED MPC line. Collection setters are on UKismetMaterialLibrary, not on UMaterialParameterCollection."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, gameplay-programmer, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Materials / engine (official MPC asset and Kismet library setters). Complements `ue-cpp-materials-rendering` (broad C++ materials/rendering, mentions MPC) and `ue-riged-mid-runtime` (dynamic material instances).

# Material parameter collections

Owning types (both pins):

- `UMaterialParameterCollection` is declared in `MaterialParameterCollection.h` as `class UMaterialParameterCollection : public UObject`. Do not treat a forward-declare in `MaterialFunctionInterface.h` as the owner.
- `UMaterialParameterCollectionInstance` is declared in `MaterialParameterCollectionInstance.h` as `class UMaterialParameterCollectionInstance : public UObject`.

Runtime set/get for collection parameters is on **`UKismetMaterialLibrary`** (`KismetMaterialLibrary.h`, `UCLASS` meta `ScriptName="MaterialLibrary"`), not on the collection UObject and not on `UMaterialInstanceDynamic`:

- `UKismetMaterialLibrary::SetScalarParameterValue(UObject* WorldContextObject, UMaterialParameterCollection* Collection, FName ParameterName, float ParameterValue)`
- `SetVectorParameterValue(..., const FLinearColor& ParameterValue)`
- `GetScalarParameterValue` / `GetVectorParameterValue` with the same world-context + collection signature

Do not call `UMaterialInstanceDynamic::SetScalarParameterValue` as an MPC proof (that MID method has a different owner and no collection argument). Do not invent `UMaterialParameterCollection::SetScalarParameterValue`.

On 5.7.4 use `-RenderOffScreen` if the editor or a cooker host is launched, never `-nullrhi`.

Proof line:

`CCGS_RIGED MPC pin=<5.7.4|5.8.4> collection=<path> setter=UKismetMaterialLibrary param=<name> set=<0|1>`

FAIL if the line is missing, if the setter was attached to `UMaterialParameterCollection` or `UMaterialInstanceDynamic`, if `UMaterialParameterCollectionInstance` was used as the setter owner, or if `set` is 0 when a set was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, set parameter <PARAM> on Material Parameter Collection <MPC> using UKismetMaterialLibrary::SetScalarParameterValue or SetVectorParameterValue (world context + collection). Do not call UMaterialInstanceDynamic::SetScalarParameterValue as this proof. Emit CCGS_RIGED MPC and FAIL if the setter is attached to the collection UObject.`
2. `Leave MID CreateDynamicMaterialInstance and MID setters to ue-riged-mid-runtime. Leave the broad C++ rendering catalogue to ue-cpp-materials-rendering.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Material Parameter Collection must be set or read at runtime and emit `CCGS_RIGED MPC`. Do NOT use it for: MID parameter setters (`ue-riged-mid-runtime`), or the broad C++ materials catalogue (`ue-cpp-materials-rendering`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `UMaterialParameterCollection` asset, the parameter name, and the scalar or vector value.
3. Confirm on this pin that set/get lives on `UKismetMaterialLibrary` with a world-context and collection argument. Do not use `UMaterialInstanceDynamic::SetScalarParameterValue` as this proof.
4. After a lock and "May I write this to [paths]?", apply approved values only. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RIGED MPC`. FAIL if the setter was mis-owned or `set` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER attach collection SetScalarParameterValue to `UMaterialInstanceDynamic` or to `UMaterialParameterCollection` itself; the official setter is `UKismetMaterialLibrary`.
- NEVER treat a forward-declare of `UMaterialParameterCollection` in `MaterialFunctionInterface.h` as the defining header.
- NEVER use this skill as a MID instance proof.

### 4. Definition of Done (evidence required)

- Required evidence: the collection path, the `UKismetMaterialLibrary` call used, and a `CCGS_RIGED MPC pin=... collection=... setter=UKismetMaterialLibrary param=... set=<0|1>` line.
- FAIL if the line is missing, the setter was attached to the wrong class, or `set` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Setter/getter owner is `UKismetMaterialLibrary`
- [ ] Collection type is `UMaterialParameterCollection`
- [ ] MID setters were not used as this proof
- [ ] Defining header is `MaterialParameterCollection.h`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UMaterialParameterCollection`, `UMaterialParameterCollectionInstance` and `UKismetMaterialLibrary` collection setters are present. A live MPC write was not executed in this staging pass. |
| 5.8.4 | The same types and library methods are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the same function name `SetScalarParameterValue` exists on MID and on `UKismetMaterialLibrary` with different signatures and owners.
- Vector collection values use `FLinearColor` on the Kismet library.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Public/Materials/MaterialParameterCollection.h`
- `Engine/Source/Runtime/Engine/Public/Materials/MaterialParameterCollectionInstance.h`
- `Engine/Source/Runtime/Engine/Classes/Kismet/KismetMaterialLibrary.h`
<!-- skill-contract:end -->
