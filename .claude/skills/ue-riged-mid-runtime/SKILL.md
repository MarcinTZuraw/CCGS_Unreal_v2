---
name: ue-riged-mid-runtime
description: "MUST use when a runtime material instance is created or parameterised and proven with a CCGS_RIGED MID line. CreateDynamicMaterialInstance has several owners; MID setters live on UMaterialInstanceDynamic."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, engine-programmer, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Control Rig runtime, Physics Control, IK Rig runtime, Editor Utility Widgets and Blueprints, Editor Scripting Utilities, Python editor scripting, Scriptable Tools, material functions and layers, material parameter collections, and runtime material instances named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay / materials (official MID creation owners and parameter setters). Complements `ue-cpp-materials-rendering` (broad C++ MID/MPC/RT catalogue) and `ue-riged-mpc` (collection setters on `UKismetMaterialLibrary`).

# Runtime material instances (MID vs MIC)

Type hierarchy (both pins):

- `UMaterialInstance` is declared in `MaterialInstance.h` as `class UMaterialInstance : public UMaterialInterface`.
- `UMaterialInstanceDynamic` (`MaterialInstanceDynamic.h`) and `UMaterialInstanceConstant` (`MaterialInstanceConstant.h`) both subclass `UMaterialInstance`. A MIC is not a runtime-created MID.

`CreateDynamicMaterialInstance` has **multiple official owners** — quote the one actually called:

- `UPrimitiveComponent::CreateDynamicMaterialInstance(int32 ElementIndex, UMaterialInterface* SourceMaterial = NULL, FName OptionalName = NAME_None)`
- `UDecalComponent::CreateDynamicMaterialInstance()` (no element index; different signature)
- `UKismetMaterialLibrary::CreateDynamicMaterialInstance(UObject* WorldContextObject, UMaterialInterface* Parent, FName OptionalName = NAME_None, EMIDCreationFlags CreationFlags = EMIDCreationFlags::None)`

`EMIDCreationFlags` is present with `None` and `Transient`. It is not absent.

Deprecated, not absent (owner `UPrimitiveComponent`): `CreateMIDForElement` and `CreateMIDForElementFromMaterial` are marked `DeprecatedFunction` with message "Use CreateDynamicMaterialInstance instead." Do not use them for new work; do not describe them as missing.

Parameter setters on the MID itself (owner `UMaterialInstanceDynamic`): `SetScalarParameterValue(FName, float)`, `SetScalarParameterValueByInfo`. Mesh-wide convenience `UMeshComponent::SetScalarParameterValueOnMaterials` is a different function on a different class. Collection setters stay in `ue-riged-mpc`.

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_RIGED MID pin=<5.7.4|5.8.4> owner=<UPrimitiveComponent|UDecalComponent|UKismetMaterialLibrary> mid=<path|-> param=<name|-> set=<0|1>`

FAIL if the line is missing, if `CreateDynamicMaterialInstance` was attached to `UMaterialInstanceDynamic`, if a deprecated `CreateMIDForElement` was used as the current API, if an MPC setter was used as this proof, or if `set` is 0 when a parameter write was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, create a UMaterialInstanceDynamic for <COMPONENT_OR_CONTEXT> by calling CreateDynamicMaterialInstance on the correct owner (UPrimitiveComponent with ElementIndex, UDecalComponent, or UKismetMaterialLibrary) and set <PARAM> via UMaterialInstanceDynamic::SetScalarParameterValue. Do not use deprecated CreateMIDForElement. Do not use the MPC library setter as this proof. Emit CCGS_RIGED MID and FAIL if creation is attached to UMaterialInstanceDynamic.`
2. `Leave Material Parameter Collections to ue-riged-mpc. Leave the C++ materials/rendering catalogue to ue-cpp-materials-rendering.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a runtime material instance must be created or parameterized and emit `CCGS_RIGED MID`. Do NOT use it for: Material Parameter Collections (`ue-riged-mpc`), or the broad C++ rendering catalogue (`ue-cpp-materials-rendering`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the component or library that will create the MID, the parent material, and any parameter to set.
3. Confirm the chosen `CreateDynamicMaterialInstance` owner and signature on this pin. Confirm MID setters on `UMaterialInstanceDynamic`. Treat `CreateMIDForElement` as deprecated, not absent. Do not use `UKismetMaterialLibrary` collection setters as this proof.
4. After a lock and "May I write this to [paths]?", create and parameterize only approved instances. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RIGED MID`. FAIL if creation was attached to `UMaterialInstanceDynamic` or a deprecated API was used as current.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RIGED` line is missing or when a written FAIL threshold is crossed.
- NEVER attach `CreateDynamicMaterialInstance` to `UMaterialInstanceDynamic`; quote `UPrimitiveComponent`, `UDecalComponent` or `UKismetMaterialLibrary`.
- NEVER describe `CreateMIDForElement` as absent; it is present and deprecated.
- NEVER use `UKismetMaterialLibrary::SetScalarParameterValue` (collection signature) as a MID proof.

### 4. Definition of Done (evidence required)

- Required evidence: the creation owner and signature, the MID object, any setter used, and a `CCGS_RIGED MID pin=... owner=<class> mid=... param=... set=<0|1>` line.
- FAIL if the line is missing, creation was attached to `UMaterialInstanceDynamic`, a deprecated CreateMID API was used as current, an MPC setter was used as this proof, or `set` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `CreateDynamicMaterialInstance` owner matches the signature used
- [ ] MID setters used `UMaterialInstanceDynamic`
- [ ] `CreateMIDForElement` treated as deprecated, not absent
- [ ] Collection setters were left to `ue-riged-mpc`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | The three `CreateDynamicMaterialInstance` overloads, `EMIDCreationFlags` (`None`, `Transient`), MID/MIC types and deprecated `CreateMIDForElement` are present. A live MID was not created in this staging pass. |
| 5.8.4 | The same types, overloads and flags are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `UDecalComponent::CreateDynamicMaterialInstance()` has no element index; do not call the primitive-component signature on a decal.
- `SetScalarParameterValue` exists on both MID and `UKismetMaterialLibrary` (MPC); quote the owner that was actually called.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Classes/Components/PrimitiveComponent.h`
- `Engine/Source/Runtime/Engine/Classes/Components/DecalComponent.h`
- `Engine/Source/Runtime/Engine/Classes/Kismet/KismetMaterialLibrary.h` (`EMIDCreationFlags`)
- `Engine/Source/Runtime/Engine/Public/Materials/MaterialInstanceDynamic.h`
- `Engine/Source/Runtime/Engine/Public/Materials/MaterialInstanceConstant.h`
<!-- skill-contract:end -->
