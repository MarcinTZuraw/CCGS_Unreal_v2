---
name: ue-ik-rig-setup
description: "MUST use when an IK Rig asset is authored or checked for a character or animal-family skeleton: preview mesh, retarget root, retarget chains, goals and solvers. Complements ue-ik-retargeting (retargeter op stack)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [unreal-specialist, gameplay-programmer, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 engine trees. No text was copied from unlicensed skill collections. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Complements:** `ue-ik-retargeting` (retargeter ops, Spatially Aware, Foot Definition). This skill stops at the IK Rig asset itself.

# IK Rig setup for character and animal-family skeletons

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

An IK Rig (`UIKRigDefinition`) describes one skeleton: the preview mesh, the retarget root, named retarget chains, goals, and a solver stack. A later IK Retargeter asset then points at a source IK Rig and a target IK Rig. Family transfers such as cat to puma or lion, or members of a horse family, start here: each species gets its own IK Rig with the same chain names before any clip is duplicated.

Do not use this skill to run the batch retarget (`ue-ik-batch-retarget-python`), to author Control Rig (`ue-control-rig-authoring`), or to decide skeleton compatibility after a reimport (`ue-skeleton-reimport-compat`).

## Identifiers checked in the installed trees (2026-11-17)

Presence of a name is not proof that signatures or behaviour match across pins; behaviour of the editor UI was not run.

| Identifier | 5.7.4 | 5.8.4 | First hit (5.7.4 path unless noted) |
|---|---|---|---|
| `UIKRigDefinition` | available | available | `Engine/Plugins/Animation/IKRig/Source/IKRig/Public/AnimNodes/AnimNode_IKRig.h` |
| `UIKRigController` | available | available | `Engine/Plugins/Animation/IKRig/Source/IKRig/Public/Rig/IKRigDefinition.h` |
| `SetSkeletalMesh` | available | available | `Engine/Plugins/Animation/IKRig/Source/IKRigEditor/Public/RigEditor/IKRigController.h` |
| `AddSolver` (FString package path, or `UScriptStruct*`) | available | available | same header; comment documents `/Script/IKRig.FullBodyIKSolver` as the package-path form |
| `GetSolverController`, `AddNewGoal`, `SetGoalBone`, `AddBoneSetting` | available | available | same header |
| `AddRetargetChain`, `GetRetargetChains`, `SetRetargetRoot` | available | available | same header |
| `UIKRigFBIKSolver` (legacy UObject wrapper) | available | available | `Engine/Plugins/Animation/IKRig/Source/IKRig/Public/Rig/Solvers/IKRigFullBodyIK.h` |
| `FIKRigFullBodyIKSolver`, `FIKRigPoleSolver`, `FIKRigBodyMoverSolver`, `FIKRigSetTransform` | available | available | headers under `Engine/Plugins/Animation/IKRig/Source/IKRig/Public/Rig/Solvers/` |
| Plugin `IKRig` | available, EnabledByDefault true | available, EnabledByDefault true | already recorded by `ue-ik-retargeting` |

`UIKRigController::GetController` is called from `IKRigEditorController.cpp` on both pins. Confirm the exact Python binding name with `dir(unreal.IKRigController)` on the active pin; do not invent a helper.

## Workflow

Create or load a `UIKRigDefinition`. Obtain `UIKRigController`. Bind the preview skeletal mesh with `SetSkeletalMesh` and stop if it returns false. Set the retarget root with `SetRetargetRoot` to the pelvis/hip bone used by that species. Add named chains with `AddRetargetChain(ChainName, StartBoneName, EndBoneName, GoalName)` so source and target family members share chain names (for example `Spine`, `LegIK_L`, `LegIK_R`, `Tail` when the skeleton actually has a tail). Create goals with `AddNewGoal` and attach them with `SetGoalBone`. Add solvers with `AddSolver` using the documented package path (example in the header: `/Script/IKRig.FullBodyIKSolver`). Read the stack back with `GetRetargetChains` and `GetSolverUniqueName`.

Hybrids (mixed family traits) are allowed only when every required chain has a start bone, end bone and goal on both the source and the target IK Rig. A missing chain is a setup failure, not something to fix later in the retargeter.

## Editor invocation (no hardcoded engine path)

Resolve the engine root with `python tools/ue_engine_path.py`. Then run the editor command:

`<engine_root>/Engine/Binaries/Win64/UnrealEditor-Cmd.exe` `"<uproject>"` `-unattended -nosplash -stdout -UTF8Output -RenderOffScreen -ExecutePythonScript="<setup_ik_rig.py>"`

`-ExecutePythonScript` is parsed by `EditorPythonExecuter` in the Python Script plugin on both pins and is for the editor, not a commandlet. On 5.7.4 NEVER pass `-nullrhi` (the editor can abort with `Null assigned to TNotNull`). Use `-RenderOffScreen` on both pins.

The Python script must emit one `unreal.log` line of the form `CCGS_IK_RIG_SETUP pin=<pin> asset=<path> root=<bone> chains=<n>:<names> solvers=<n>:<names> result=PASS|FAIL` and must exit with a non-zero status on FAIL.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence. Anything not run is `NOT ASSESSED`, never PASS.

## Auto-characterize and DCC source pack (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Modules in the `IKRig` plugin | `IKRig`, `IKRigDeveloper`, `IKRigEditor` | same plus `IKRigUAF` (not used by this skill) | `Engine/Plugins/Animation/IKRig/Source/*/*.Build.cs` |
| `UIKRigController::GetController` (static, BlueprintCallable, display name "Get IK Rig Controller") | available | available | `IKRigEditor/Public/RigEditor/IKRigController.h` |
| `ApplyAutoGeneratedRetargetDefinition()` / `ApplyAutoFBIK()` (BlueprintCallable, return bool) | available | available | same header |
| `AutoGenerateRetargetDefinition(FAutoCharacterizeResults&)`, `SetRetargetDefinition` (C++ only) | available | available | same header |
| Known template skeletons | 21 (UE4/UE5 Mannequin, Daz_3d, Mixamo, Reallusion CC4, Xsens, mGear, HumanIK, Vicon, OptiTrack, Sony Mocopi, Advanced Skeleton, Move One, Qualisys, Fortnite and FN creature templates, Rokoko) | 23: the same plus `Meshcapade` and `Blender Rigify` | `IKRigEditor/Private/RigEditor/IKRigAutoCharacterizer.cpp` |
| Automation tests in the plugin | none found | none found | search of `Engine/Plugins/Animation/IKRig/Source` for automation test macros |

How matching works (same file): the skeleton's bone names are compared with each template after the largest common prefix of all bone names is stripped (`GenerateCleanBoneNames`); the template with the most matching bones is used only when more than 10% of that template's bones were found (`MinScoreThreshold = 0.1f`, same on both pins); otherwise no template is used and the call returns false. A low threshold means a wrong template can win: always compare the chains it produced with the chain table from step 2. A prefix is stripped only when every bone shares it, so a root bone without the prefix keeps prefixed names (for example `DEF-`) unmatched.

`Blender Rigify` template (5.8.4 only): root `metarig`, pelvis `spine`, chains Spine `spine_001`..`spine_003`, Neck `spine_004`..`spine_005`, Head `spine_006`, legs `thigh_L`..`foot_L` / `thigh_R`..`foot_R` with foot IK goals, feet `toe_L` / `toe_R`, clavicles `shoulder_L` / `shoulder_R`, arms `upper_arm_L`..`hand_L` / `upper_arm_R`..`hand_R` with hand IK goals, and finger and metacarpal chains (`thumb_01_L`, `f_index_01_L`, `palm_01_L` ...). These are the Rigify metarig names after Interchange name sanitising (`.` becomes `_`, `InterchangeHelper.cpp`). The Blender export side is `docs/prompty/blender.md` (prompts blender-02 and blender-03).

Python (editor terminal process; confirm names with `dir(unreal.IKRigController)` on the pin). This needs `PythonScriptPlugin`, which is on the `engine_plugins` allowlist for both pins (`Q-ARCHITECTURE-002`) but must be enabled in the project `.uproject`; without it the Python step is "not applicable" and the same calls are made from the IK Rig editor or a Blueprint editor utility (`ApplyAutoGeneratedRetargetDefinition` is BlueprintCallable).

```python
import unreal
rig = unreal.load_asset("<IK Rig asset path>")
ctrl = unreal.IKRigController.get_controller(rig)
auto_chains = ctrl.apply_auto_generated_retarget_definition()
auto_fbik = ctrl.apply_auto_fbik()
unreal.log("CCGS_IK_RIG_AUTO pin={} auto_chains={} auto_fbik={}".format(
    unreal.SystemLibrary.get_engine_version(), int(auto_chains), int(auto_fbik)))
```

A false result is not an error to hide: it means the chain table from step 2 is applied by hand with `AddRetargetChain`, and the report says which template was expected. On 5.7.4 a Rigify skeleton has no template of its own; whatever template wins there is another layout, so the manual chain table is applied.

Genre profiles (genre ids from `.claude/docs/genres/genres.json`; genres whose core loop is carried by an animated character that shares or retargets clips): `tpp_action`, `action_adventure`, `fighting`, `stealth`, `survival_horror`, `rpg`, `sports`, `platformer`. Creature-heavy projects also read the FN creature templates as reference only; they are Epic skeleton layouts, not project content.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an IK Rig asset is created, edited or verified for a character or animal-family skeleton (preview mesh, retarget root, retarget chains, goals or solvers). Do NOT use it for: running a batch retarget (`ue-ik-batch-retarget-python`); IK Retargeter op-stack settings (`ue-ik-retargeting`); Control Rig authoring (`ue-control-rig-authoring`); skeleton reimport compatibility (`ue-skeleton-reimport-compat`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the target `UIKRigDefinition` path or a request to create one, the preview `USkeletalMesh`, the retarget-root bone, the required chain table (name, start bone, end bone, goal) and the solver package path.
3. Confirm the `IKRig` plugin is enabled for the project; enabling it edits the `.uproject` and requires a lock plus "May I write this to [path]?".
4. Obtain `UIKRigController` for the asset (C++: `UIKRigController::GetController`; Python: the binding confirmed with `dir(unreal.IKRigController)` on this pin).
5. Call `SetSkeletalMesh` and `SetRetargetRoot`. If `SetSkeletalMesh` returns false, stop with FAIL and do not add chains.
6. For each required chain call `AddRetargetChain`, `AddNewGoal` and `SetGoalBone`. Shared family names must match the source species IK Rig exactly.
7. Add solvers with `AddSolver` using a package path present on the active pin (header example: `/Script/IKRig.FullBodyIKSolver`). Do not use the deprecated UObject solver wrappers as the authoring API.
8. Re-read `GetRetargetChains` and `GetSolverUniqueName` and write the `CCGS_IK_RIG_SETUP` log line.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER invent solver type strings; use the package path form documented on `AddSolver` or report NOT SOURCEABLE.
- NEVER treat a missing tail, extra spine bone or unmatched chain as optional when the family mapping requires that chain.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write project assets without a lock and "May I write this to [path]?".

### 4. Definition of Done (evidence required)

- Required evidence: the editor command above, exit code 0, the `Saved/Logs` line starting with `CCGS_IK_RIG_SETUP` that lists pin, asset path, retarget root, every chain name and every solver unique name, and `result=PASS`.
- FAIL if `SetSkeletalMesh` is false, if any required chain is absent from `GetRetargetChains`, if a goal bone was not set, if the log line is missing, or if the process crashed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Source and target family IK Rigs use identical chain names for every limb that will be retargeted
- [ ] Retarget root is the pelvis/hip actually used by that skeleton, not an arbitrary bone
- [ ] Goals exist for every IK chain that a solver will drive
- [ ] Solver package path was confirmed on the active pin before `AddSolver`
- [ ] Hybrids have a written chain table; a hole in that table is FAIL, not a later retarget tweak
- [ ] The `CCGS_IK_RIG_SETUP` log line matches `GetRetargetChains` / `GetSolverUniqueName`
- [ ] The auto-characterize result (`CCGS_IK_RIG_AUTO`) is logged, and a false result led to a manual chain table instead of a silent gap

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UIKRigDefinition`, `UIKRigController` (`SetSkeletalMesh`, `SetRetargetRoot`, `AddRetargetChain`, `AddNewGoal`, `AddSolver` package-path form, `GetSolverController`) present. Plugin `IKRig` enabled by default. Editor flag `-ExecutePythonScript` present. Behaviour of a live authoring session was not run. |
| 5.8.4 | The same identifiers are present. No additional IK Rig construction API was required for this skill. Behaviour of a live authoring session was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort the editor with `Null assigned to TNotNull`; use `-RenderOffScreen`. `-ExecutePythonScript` is an editor flag, not valid on a commandlet (the plugin tells you to use `-run=PythonScript` instead).
- 5.8.4: same `-ExecutePythonScript` versus `-run=PythonScript` split. Do not assume 5.8 retargeter-only features (Foot Definition, Retarget Override Sets, `RunBatchRetarget`) belong in IK Rig construction; those live in `ue-ik-retargeting` / `ue-ik-batch-retarget-python`.
- 5.7.4: there is no `Blender Rigify` (or `Meshcapade`) template; `ApplyAutoGeneratedRetargetDefinition` returns false or picks another template for a Rigify skeleton, so read the result and fall back to manual chains.
- Both pins: a skeleton whose bones carry a prefix that the root bone lacks (Rigify `DEF-` bones under a `metarig` root) is not cleaned by `GenerateCleanBoneNames` and does not match the template.
- Both pins: comments in solver headers mark older `UIKRig_*` UObject solvers as replaced by the `FIKRig*` instanced structs; do not author against the deprecated wrappers.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the installed 5.7.4 and 5.8.4 trees on 2026-11-17.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine?application_version=5.8
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Animation/IKRig/Source/IKRigEditor/Private/RigEditor/IKRigAutoCharacterizer.cpp`, `IKRigEditor/Public/RigEditor/IKRigController.h`; repository `docs/prompty/blender.md`.
<!-- skill-contract:end -->
