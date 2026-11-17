---
name: ue-motion-anim-warping
description: "MUST use when Animation Warping nodes (stride, orientation, slope, offset root, foot placement) are wired or proven with a CCGS_MOTION AWARP line. AnimationWarping is off by default; FAnimNode_SteeringWarping was not found and must not be used."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [unreal-specialist, gameplay-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (the official animation and movement plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Animation graph (official Animation Warping bone-controller nodes). Complements `ue-motion-warping` (root-motion targets) and `ue-motion-matching`.

# Animation Warping: stride, orientation and related nodes

Animation Warping is the official Anim Graph plugin (`Engine/Plugins/Animation/AnimationWarping/AnimationWarping.uplugin`). It is `EnabledByDefault` false and not marked beta on either pin. Enable it only after sign-off, a lock, and "May I write this to [path]?".

Official nodes present on both pins:

- `FAnimNode_StrideWarping` — `BoneControllers/AnimNode_StrideWarping.h`
- `FAnimNode_OrientationWarping` — `AnimNode_OrientationWarping.h`
- `FAnimNode_SlopeWarping` — `AnimNode_SlopeWarping.h`
- `FAnimNode_OffsetRootBone`
- `FAnimNode_FootPlacement`

`FAnimNode_SteeringWarping` was not found in the scoped official trees on either pin — do not use that name. Do not require the separate beta plugin `AnimationLocomotionLibrary` unless its types are independently confirmed for this brief.

This skill is graph-node warping (stride length, facing, slope, root offset, feet). Root-motion target warping is `ue-motion-warping`.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

The host must print:

`CCGS_MOTION AWARP pin=<5.7.4|5.8.4> nodes=<csv> applied=<0|1>`

`nodes` must be a subset of `stride,orient,slope,offsetroot,foot`. FAIL if the line is missing, if an unsourced node name appears, or if `applied` is 0 when a warp was required.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `AnimationWarping` (`EnabledByDefault` false) | available | available |
| `FAnimNode_StrideWarping`, `FAnimNode_OrientationWarping`, `FAnimNode_SlopeWarping`, `FAnimNode_OffsetRootBone`, `FAnimNode_FootPlacement` | available | available |
| `FAnimNode_SteeringWarping` | not found in scoped roots | not found in scoped roots |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when stride, orientation, slope, offset-root or foot-placement Animation Warping nodes must be wired or proven with `CCGS_MOTION AWARP`. Do NOT use it for: Motion Warping targets (`ue-motion-warping`); Pose Search databases (`ue-motion-pose-search-db`); using the unsourced name `FAnimNode_SteeringWarping`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the Anim Blueprint, which official nodes are required (stride, orientation, slope, offset root, foot placement), and the expected `nodes` list.
3. Confirm plugin `AnimationWarping` on this pin and that it is enabled (it is not enabled by default). Do not enable beta `AnimationLocomotionLibrary` unless its types are confirmed for this brief.
4. Wire only official nodes from the list above. Never add `FAnimNode_SteeringWarping`. Lock before enabling the plugin or editing the Anim Blueprint.
5. Capture `CCGS_MOTION AWARP` on the host. On 5.7.4 use `-RenderOffScreen`. FAIL if `applied` is 0 or if `nodes` contains an unsourced name.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_MOTION AWARP` line is missing or when a written FAIL threshold is crossed.
- NEVER use `FAnimNode_SteeringWarping`; it was not found in the scoped official trees.
- NEVER require `AnimationLocomotionLibrary` without a pin-confirmed type for this brief.
- NEVER treat this plugin as Motion Warping (`UMotionWarpingComponent`).

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state, the Anim Blueprint path, the official node types used, the launch command, and a `CCGS_MOTION AWARP pin=... nodes=... applied=...` line.
- FAIL if the line is missing, if the plugin was not enabled, if an unsourced node name was used, or if `applied` is 0 when a warp was required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `AnimationWarping` is enabled (not default)
- [ ] Nodes are from the official five-type list
- [ ] `FAnimNode_SteeringWarping` was not used
- [ ] This is not a Motion Warping target pass
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_MOTION AWARP` `nodes` matches the brief

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `AnimationWarping` is present and off by default. The five listed node types were found. `FAnimNode_SteeringWarping` was not found. A live graph run was not executed in this staging pass. |
| 5.8.4 | The same plugin and the same five node types are present. `FAnimNode_SteeringWarping` remains unsourced. A live graph run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: mixing this plugin with beta `MotionWarping` without naming which proof is being run confuses the log prefix (`AWARP` vs `MWARP`).
- 5.8.4: do not assume a new steering node appeared; it was not found on this pin either.
- Both pins: `AnimationLocomotionLibrary` is a different, beta plugin — do not silently depend on it.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Animation/AnimationWarping/AnimationWarping.uplugin` and `Source/Runtime/Public/BoneControllers/` node headers.
<!-- skill-contract:end -->
