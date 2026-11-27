---
name: ue-control-rig-physics
description: "Control Rig Physics (5.7 world collisions; 5.8 Beta, forces, layered), Control Rig Dynamics particle solver (5.8), Direct Mesh Controls (5.8 Experimental). MUST use when Control Rig physics, dynamics or direct mesh controls are used."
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

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Control Rig physics, dynamics or direct mesh controls are used. Do NOT use it for: Full garment simulation -> `ue-chaos-cloth`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. 5.7: use level meshes and physics bodies as one-way colliders in Control Rig Physics; inspect rigs with the Dependency View.
3. 5.8: physics rigs behave as layered rigs; apply/animate forces; use new physics modules in Modular Control Rig and the animator-kit utility rigs.
4. 5.8 Dynamics: enable Control Rig Dynamics for cheap cosmetic sims.
5. 5.8 DMC (Experimental): mesh-region controls for animators; keep static controls for tails/mechanical rigs.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use experimental Control Rig physics in shipping without TD sign-off.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a Control Rig preview capture with physics on and off and `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] The rig is tested at runtime frame rates
- [ ] Feature status per pin is recorded
- [ ] Fallback exists for unsupported pins
- [ ] Profile rig evaluation cost per character at crowd counts.
- [ ] Beta/Experimental parts need sign-off; 5.8-only features are `NOT ASSESSED` on 5.7.4.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Control Rig Physics with world collisions (one-way); Dependency View. |
| 5.8.4 | Control Rig Physics Beta; Control Rig Dynamics (new plugin); Direct Mesh Controls Experimental; Modular Control Rig usability fixes. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `ControlRig` (Control Rig): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: true; 5.8.4: true - enable it explicitly when it is not on by default.
- Plugin `ControlRigPhysics` (ControlRigPhysics): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: not set; 5.8.4: true - enable it explicitly when it is not on by default.
- Plugin `ControlRigDynamics` (ControlRigDynamics): present in 5.8.4; EnabledByDefault 5.8.4: not set - enable it explicitly when it is not on by default.
- Plugin `DirectMeshControl` (Direct Mesh Control): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#worldcollisionsforcontrolrigphysics
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#animatewithcontrolrigphysics(beta)
<!-- skill-contract:end -->
