---
name: ue-control-rig-authoring
description: "MUST use when a Control Rig or Modular Control Rig is created or edited through Python (ControlRigDeveloper, ControlRigBlueprintFactory, hierarchy or graph controllers). Complements ue-control-rig-physics (physics and dynamics)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, unreal-specialist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 engine trees. No text was copied from unlicensed skill collections. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Complements:** `ue-control-rig-physics` (physics, Control Rig Dynamics, Direct Mesh Controls). This skill is construction and procedural rigging only.

# Control Rig Python authoring

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Control Rig authoring from Python goes through the `ControlRigDeveloper` module and `UControlRigBlueprintFactory`. Epic's Control Rig Python page documents loading that module, creating an empty rig with `create_new_control_rig_asset`, or creating a rig from a Skeleton or Skeletal Mesh with `create_control_rig_from_skeletal_mesh_or_skeleton`. Both factory methods take a `modular_rig` flag on 5.7.4 and 5.8.4.

`UModularRigController` and `GetModularRigController` are present on both pins. Control Rig Physics, Control Rig Dynamics and Direct Mesh Controls stay in `ue-control-rig-physics` and need their own plugin and sign-off rules.

Python support itself lives in the Python Script plugin (`Engine/Plugins/Experimental/PythonScriptPlugin`) on both pins. The factory will not run if Python is disabled (`-DisablePython`).

## Identifiers checked in the installed trees (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 | Header |
|---|---|---|---|
| `UControlRigBlueprintFactory` | available | available | `Engine/Plugins/Animation/ControlRig/Source/ControlRigEditor/Public/ControlRigBlueprintFactory.h` |
| `CreateNewControlRigAsset` | available | available | same / `ControlRigBlueprintActions.h` |
| `CreateControlRigFromSkeletalMeshOrSkeleton` | available | available | same |
| `UControlRigBlueprint` | available | available | `Engine/Plugins/Animation/ControlRig/Source/ControlRig/Public/ControlRig.h` (and Developer module) |
| `UModularRigController`, `GetModularRigController` | available | available | ControlRig / ControlRigDeveloper headers |
| `UControlRig` | available | available | ControlRig module |
| Plugin `ControlRig` | available, EnabledByDefault true | available, EnabledByDefault true | already recorded by `ue-control-rig-physics` |

## Editor invocation

Resolve the engine root with `python tools/ue_engine_path.py`. Run:

`<engine_root>/Engine/Binaries/Win64/UnrealEditor-Cmd.exe` `"<uproject>"` `-unattended -nosplash -stdout -UTF8Output -RenderOffScreen -ExecutePythonScript="<author_control_rig.py>"`

The script must `unreal.load_module('ControlRigDeveloper')` before it creates or mutates a rig. It must log `CCGS_CONTROL_RIG_AUTHOR pin=<pin> package=<path> modular=<0|1> source=<mesh-or-skeleton-or-empty> result=PASS|FAIL`. A `None` return from the factory is FAIL. Saving a new package requires "May I write this to [path]?".

On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence. Anything not run is `NOT ASSESSED`, never PASS.

## Execution pack: modules, tests, DCC source, genres (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Modules in the `ControlRig` plugin | `ControlRig` (runtime), `ControlRigDeveloper`, `ControlRigEditor` | same | `Engine/Plugins/Animation/ControlRig/Source/*/*.Build.cs` |
| Anim graph node that runs a rig | `FAnimNode_ControlRig` | same | `ControlRig/Public/AnimNode_ControlRig.h` |
| Rig unit automation tests (`IMPLEMENT_RIGUNIT_AUTOMATION_TEST`, names `ControlRig.Units.<UnitStruct>`, flags `EditorContext` and `EngineFilter`) | 32 | 32 | `ControlRig/Public/Units/RigUnitTest.h` and the unit test sources |
| Other automation tests in the plugin | none found | 4, `Animation.ControlRig.LayerInstance.*` | ControlRig plugin sources |

C++: a project module that drives or reads a rig at runtime depends on `ControlRig` only; `ControlRigDeveloper` and `ControlRigEditor` are editor-only and never go into a runtime module's dependencies. Blueprint: the rig runs in an Animation Blueprint through the Control Rig node (`FAnimNode_ControlRig`); rig logic lives in the Control Rig graph, not in the Animation Blueprint event graph.

DCC source (Blender): the rig is built in UE from the imported Skeleton or Skeletal Mesh (`create_control_rig_from_skeletal_mesh_or_skeleton`). The Blender 5.2 FBX exporter has no option that writes constraints or drivers; it writes bones and baked keys, and with `use_armature_deform_only=True` it drops control bones. Controls, constraints and IK of a Blender rig are therefore re-authored in Control Rig; they are not imported. The export side is `docs/prompty/blender.md` (prompt blender-02).

Engine tests on the pin: `python tools/ue_run.py test --filter ControlRig.Units` (both pins) and, on 5.8.4 only, `python tools/ue_run.py test --filter Animation.ControlRig.LayerInstance`. They prove the engine units on this machine, not the project rig; the project rig proof stays the `CCGS_CONTROL_RIG_AUTHOR` line.

Genre profiles (genre ids from `.claude/docs/genres/genres.json`): `tpp_action`, `action_adventure`, `fighting`, `sports`, `platformer`, `stealth` (procedural foot placement, aim and hit-reaction adjustments on a shared skeleton). Physics-driven secondary motion for any genre goes to `ue-control-rig-physics`.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Control Rig or Modular Control Rig is created or edited from Python or from the factory API (`UControlRigBlueprintFactory`, hierarchy controller, graph controller). Do NOT use it for: Control Rig Physics, Dynamics or Direct Mesh Controls (`ue-control-rig-physics`); IK Rig or IK Retargeter work (`ue-ik-rig-setup`, `ue-ik-retargeting`); Animation Blueprint species presets (`ue-abp-species-presets`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the desired package path, whether the rig is modular, the Skeleton or Skeletal Mesh to bind (if any), and the list of hierarchy or graph edits requested.
3. Confirm the `ControlRig` plugin is enabled. Enabling it edits the `.uproject` and requires a lock plus "May I write this to [path]?".
4. In the editor Python script call `unreal.load_module('ControlRigDeveloper')` first. Create the asset with `ControlRigBlueprintFactory.create_new_control_rig_asset` or `create_control_rig_from_skeletal_mesh_or_skeleton`, passing `modular_rig` only when a modular rig was requested.
5. Make hierarchy or graph edits only through controllers obtained from the created `ControlRigBlueprint` (confirm method names with `dir` on the active pin). Do not invent node class names.
6. If a new package is written, ask "May I write this to [path]?" and take a lock first. Then log `CCGS_CONTROL_RIG_AUTHOR` and save.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER enable or configure Control Rig Physics, Control Rig Dynamics or Direct Mesh Controls from this skill; hand that to `ue-control-rig-physics`.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the factory returns null or the package was not saved after approval.
- NEVER write a Control Rig package without a lock and "May I write this to [path]?".

### 4. Definition of Done (evidence required)

- Required evidence: the editor command, exit code 0, the `Saved/Logs` line `CCGS_CONTROL_RIG_AUTHOR` naming pin, package path, modular flag and source mesh or skeleton, and confirmation that the package exists.
- FAIL if the factory returns null, if `ControlRigDeveloper` was not loaded, if the package is missing, or if the process crashed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `unreal.load_module('ControlRigDeveloper')` ran before any factory or controller call
- [ ] `modular_rig` matches the requested rig type and was not flipped silently
- [ ] A mesh- or skeleton-based rig was used when a deforming skeleton exists; an empty rig was a deliberate choice
- [ ] Hierarchy or graph edits used controllers from the blueprint, not ad-hoc object construction
- [ ] The new package path was approved before save
- [ ] Physics/dynamics/DMC work was not mixed into this run
- [ ] Runtime modules depend on `ControlRig` only; `ControlRigDeveloper` / `ControlRigEditor` stay in editor modules
- [ ] Controls taken from a Blender rig were re-authored in Control Rig and listed; none was assumed to arrive through FBX

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UControlRigBlueprintFactory`, `CreateNewControlRigAsset`, `CreateControlRigFromSkeletalMeshOrSkeleton` (with `modular_rig`), `UControlRigBlueprint`, `UModularRigController`, `GetModularRigController` present. Python Script plugin present. Live factory behaviour was not run. |
| 5.8.4 | The same identifiers are present. Control Rig Dynamics and Direct Mesh Controls exist on this pin but are out of scope (see `ue-control-rig-physics`). Live factory behaviour was not run. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort the editor. `-ExecutePythonScript` cannot be combined with `-run=PythonScript` (the plugin logs that the editor flag is invalid on a commandlet).
- 5.8.4: do not pull Dynamics or Direct Mesh Control APIs into an authoring script; they have a different plugin status (Dynamics is 5.8-only; DMC is Experimental on 5.8).
- 5.7.4: `Animation.ControlRig.LayerInstance.*` tests do not exist; only `ControlRig.Units.*` can be run as engine evidence.
- Both pins: expecting Blender constraints, drivers or control bones to arrive through FBX; the exporter writes bones and baked keys only.
- Both pins: creating a modular rig with `modular_rig=True` and then treating it as a standard graph rig (or the reverse) is a setup error. Confirm the module `ControlRigDeveloper` loaded; a missing module is NOT ASSESSED or FAIL, not a guessed import.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the installed 5.7.4 and 5.8.4 trees on 2026-11-17.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/control-rig-python-scripting-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/control-rig-python-scripting-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/ControlRigBlueprintFactory?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/ControlRigBlueprintFactory?application_version=5.8
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Animation/ControlRig/Source/ControlRig/Public/Units/RigUnitTest.h`, `ControlRig/Public/AnimNode_ControlRig.h`; Blender 5.2 `io_scene_fbx/__init__.py` (`ExportFBX` parameters); repository `docs/prompty/blender.md`.
<!-- skill-contract:end -->
