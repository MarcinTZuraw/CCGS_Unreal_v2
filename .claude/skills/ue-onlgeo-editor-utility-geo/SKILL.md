---
name: ue-onlgeo-editor-utility-geo
description: "MUST use when Geometry Script or Modeling Tools work is driven from an editor utility with a CCGS_ONLGEO EUWGEO proof. Complements ue-cpp-editor-tools (general EUW setup); never require experimental toolsets."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, engine-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (OnlineSubsystem, Online Services, OnlineServicesEOS, Geometry Scripting, Modeling Tools Editor Mode, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools (official EUW + Geometry Script / Modeling Tools Editor Mode). Complements `ue-cpp-editor-tools` (general C++ EUW, menus, editor modes) and `ue-skeletal-editor-blendshapes` (SkeletalMeshModelingTools).

# Editor utility workflows for Geometry Script / Modeling Tools

General Editor Utility Widget / Blutility C++ setup stays in `ue-cpp-editor-tools`. Skeletal morph tools stay in `ue-skeletal-editor-blendshapes`. This skill drives Geometry Script or Modeling Tools from an editor utility.

Official editor-utility types on both pins: `UEditorUtilityWidget`, `UEditorUtilitySubsystem`, `UAssetActionUtility`, `UActorActionUtility`.

Official modeling plugins on both pins:

- `ModelingToolsEditorMode` (Beta, editor). Class `UModelingToolsEditorMode`.
- `MeshModelingToolset` (Beta, Hidden) is a dependency of Geometry Script and of the editor mode; record the Beta status. Do not require experimental `MeshModelingToolsetExp` or `HairModelingToolset`.
- Geometry Script libraries from this batch (`UGeometryScriptLibrary_*`, `UDynamicMesh`).

The utility must actually run a Geometry Script or Modeling Tools operation (`ops>=1`), not only exist as an empty widget. Do not treat FastGeo (`ue-fast-geometry-streaming`) as this proof.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_ONLGEO EUWGEO pin=<5.7.4|5.8.4> utilities=<int> ops=<int>`

FAIL if the line is missing, if `utilities` is 0, if `ops` is 0, or if `MeshModelingToolsetExp` / `HairModelingToolset` was required.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run a UEditorUtilityWidget or UAssetActionUtility that executes a Geometry Script operation or Modeling Tools Editor Mode action. Emit CCGS_ONLGEO EUWGEO utilities=<int> ops=<int> and FAIL if either is 0. Do not require MeshModelingToolsetExp or HairModelingToolset. Record Beta status for ModelingToolsEditorMode.`
2. `Leave general C++ EUW setup to ue-cpp-editor-tools. Leave skeletal morph tools to ue-skeletal-editor-blendshapes.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Geometry Script or Modeling Tools Editor Mode work must be driven from an editor utility and emit `CCGS_ONLGEO EUWGEO`. Do NOT use it for: general C++ EUW setup (`ue-cpp-editor-tools`), skeletal morph tools (`ue-skeletal-editor-blendshapes`), or experimental modeling toolsets.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the editor utility (`UEditorUtilityWidget`, `UAssetActionUtility` or `UActorActionUtility`), and the Geometry Script or Modeling Tools operation it must run.
3. Confirm `UEditorUtilitySubsystem` and plugin `ModelingToolsEditorMode` (Beta) and/or `GeometryScripting` on this pin. Do not require `MeshModelingToolsetExp` or `HairModelingToolset`. Do not redo a general EUW C++ primer without a geometry operation.
4. After a lock and "May I write this to [paths]?", run the utility so that at least one official geometry/modeling operation executes. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_ONLGEO EUWGEO`. FAIL if `utilities` is 0, if `ops` is 0, or if an experimental toolset was required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_ONLGEO` line is missing or when a written FAIL threshold is crossed.
- NEVER require experimental `MeshModelingToolsetExp` or `HairModelingToolset`.
- NEVER treat an empty Editor Utility Widget with no geometry/modeling operation as this proof.
- NEVER redo the general C++ EUW primer in `ue-cpp-editor-tools` without a Geometry Script or Modeling Tools op.
- NEVER pass `-nullrhi` when running the utility in the editor.

### 4. Definition of Done (evidence required)

- Required evidence: the utility asset, the official geometry/modeling operations run, counts, Beta plugin status, and a `CCGS_ONLGEO EUWGEO pin=... utilities=... ops=...` line.
- FAIL if the line is missing, `utilities` is 0, `ops` is 0, or `MeshModelingToolsetExp` / `HairModelingToolset` was required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Utility is `UEditorUtilityWidget`, `UAssetActionUtility` or `UActorActionUtility`
- [ ] At least one Geometry Script or Modeling Tools operation ran (`utilities>=1`, `ops>=1`)
- [ ] Experimental toolsets were not required
- [ ] `ModelingToolsEditorMode` / `MeshModelingToolset` Beta status was recorded if used
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_ONLGEO EUWGEO` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UEditorUtilityWidget` / `UEditorUtilitySubsystem` and Beta plugins `ModelingToolsEditorMode` / `MeshModelingToolset` were found. Experimental toolsets were not required. A live utility run was not executed in this staging pass. |
| 5.8.4 | The same editor-utility and Beta modeling plugins are present. Experimental toolsets must still not be required. A live utility run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: Modeling Tools Editor Mode is Beta; record that status, do not silently treat it as production-default.
- Both pins: SkeletalMeshModelingTools is a different skill.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `EditorUtilityWidget.h`; plugin `ModelingToolsEditorMode` (Beta); Geometry Script libraries named in this batch.

<!-- skill-contract:end -->
