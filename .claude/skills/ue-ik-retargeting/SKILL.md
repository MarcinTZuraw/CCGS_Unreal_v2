---
name: ue-ik-retargeting
description: "IK Retargeter updates: 5.7 FBIK perf, stretch limb, floor constraint, crotch height, Spatially Aware (Experimental); 5.8 foot definition, Retarget Override Sets, RigMapper (Beta) for facial curves."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, gameplay-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# IK Rig retargeting (5.7/5.8 changes)

The IK Retargeter transfers animation across characters with an op stack. 5.7 focused on runtime performance and proportion/ground contact; 5.8 on feet and per-context overrides.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Production retargeter with perf/foot-contact improvements; Spatially Aware Retargeting Experimental. |
| UE 5.8.4 | Foot Definition, Retarget Override Sets; RigMapper Beta. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `IKRig` | IK Rig | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |
| `RigMapper` | Rig Mapper | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Sharing animation sets across different character proportions; runtime retargeting.
- ARKit-to-MetaHuman curve transfer (RigMapper).

## When not to use

Live mocap routing -> `ue-live-link-hub`.

## Workflow

1. 5.7 perf: Stretch Limb solver, FK rotation mode Copy Local, profile the retarget stack, LOD threshold per op; FBIK ~20% faster.
2. 5.7 contact: crotch height, floor constraint, Orient and Scale translation, Stretch Chain op, Source Scale pivot, Filter Bones op.
3. 5.7 Experimental: Body Interactions and Relative IK ops (self-collision-aware).
4. 5.8: define foot plane and toes; Blend to Source/Scale Goals/Offset Goals are separate ops; Retarget Override Sets bind op properties to curves/variables and select a set at runtime.
5. 5.8 RigMapper (Beta): remap-curves op stack with single rig mapper ops for priority.

## Verify

- Batch-retarget a representative clip set and review foot sliding/pelvis motion.

## Gotchas

- Check `IKRig` assets after engine upgrades; re-save on the target pin.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [IK Rig Retargeting (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine?application_version=5.8)
- [UE 5.7 release notes - retargeting](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#fbikandretargetingperformance)
- [UE 5.8 release notes - retargeting](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#footdefinitionforretargeting)

## Related skills

- `ue-motion-matching`
- `ue-metahuman-animator`
- `ue-control-rig-physics`
