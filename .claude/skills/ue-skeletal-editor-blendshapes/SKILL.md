---
name: ue-skeletal-editor-blendshapes
description: "Skeletal Editor tools (plugin SkeletalMeshModelingTools): 5.7 morph target sculpting/Morph Target Viewer; 5.8 morph mirror/split/lattice, joint locking. MUST use when skeletal meshes or blend shapes are edited in the Skeletal Editor."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Skeletal Editor: blendshapes, sculpting, skinning

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

The Skeletal Editor lets you place bones, paint weights and sculpt morph targets in-engine, so many character fixes no longer need a DCC round-trip.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Blendshapes and sculpting tools in the Skeletal Editor. |
| UE 5.8.4 | Expanded rigging and blendshape tools; QoL across selection, skinning, bones. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `SkeletalMeshModelingTools` | Skeletal Mesh Editing Tools | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Small skinning/morph fixes, stylized facial blendshapes, bone cleanup.

## When not to use

Full character modelling - DCC; MetaHumans -> `ue-metahuman-creator`.

## Workflow

1. 5.7: sculpt blendshapes; Morph Target Viewer; shapes adapt to topology changes.
2. 5.8: joint locking while skinning, soft-selection editing of morphs, mirror/flip/split morphs (vertex map), lattice deformer, post-process geometry script for LODs.
3. 5.8: skin weight locking, adjust between two influences, Local Rotation Axis display, Paste Special for joints, **Bone Count Reduction** (removes bones without skin weights, keeps parent chain).

## Verify

- Diff skeleton bone count before/after reduction; check animations still bind.

## Gotchas

- Editing a shared skeleton affects every asset using it - lock assets and ask first.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Blendshapes and Sculpting](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#blendshapesandsculptingtools)
- [UE 5.8 release notes - Skeletal Editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#skeletaleditorblendshaperiggingtools)

## Related skills

- `ue-control-rig-physics`
- `ue-asset-pipeline`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when skeletal meshes or blend shapes are edited in the Skeletal Editor. Do NOT use it for: Full character modelling - DCC; MetaHumans -> `ue-metahuman-creator`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. 5.7: sculpt blendshapes; Morph Target Viewer; shapes adapt to topology changes.
3. 5.8: joint locking while skinning, soft-selection editing of morphs, mirror/flip/split morphs (vertex map), lattice deformer, post-process geometry ...
4. 5.8: skin weight locking, adjust between two influences, Local Rotation Axis display, Paste Special for joints, Bone Count Reduction (removes bones ...
5. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER overwrite source skeletal meshes without a backup.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the edited skeletal mesh with the blend shape preview capture and `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Skin weights are checked
- [ ] Blend shapes are tested in animation
- [ ] Feature status per pin is recorded
- [ ] Diff skeleton bone count before/after reduction; check animations still bind.
- [ ] Editing a shared skeleton affects every asset using it - lock assets and ask first.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Blendshapes and sculpting tools in the Skeletal Editor. |
| 5.8.4 | Expanded rigging and blendshape tools; QoL across selection, skinning, bones. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `SkeletalMeshModelingTools` (Skeletal Mesh Editing Tools): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: true; 5.8.4: true - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#blendshapesandsculptingtools
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#skeletaleditorblendshaperiggingtools
<!-- skill-contract:end -->
