---
name: ue-aiinp-nne-runtime
description: "MUST use when an official Neural Network Engine model must be resolved or instanced and proven with a CCGS_AIINP NNE line (UNNEModelData, UE::NNE::GetRuntime, INNERuntimeCPU). Complements Learning Agents; do not treat NNE as a training loop."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, gameplay-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** AI / engine (official NNE model assets and runtime interfaces). Complements `ue-learning-agents-inference` (Learning Agents inference, not NNE) and `ue-aiinp-nne-denoiser` (path-tracing denoiser settings).

# Neural Network Engine runtime inference

This skill proves official NNE **inference**, not Learning Agents training and not the NNE Denoiser.

Owning types and functions (both pins):

- `UNNEModelData` is declared in `Engine/Source/Runtime/NNE/Public/NNEModelData.h` as `class UNNEModelData : public UObject`. `GetModelData(const FString& RuntimeName)` lives on this asset; it does not replace runtime lookup.
- Runtime lookup is `UE::NNE::GetRuntime(const FString& Name)` and the template `UE::NNE::GetRuntime<T>(const FString& Name)` in `NNE.h`, returning `TWeakInterfacePtr<INNERuntime>`. Do not attach `GetRuntime` to `UNNEModelData`.
- `INNERuntime` is declared in `NNERuntime.h` (UInterface wrapper `UNNERuntime`). Comments there point at `INNERuntimeCPU`, `INNERuntimeGPU` and `INNERuntimeRDG` for model creation from a `UNNEModelData` asset.
- CPU path (both pins): `INNERuntimeCPU::CanCreateModelCPU` / `CreateModelCPU(const TObjectPtr<UNNEModelData> ModelData)` then `UE::NNE::IModelCPU::CreateModelInstanceCPU()`. Call `UE::NNE::GetRuntime<INNERuntimeCPU>(RuntimeName)` to get a CPU runtime.

Official runtime plugins (do not invent names):

- `NNERuntimeORT` — Beta (`IsBetaVersion: true`, `IsExperimentalVersion: false`), `EnabledByDefault: false`. Present-but-limited (Beta), not absent and not Experimental.
- Experimental (do not require as a production runtime): `NNERuntimeBasicCpu`, `NNERuntimeCoreML`, `NNERuntimeIREE`, `NNERuntimeRDG`.

5.8-only (never require on 5.7.4): plugin `NNEModelTests` under `Engine/Plugins/Experimental/NNE` (that directory is missing on 5.7.4).

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP NNE pin=<5.7.4|5.8.4> asset=<path> runtime=<name> iface=<INNERuntimeCPU|INNERuntimeGPU|INNERuntimeRDG> created=<0|1>`

FAIL if the line is missing, if `GetRuntime` was attached to `UNNEModelData`, if an Experimental runtime was required as production, if `NNEModelTests` was required on 5.7.4, or if `created` is 0 when instancing was required.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, resolve UNNEModelData <ASSET> with UE::NNE::GetRuntime or GetRuntime<INNERuntimeCPU>(<RUNTIME>) and CreateModelCPU / CreateModelInstanceCPU. Do not attach GetRuntime to UNNEModelData. Treat NNERuntimeORT as Beta. Do not require Experimental IREE/RDG/BasicCpu/CoreML as production. Do not require NNEModelTests on 5.7.4. Emit CCGS_AIINP NNE and FAIL if created is 0 when instancing was required.`
2. `Leave Learning Agents to ue-learning-agents-inference. Leave NNE Denoiser settings to ue-aiinp-nne-denoiser. Leave ML Deformer to ue-motion-deformers.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an official NNE model must be resolved or instanced and emit `CCGS_AIINP NNE`. Do NOT use it for: Learning Agents training or inference (`ue-learning-agents-*`), NNE Denoiser settings (`ue-aiinp-nne-denoiser`), or ML Deformer (`ue-motion-deformers`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `UNNEModelData` asset, the runtime name, and whether a CPU, GPU or RDG interface is required.
3. Confirm on this pin that lookup is `UE::NNE::GetRuntime` / `GetRuntime<T>`, that model creation lives on `INNERuntimeCPU` (or GPU/RDG) and not on `UNNEModelData`, and that the chosen runtime plugin's Beta/Experimental flag is recorded. Do not require `NNEModelTests` on 5.7.4.
4. After a lock and "May I write this to [paths]?", enable only approved runtimes. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP NNE`. FAIL if `GetRuntime` was mis-owned or `created` is 0 when required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER attach `UE::NNE::GetRuntime` to `UNNEModelData`; it lives in namespace `UE::NNE`.
- NEVER require Experimental NNE runtimes (`NNERuntimeIREE`, `NNERuntimeRDG`, `NNERuntimeBasicCpu`, `NNERuntimeCoreML`) as production defaults; mark them Experimental.
- NEVER require `NNEModelTests` on 5.7.4 (the plugin directory is 5.8-only).
- NEVER treat this skill as a Learning Agents or ML Deformer proof.

### 4. Definition of Done (evidence required)

- Required evidence: the `UNNEModelData` path, the runtime name and interface, and a `CCGS_AIINP NNE pin=... asset=... runtime=... iface=... created=<0|1>` line.
- FAIL if the line is missing, `GetRuntime` was mis-owned, an Experimental runtime was required as production, `NNEModelTests` was required on 5.7.4, or `created` is 0 when required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `GetRuntime` owner is `UE::NNE`, not `UNNEModelData`
- [ ] CPU create path used `INNERuntimeCPU::CreateModelCPU` then `IModelCPU::CreateModelInstanceCPU`
- [ ] `NNERuntimeORT` treated as Beta, not Experimental and not absent
- [ ] 5.8-only `NNEModelTests` was not required on 5.7.4

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UNNEModelData`, `UE::NNE::GetRuntime`, `INNERuntime` / `INNERuntimeCPU` / `INNERuntimeGPU` / `INNERuntimeRDG`, and `NNERuntimeORT` (Beta) are present. Experimental runtimes are present. `NNEModelTests` is absent. A live model instance was not created in this staging pass. |
| 5.8.4 | The same core types and `NNERuntimeORT` are present. `NNEModelTests` exists under `Engine/Plugins/Experimental/NNE` and must not be back-ported as a 5.7.4 requirement. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `GetRuntime` is `UE::NNE::GetRuntime`, not a method on `UNNEModelData`.
- 5.8.4 only: `NNEModelTests` appears under `Engine/Plugins/Experimental/NNE`; that directory is missing on 5.7.4.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Source/Runtime/NNE/Public/NNE.h`
- `Engine/Source/Runtime/NNE/Public/NNERuntime.h`
- `Engine/Source/Runtime/NNE/Public/NNERuntimeCPU.h`
- `Engine/Source/Runtime/NNE/Public/NNEModelData.h`
- `Engine/Plugins/NNE/NNERuntimeORT/NNERuntimeORT.uplugin`
<!-- skill-contract:end -->
