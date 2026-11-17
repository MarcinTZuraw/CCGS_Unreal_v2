---
name: ue-motion-warping
description: "MUST use when Motion Warping is applied through UMotionWarpingComponent, warp targets and UAnimNotifyState_MotionWarping with a CCGS_MOTION MWARP line. MotionWarping is beta and off by default; a.MotionWarping.UseMeshScale is 5.8-only."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, unreal-specialist, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (the official animation and movement plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay animation (official Motion Warping component and notifies). Complements `ue-cpp-animation-system` (mentions only) and `ue-motion-anim-warping` (stride/orientation nodes).

# Motion Warping (root-motion modifiers and warp targets)

Motion Warping is a separate official plugin from Animation Warping. The plugin is `MotionWarping` (`Engine/Plugins/Animation/MotionWarping/MotionWarping.uplugin`): beta and `EnabledByDefault` false on both 5.7.4 and 5.8.4. Enable it only after technical-director sign-off for a beta plugin, a lock, and "May I write this to [path]?".

Official types on both pins: `UMotionWarpingComponent`, `FMotionWarpingTarget`, `AddOrUpdateWarpTarget`, `UAnimNotifyState_MotionWarping`, `URootMotionModifier`, `URootMotionModifier_SkewWarp`, and `URootMotionModifier_AdjustmentBlendWarp`. Shared debug/disable CVars include `a.MotionWarping.Debug` and `a.MotionWarping.Disable`. `a.MotionWarping.UseMeshScale` is 5.8-only and must not be required on 5.7.4.

This skill warps a root-motion window to a named target. Stride and orientation graph nodes belong in `ue-motion-anim-warping`.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

The host must print:

`CCGS_MOTION MWARP pin=<5.7.4|5.8.4> target=<name> applied=<0|1>`

FAIL if the line is missing, if the plugin was not enabled, or if `applied` is 0 when a warp was required.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `MotionWarping` (beta, `EnabledByDefault` false) | available | available |
| `UMotionWarpingComponent`, `AddOrUpdateWarpTarget`, `UAnimNotifyState_MotionWarping` | available | available |
| `URootMotionModifier_SkewWarp`, `URootMotionModifier_AdjustmentBlendWarp` | available | available |
| `a.MotionWarping.UseMeshScale` | absent (5.8-only) | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Motion Warping target or notify must be applied and must emit `CCGS_MOTION MWARP`. Do NOT use it for: stride or orientation warping nodes (`ue-motion-anim-warping`); Mover movement modes (`ue-mover`); requiring `a.MotionWarping.UseMeshScale` on 5.7.4.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the owner actor, the warp target name and transform, the notify window, and which official root-motion modifier is required.
3. Confirm plugin `MotionWarping` on this pin (beta, not default). Enable it only after sign-off and a lock.
4. Add or update the target with `UMotionWarpingComponent::AddOrUpdateWarpTarget` and drive the window with `UAnimNotifyState_MotionWarping` plus an official modifier (`URootMotionModifier_SkewWarp` or `URootMotionModifier_AdjustmentBlendWarp`). Do not require `a.MotionWarping.UseMeshScale` on 5.7.4.
5. Capture `CCGS_MOTION MWARP` on the host. On 5.7.4 use `-RenderOffScreen`. FAIL if `applied` is 0 when a warp was required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_MOTION MWARP` line is missing or when a written FAIL threshold is crossed.
- NEVER require `a.MotionWarping.UseMeshScale` on 5.7.4.
- NEVER treat stride/orientation `FAnimNode_*` types as Motion Warping modifiers.
- NEVER enable this beta plugin without sign-off and a lock.

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state (beta noted), the target name, the modifier class, the launch command, and a `CCGS_MOTION MWARP pin=... target=... applied=...` line.
- FAIL if the line is missing, if the plugin was not enabled, if `applied` is 0 when a warp was required, or if a 5.8-only CVar was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `MotionWarping` is enabled (beta, not default) after sign-off
- [ ] Target was set with `AddOrUpdateWarpTarget`
- [ ] Notify and modifier are official types
- [ ] `a.MotionWarping.UseMeshScale` was not required on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_MOTION MWARP` shows `applied=1` when required

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `MotionWarping` is present (beta, off by default). Component, notify and modifier types were found. `a.MotionWarping.UseMeshScale` is absent. A live warp was not executed in this staging pass. |
| 5.8.4 | The same plugin and types are present. `a.MotionWarping.UseMeshScale` exists on this pin only. A live warp was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a script that scales the warp with `a.MotionWarping.UseMeshScale` will not find that CVar.
- 5.8.4: that CVar is optional and is not a substitute for a named `FMotionWarpingTarget`.
- Both pins: the plugin is beta. Shipping it needs an explicit project decision.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Animation/MotionWarping/MotionWarping.uplugin`, `MotionWarpingComponent` sources, `AnimNotifyState_MotionWarping`, root-motion modifier headers.
<!-- skill-contract:end -->
