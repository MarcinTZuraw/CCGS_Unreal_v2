---
name: ue-ik-batch-retarget-python
description: "MUST use when animation sequences, blendspaces or montages are batch-duplicated and retargeted through Python or Blueprint via UIKRetargetBatchOperation, incl. animal families. Complements ue-ik-retargeting and ue-ik-rig-setup."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, unreal-specialist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 engine trees. No text was copied from unlicensed skill collections. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Complements:** `ue-ik-retargeting` for retargeter ops; `ue-ik-rig-setup` for the source and target IK Rigs this command requires.

# Batch IK retarget from Python

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

`UIKRetargetBatchOperation` duplicates a list of animation assets and retargets the copies from a source skeletal mesh onto a target skeletal mesh using a `UIKRetargeter`. This is the path for family transfers (cat clips onto puma or lion, a horse-family member onto another horse-family mesh) once both IK Rigs and the retargeter already exist.

The public function is pin-specific:

- 5.7.4: only `DuplicateAndRetarget(AssetsToRetarget, SourceMesh, TargetMesh, IKRetargetAsset, Search, Replace, Prefix, Suffix, bIncludeReferencedAssets, bOverwriteExistingFiles)` exists. There is no `FIKRetargetBatchOperationInputs` and no `RunBatchRetarget`.
- 5.8.4: `RunBatchRetarget(const FIKRetargetBatchOperationInputs& Inputs)` is the current API. `DuplicateAndRetarget` is still present but marked `UE_DEPRECATED(5.8, "DuplicateAndRetarget is deprecated. Use RunBatchRetarget instead.")`. The 5.8 input struct adds `InOverrideSetNames`, `TargetPath`, `bUseSourcePath` and `bRetainAdditiveFlags`.

`FIKRetargetBatchOperationContext::IsValid` on both pins requires SourceMesh, TargetMesh, IKRetargetAsset, and `SourceMesh != TargetMesh`.

## Identifiers checked in the installed trees (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 | Header |
|---|---|---|---|
| `UIKRetargetBatchOperation` | available | available | `Engine/Plugins/Animation/IKRig/Source/IKRigEditor/Public/RetargetEditor/IKRetargetBatchOperation.h` |
| `DuplicateAndRetarget` | available (the only Blueprint/Python entry) | available but deprecated in 5.8 | same |
| `RunBatchRetarget` | not available | available | same (5.8.4 only) |
| `FIKRetargetBatchOperationInputs` | not available | available | same (5.8.4 only) |
| `OverrideSetNames` on the batch context | not available | available | 5.8.4 context struct |

## Editor invocation

Resolve the engine root with `python tools/ue_engine_path.py`. Run:

`<engine_root>/Engine/Binaries/Win64/UnrealEditor-Cmd.exe` `"<uproject>"` `-unattended -nosplash -stdout -UTF8Output -RenderOffScreen -ExecutePythonScript="<batch_retarget.py>"`

On 5.7.4 NEVER pass `-nullrhi`. The script must call the pin-correct function, then `unreal.log` a line `CCGS_IK_BATCH_RETARGET pin=<pin> api=<DuplicateAndRetarget|RunBatchRetarget> src=<mesh> dst=<mesh> in=<n> out=<n> assets=<paths> result=PASS|FAIL`.

A zero-length returned `TArray<FAssetData>` is FAIL (no clips were produced). Source mesh equal to target mesh is FAIL. Do not use Compatible Skeletons as a substitute for this path when proportions or bone lengths differ.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence. Anything not run is `NOT ASSESSED`, never PASS.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when animation sequences, blendspaces or montages are batch-duplicated and retargeted through `UIKRetargetBatchOperation` from Python or Blueprint, including species-family transfers. Do NOT use it for: authoring the IK Rig (`ue-ik-rig-setup`); editing retargeter ops such as Foot Definition or Spatially Aware (`ue-ik-retargeting`); Control Rig (`ue-control-rig-authoring`); packing or Insights captures.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `UIKRetargeter` asset, source and target `USkeletalMesh`, the list of animation assets, naming rules (search/replace/prefix/suffix), overwrite flag, and on 5.8.4 only any override-set names and target path.
3. Confirm both IK Rigs used by the retargeter already exist and share chain names (`ue-ik-rig-setup`); if they do not, stop and send the work there.
4. On 5.7.4 call only `DuplicateAndRetarget`. On 5.8.4 call `RunBatchRetarget` with `FIKRetargetBatchOperationInputs`. NEVER call `RunBatchRetarget` on 5.7.4. NEVER call the deprecated `DuplicateAndRetarget` on 5.8.4 unless a written exemption names the pin and reason.
5. Reject the run (FAIL) when source mesh and target mesh are the same object, when the retargeter is missing, or when the input asset list is empty.
6. Launch the editor command in the text above. The script logs `CCGS_IK_BATCH_RETARGET` with the API actually used and every output asset path.
7. After the run, confirm each listed output asset exists and is not a zero-byte or unsaved package. Review at least one representative clip for obvious root or foot errors; a visual review that could not be done is CONCERNS, not PASS.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call `RunBatchRetarget` or construct `FIKRetargetBatchOperationInputs` on 5.7.4; those identifiers are not in that tree.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report success when the returned asset array is empty, or when source and target meshes are the same.
- NEVER use Compatible Skeletons to hide a proportion change that should have been retargeted.
- NEVER overwrite existing animation packages unless `bOverwriteExistingFiles` was explicitly approved ("May I write this to [path]?").

### 4. Definition of Done (evidence required)

- Required evidence: the editor command, exit code 0, the `Saved/Logs` line `CCGS_IK_BATCH_RETARGET` naming the pin, the API (`DuplicateAndRetarget` or `RunBatchRetarget`), input count and every output path, and confirmation that those packages exist.
- FAIL if the API used does not match the pin rule in step 4, if the output list is empty, if a listed package is missing, or if the process crashed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] The pin-correct batch function was used (5.7.4: `DuplicateAndRetarget`; 5.8.4: `RunBatchRetarget`)
- [ ] Source and target meshes are different assets and match the retargeter's IK Rigs
- [ ] Family transfers reuse the same chain names already verified on both IK Rigs
- [ ] On 5.8.4, override-set names exist on the retargeter before they are passed in `InOverrideSetNames`
- [ ] Output packages exist and the log lists every one
- [ ] Overwrite was not enabled without a written "May I write" approval

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UIKRetargetBatchOperation::DuplicateAndRetarget` available. `RunBatchRetarget` and `FIKRetargetBatchOperationInputs` not present. Behaviour of a live batch was not run. |
| 5.8.4 | `RunBatchRetarget` and `FIKRetargetBatchOperationInputs` available (adds override sets, target path, use-source-path, retain-additive-flags). `DuplicateAndRetarget` present but deprecated in 5.8. Behaviour of a live batch was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: copying a 5.8 Python sample that constructs `IKRetargetBatchOperationInputs` will fail; stay on the ten-argument `DuplicateAndRetarget`. `-nullrhi` is forbidden here too.
- 5.8.4: `DuplicateAndRetarget` still compiles but is deprecated; new scripts must use `RunBatchRetarget`. Override set names that are not stored on the retargeter asset are not valid inputs.
- Both pins: `IsValid` requires source mesh != target mesh. The batch also duplicates referenced assets when `bIncludeReferencedAssets` is true; unexpected blendspace or montage copies are not a success to be ignored.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the installed 5.7.4 and 5.8.4 trees on 2026-11-17.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/IKRetargetBatchOperation?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/IKRetargetBatchOperation?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/IKRetargetBatchOperationInputs?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine?application_version=5.8
<!-- skill-contract:end -->
