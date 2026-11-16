---
name: ue-skeletal-editor-blendshapes
description: "Skeletal Editor tools (plugin SkeletalMeshModelingTools): 5.7 morph target sculpting/Morph Target Viewer; 5.8 morph mirror/split/lattice, joint locking, skin-weight locks, bone count reduction tool."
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
