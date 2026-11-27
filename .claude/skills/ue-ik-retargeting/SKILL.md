---
name: ue-ik-retargeting
description: "IK Retargeter updates: 5.7 FBIK perf, stretch limb, floor constraint, crotch height, Spatially Aware (Experimental); 5.8 foot definition, Retarget Override Sets. MUST use when animations are retargeted with IK Rig and the IK Retargeter."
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

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when animations are retargeted with IK Rig and the IK Retargeter. Do NOT use it for: Live mocap routing -> `ue-live-link-hub`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. 5.7 perf: Stretch Limb solver, FK rotation mode Copy Local, profile the retarget stack, LOD threshold per op; FBIK ~20% faster.
3. 5.7 contact: crotch height, floor constraint, Orient and Scale translation, Stretch Chain op, Source Scale pivot, Filter Bones op.
4. 5.7 Experimental: Body Interactions and Relative IK ops (self-collision-aware).
5. 5.8: define foot plane and toes; Blend to Source/Scale Goals/Offset Goals are separate ops; Retarget Override Sets bind op properties to ...
6. 5.8 RigMapper (Beta): remap-curves op stack with single rig mapper ops for priority.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER retarget without checking foot contact and hand positions.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a retargeted animation preview capture side by side with the source and `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Chains are mapped correctly
- [ ] Foot and hand IK goals are verified
- [ ] Batch exports are checked
- [ ] Batch-retarget a representative clip set and review foot sliding/pelvis motion.
- [ ] Check `IKRig` assets after engine upgrades; re-save on the target pin.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Production retargeter with perf/foot-contact improvements; Spatially Aware Retargeting Experimental. |
| 5.8.4 | Foot Definition, Retarget Override Sets; RigMapper Beta. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `IKRig` (IK Rig): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: true; 5.8.4: true - enable it explicitly when it is not on by default.
- Plugin `RigMapper` (Rig Mapper): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#fbikandretargetingperformance
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#footdefinitionforretargeting
<!-- skill-contract:end -->
