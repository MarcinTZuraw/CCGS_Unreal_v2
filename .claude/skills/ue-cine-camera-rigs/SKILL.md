---
name: ue-cine-camera-rigs
description: "MUST use when a cine camera or rig (UCineCameraComponent, ACineCameraActor, ACameraRig_Rail, ACameraRig_Crane) is placed or proven with a CCGS_CINE CAM line. Gameplay cameras stay in ue-cpp-gameplay-cameras."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [world-builder, unreal-specialist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Sequencer, Movie Render Pipeline and the other official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** World / cinematic camera (official cine camera and rail/crane actors). Complements `ue-cpp-gameplay-cameras` and `ue-cpp-sequencer-cinematics`.

# Cine Camera and engine camera rigs

Gameplay spring-arm, view-target and Gameplay Camera System work stays in `ue-cpp-gameplay-cameras`. C++ cutscene playback stays in `ue-cpp-sequencer-cinematics`. This skill is the cinematic camera proof: an official cine camera, optionally on an official rail or crane, with a `CCGS_CINE CAM` line.

Official types present on both pins (engine cinematic camera / Level Sequence editor registration, not a required extra plugin):

- `UCineCameraComponent`, `ACineCameraActor`
- `ACameraRig_Rail`, `ACameraRig_Crane`

Plugin `CineCameraRigs` exists on both pins (Experimental folder, beta, `EnabledByDefault` false). Do not require it for a rail/crane proof, and do not invent `UCineCameraRigRail` — that name was not found in the scoped official trees. Plugin `CineCameraSceneCapture` is experimental on both pins — do not require it here.

On both pins use `-RenderOffScreen` (real RHI, off-screen), never `-nullrhi`.

The host must print:

`CCGS_CINE CAM pin=<5.7.4|5.8.4> actor=<name> component=UCineCameraComponent rig=<none|rail|crane> ok=<0|1>`

FAIL if the line is missing, if the component is not `UCineCameraComponent`, or if `ok` is 0.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UCineCameraComponent`, `ACineCameraActor`, `ACameraRig_Rail`, `ACameraRig_Crane` | available | available |
| Plugin `CineCameraRigs` (beta, optional) | present, not required | present, not required |
| `UCineCameraRigRail` | not found in scoped roots | not found in scoped roots |

## Related skills

- `ue-cpp-gameplay-cameras`
- `disc-camera-systems`
- `ue-cine-template-sequences`

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a cine camera or engine rail/crane rig must be placed or proven with `CCGS_CINE CAM`. Do NOT use it for: gameplay camera systems (`ue-cpp-gameplay-cameras`); C++ sequence playback (`ue-cpp-sequencer-cinematics`); requiring experimental `CineCameraSceneCapture` or the unsourced type `UCineCameraRigRail`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the camera actor, whether a rail or crane is required, and the expected `rig` value.
3. Confirm `UCineCameraComponent` / `ACineCameraActor` on this pin. If a rig is required, use `ACameraRig_Rail` or `ACameraRig_Crane`. Do not require plugin `CineCameraRigs` unless a pin-confirmed type from that plugin is separately sourced.
4. Place or inspect the camera (and rig, if any). Lock before writing level actors. Do not invent `UCineCameraRigRail`.
5. Capture `CCGS_CINE CAM`. Use `-RenderOffScreen` on both pins. FAIL if `ok` is 0 or the component type is wrong.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on either pin; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_CINE CAM` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UCineCameraRigRail`; it was not found in the scoped official trees.
- NEVER require experimental `CineCameraSceneCapture` for this proof.
- NEVER treat a gameplay spring-arm camera as a cine-camera proof.

### 4. Definition of Done (evidence required)

- Required evidence: the actor name, official component and rig types, the launch command, and a `CCGS_CINE CAM pin=... actor=... component=UCineCameraComponent rig=... ok=...` line.
- FAIL if the line is missing, if the component is not `UCineCameraComponent`, if an unsourced rig type was required, or if `ok` is 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Camera uses `UCineCameraComponent` / `ACineCameraActor`
- [ ] Rails/cranes are `ACameraRig_Rail` or `ACameraRig_Crane` when required
- [ ] `UCineCameraRigRail` was not used
- [ ] `CineCameraSceneCapture` was not required
- [ ] Host used `-RenderOffScreen` (both pins)
- [ ] `CCGS_CINE CAM` shows `ok=1`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Cine camera and rail/crane actor types are present. Plugin `CineCameraRigs` is optional beta. A live camera proof was not executed in this staging pass. |
| 5.8.4 | The same official types are present. A live camera proof was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a gameplay camera from `ue-cpp-gameplay-cameras` is not this proof, even if it is used in a sequence.
- 5.8.4: do not pull experimental scene-capture plugin types into a basic cine-camera check.
- Both pins: beta `CineCameraRigs` is not required to use `ACameraRig_Rail` / `ACameraRig_Crane`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- Engine cinematic camera types and Level Sequence editor registration of `ACameraRig_Rail` / `ACameraRig_Crane`. Plugin `CineCameraRigs` noted as optional beta.
<!-- skill-contract:end -->
