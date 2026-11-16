---
name: ue-control-rig-physics
description: "Control Rig Physics (5.7 world collisions; 5.8 Beta, forces, layered), Control Rig Dynamics particle solver (5.8), Direct Mesh Controls (5.8 Experimental), Dependency View, Modular Control Rig fixes."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, gameplay-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Control Rig Physics, Dynamics and Direct Mesh Controls

Control Rig gains physics-driven animation: Control Rig Physics (world collisions in 5.7; forces and layered behaviour in 5.8) and the lightweight particle-based Control Rig Dynamics solver for cosmetic secondary motion (Epic cites 5x runtime improvement over existing solutions).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Control Rig Physics with world collisions (one-way); Dependency View. |
| UE 5.8.4 | Control Rig Physics Beta; Control Rig Dynamics (new plugin); Direct Mesh Controls Experimental; Modular Control Rig usability fixes. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `ControlRig` | Control Rig | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |
| `ControlRigPhysics` | ControlRigPhysics | 5.7.4 and 5.8.4 | 5.7.4: not set; 5.8.4: true |
| `ControlRigDynamics` | ControlRigDynamics | 5.8.4 | 5.8.4: not set |
| `DirectMeshControl` | Direct Mesh Control | 5.8.4 | 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Secondary motion of accessories, hair, clothing on game characters.
- Physics-reactive animation authoring.

## When not to use

Full garment simulation -> `ue-chaos-cloth`.

## Workflow

1. 5.7: use level meshes and physics bodies as one-way colliders in Control Rig Physics; inspect rigs with the Dependency View.
2. 5.8: physics rigs behave as layered rigs; apply/animate forces; use new physics modules in Modular Control Rig and the animator-kit utility rigs.
3. 5.8 Dynamics: enable Control Rig Dynamics for cheap cosmetic sims.
4. 5.8 DMC (Experimental): mesh-region controls for animators; keep static controls for tails/mechanical rigs.

## Verify

- Profile rig evaluation cost per character at crowd counts.

## Gotchas

- Beta/Experimental parts need sign-off; 5.8-only features are `NOT ASSESSED` on 5.7.4.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Control Rig Physics](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#worldcollisionsforcontrolrigphysics)
- [UE 5.8 release notes - Control Rig Physics (Beta)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#animatewithcontrolrigphysics(beta))

## Related skills

- `ue-ik-retargeting`
- `ue-sequencer-anim-tools`
- `ue-skeletal-editor-blendshapes`
