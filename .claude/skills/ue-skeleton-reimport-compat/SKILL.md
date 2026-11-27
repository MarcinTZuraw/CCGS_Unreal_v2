---
name: ue-skeleton-reimport-compat
description: "MUST use when a skeleton is reimported, a skeletal mesh is rebound, or Compatible Skeletons are edited: bone-tree or parent-chain changes that break compatibility are FAIL. Complements ue-import-interchange."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-lead, unreal-specialist, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 engine trees. No text was copied from unlicensed skill collections. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Complements:** `ue-import-interchange` (does not itself decide skeleton FAIL rules); `ue-skeletal-editor-blendshapes` (editing a shared skeleton); `ue-ik-batch-retarget-python` (use retargeting when proportions differ).

# Skeleton compatibility and reimport conflicts

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

`USkeleton` stores a bone tree that every animation asset and skinned mesh on that skeleton depends on. The engine exposes `CompatibleSkeletons` (an array of soft pointers), `AddCompatibleSkeleton`, `AddCompatibleSkeletonSoft`, `RemoveCompatibleSkeleton`, `GetCompatibleSkeletons`, and `IsCompatibleMesh`. The header states that Compatible Skeletons is not bi-directional: skeleton A listing B can use animation that originated on B; the reverse is not implied.

`IsCompatibleMesh` documents its own checks, including that the parent chain must match (a tree A->B->C fails against a ref pose A->C) and that more than 50 percent of bones must match. A reimport that changes the bone tree or parent chain so that `IsCompatibleMesh` becomes false is FAIL. Do not "fix" that by silently appending the old skeleton to `CompatibleSkeletons`.

Compatible Skeletons is also the wrong tool for different body plans (cat versus horse, or a hybrid whose chain set does not match). Those transfers belong to IK Rig plus batch retarget. Use Compatible Skeletons only for animation sharing across skeletons that actually pass the compatibility checks.

On 5.8.4, `CachedSoftObjectPtr` is marked `UE_DEPRECATED(5.7, "CachedSoftObjectPtr is no longer used and has been deprecated.")`. Do not author new code against it on either pin.

## Identifiers checked in the installed trees (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 | Header |
|---|---|---|---|
| `USkeleton`, `CompatibleSkeletons`, `GetCompatibleSkeletons` | available | available | `Engine/Source/Runtime/Engine/Classes/Animation/Skeleton.h` |
| `AddCompatibleSkeleton`, `AddCompatibleSkeletonSoft`, `RemoveCompatibleSkeleton` | available | available | same |
| `bUseRetargetModesFromCompatibleSkeleton` | available | available | same |
| `IsCompatibleMesh` | available | available | same |
| `IsCompatibleForEditor`, `GetCompatibleSkeletonAssets` | available | available | same |
| `CachedSoftObjectPtr` | present | present but deprecated since 5.7 | same |

## Editor invocation

Resolve the engine root with `python tools/ue_engine_path.py`. After any skeletal reimport, or before marking a skeleton pair compatible, run:

`<engine_root>/Engine/Binaries/Win64/UnrealEditor-Cmd.exe` `"<uproject>"` `-unattended -nosplash -stdout -UTF8Output -RenderOffScreen -ExecutePythonScript="<skeleton_compat_check.py>"`

The script must compare the skeleton (and, when a mesh is supplied, `IsCompatibleMesh`) and log `CCGS_SKELETON_COMPAT pin=<pin> skeleton=<path> mesh=<path-or-none> compatible_mesh=<0|1> added_compat=<0|1> bone_tree_changed=<0|1> result=PASS|FAIL`. On 5.7.4 NEVER pass `-nullrhi`.

`bone_tree_changed=1` with `compatible_mesh=0` is always FAIL. `added_compat=1` is allowed only when the user approved the write and `IsCompatibleMesh` / the documented compatibility rules still hold.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence. Anything not run is `NOT ASSESSED`, never PASS.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a skeleton or skeletal mesh is reimported, when a mesh is rebound to a skeleton, or when `CompatibleSkeletons` is read or changed. Do NOT use it for: Interchange planning of a static fixture (`ue-import-interchange`); sculpting blendshapes (`ue-skeletal-editor-blendshapes`); IK batch retarget of different proportions (`ue-ik-batch-retarget-python`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `USkeleton` path, the skinned mesh if one was reimported, a snapshot of bone names and parent indices taken before the change (if a reimport already happened without a snapshot, say so), and any proposed Compatible Skeletons edit.
3. Run the editor command in the text above. The script must call `IsCompatibleMesh` when a mesh is present, and must list `GetCompatibleSkeletons`.
4. If the bone tree or parent chain changed so that `IsCompatibleMesh` is false, verdict is FAIL. Do not append Compatible Skeletons to hide that result.
5. If someone proposes Compatible Skeletons for different body plans (for example cat versus horse) or for a hybrid whose chains do not match, reject it and point them at `ue-ik-rig-setup` plus `ue-ik-batch-retarget-python`.
6. Any edit to `CompatibleSkeletons` (`AddCompatibleSkeleton` / `AddCompatibleSkeletonSoft`) requires a lock and "May I write this to [path]?". Remind that the relationship is not bi-directional.
7. Write the `CCGS_SKELETON_COMPAT` log line. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER treat a bone-tree or parent-chain change that fails `IsCompatibleMesh` as anything other than FAIL.
- NEVER silently add a skeleton to `CompatibleSkeletons` to make a broken reimport look compatible.
- NEVER treat Compatible Skeletons as bi-directional.
- NEVER use Compatible Skeletons in place of IK retargeting for different body plans.
- NEVER author new code against `CachedSoftObjectPtr` (deprecated).
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.

### 4. Definition of Done (evidence required)

- Required evidence: the editor command, exit code 0, the `Saved/Logs` line `CCGS_SKELETON_COMPAT` with pin, skeleton path, mesh path, `compatible_mesh`, `bone_tree_changed` and `result`, plus the before/after bone-name list when a reimport occurred.
- FAIL if `bone_tree_changed=1` and `compatible_mesh=0`, if Compatible Skeletons was edited without approval, or if the process crashed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] A pre-change bone-name and parent-index list exists, or the report states that it does not and therefore cannot claim "unchanged"
- [ ] `IsCompatibleMesh` was called when a skinned mesh is in scope
- [ ] Parent-chain mismatches (A->B->C versus A->C) were treated as FAIL
- [ ] Compatible Skeletons was not used to paper over a failed compatibility check
- [ ] The non-bidirectional rule was respected if a pair was added
- [ ] Different body plans were sent to IK retargeting instead of Compatible Skeletons

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `AddCompatibleSkeleton`, `AddCompatibleSkeletonSoft`, `CompatibleSkeletons`, `IsCompatibleMesh`, `IsCompatibleForEditor` present. `CachedSoftObjectPtr` present; do not use it in new code. Live reimport behaviour was not run. |
| 5.8.4 | The same compatibility APIs are present. `CachedSoftObjectPtr` is explicitly deprecated. Live reimport behaviour was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort the editor. A reimport through Interchange that changes materials or skeleton structure must still be judged here; do not assume Interchange preserved the bone tree without the log line.
- 5.8.4: do not read or write `CachedSoftObjectPtr`. Compatibility rules are otherwise the same as 5.7.4 in the header text that was compared.
- Both pins: `IsCompatibleMesh` is not "same asset name"; it checks parent chains and a greater-than-50-percent bone match. Listing a skeleton in `CompatibleSkeletons` does not make `IsCompatibleMesh` return true.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the installed 5.7.4 and 5.8.4 trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Classes/Animation/Skeleton.h` on both pins
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Skeleton?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Skeleton?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/Skeleton/AddCompatibleSkeleton?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/Skeleton/AddCompatibleSkeleton?application_version=5.8
<!-- skill-contract:end -->
