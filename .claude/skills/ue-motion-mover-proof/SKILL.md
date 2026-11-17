---
name: ue-motion-mover-proof
description: "MUST use when an experimental UMoverComponent must be proven ticking with a CCGS_MOTION MOVER line. Design, modes and networking stay in ue-mover. Mover is experimental and off by default; NavWalkingMode exists on 5.7.4 too."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [network-programmer, gameplay-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (the official animation and movement plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Networking / gameplay (experimental Mover component proof only). Complements `ue-mover` (authoring of modes and networking).

# Mover plugin tick proof (complements ue-mover)

`ue-mover` is the skill for Mover movement modes, layered moves and rollback networking. This skill does not retell that design. It only proves that the official experimental plugin is enabled and that a `UMoverComponent` ticked on the active pin, emitting `CCGS_MOTION MOVER`.

The official plugin is `Mover` (`Engine/Plugins/Experimental/Mover/Mover.uplugin`): `IsExperimentalVersion` true on 5.7.4 and 5.8.4, and it does not declare `EnabledByDefault` true. Enable it only after technical-director sign-off, a lock, and "May I write this to [path]?". The plugin lists `NetworkPrediction`, `MotionWarping` and `PoseSearch` as dependencies — record that enable set; do not silently turn those on.

`UMoverComponent` is present on both pins. `NavWalkingMode.h` and `AsyncNavWalkingMode.h` exist under `DefaultMovementSet/Modes/` on both 5.7.4 and 5.8.4 — do not describe NavWalking as 5.8-only. A Detour Crowd type was not found in the scoped Mover trees; report `NOT SOURCEABLE` rather than guessing one. `ChaosMover` is a separate experimental plugin on both pins; use it only after its own sign-off. Do not invent `UNavWalkingMover` or `UMoverNetworkPhysics` — those names were not found.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

The host must print:

`CCGS_MOTION MOVER pin=<5.7.4|5.8.4> component=UMoverComponent ticking=<0|1>`

FAIL if the line is missing, if the experimental plugin was not enabled, or if `ticking` is 0.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `Mover` (experimental, not default-on) | available | available |
| `UMoverComponent`; `NavWalkingMode.h`, `AsyncNavWalkingMode.h` | available | available |
| Plugin `ChaosMover` (experimental, optional) | available | available |
| `UNavWalkingMover`, `UMoverNetworkPhysics`, Detour Crowd type in scoped Mover trees | not found | not found |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an experimental `UMoverComponent` must be proven ticking with `CCGS_MOTION MOVER`. Do NOT use it for: designing movement modes, layered moves or rollback networking (`ue-mover`); Pose Search databases (`ue-motion-pose-search-db`); marking NavWalking as 5.8-only.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the actor that should carry `UMoverComponent`, whether `ChaosMover` is in scope, and the written `ticking` expectation.
3. Confirm plugin `Mover` on this pin (experimental, not default). Enable it only after sign-off and a lock. Record dependency plugins that the `.uplugin` enables.
4. Do not retell mode design from `ue-mover`. Do not call unsourced types (`UNavWalkingMover`, Detour Crowd). If NavWalking is in the brief, cite `NavWalkingMode.h` as present on both pins.
5. Run the host, capture `CCGS_MOTION MOVER`, and confirm `ticking=1`. On 5.7.4 use `-RenderOffScreen`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_MOTION MOVER` line is missing or when a written FAIL threshold is crossed.
- NEVER mark `NavWalkingMode` as 5.8-only; the header exists on 5.7.4 as well.
- NEVER invent `UNavWalkingMover`, `UMoverNetworkPhysics` or a Detour Crowd class that was not found in the scoped trees.
- NEVER enable this experimental plugin without sign-off, or substitute this proof for the `ue-mover` design skill.

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state (experimental noted), the actor and `UMoverComponent`, the launch command, and a `CCGS_MOTION MOVER pin=... component=UMoverComponent ticking=...` line.
- FAIL if the line is missing, if the plugin was not enabled, if `ticking` is 0, or if unsourced 5.8-only claims were required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `Mover` is enabled after experimental sign-off
- [ ] Proof uses `UMoverComponent`
- [ ] NavWalking was not labelled 5.8-only
- [ ] Unsourced Detour Crowd / `UNavWalkingMover` names were not used
- [ ] Mode design was left to `ue-mover`
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_MOTION MOVER` shows `ticking=1`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `Mover` is present (experimental, not default-on). `UMoverComponent` and NavWalking mode headers are present. A live tick was not executed in this staging pass. |
| 5.8.4 | The same experimental plugin, component and NavWalking headers are present. `ChaosMover` remains optional and experimental. A live tick was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: following a summary that calls NavWalking '5.8-only' is wrong — the mode headers are on this pin. Inventing Detour Crowd still fails.
- 5.8.4: `ChaosMover` is not automatically the same as `Mover`. Do not require it for a basic tick proof.
- Both pins: enabling Mover may pull Pose Search and Motion Warping; record that, and do not treat those as already configured locomotion.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Experimental/Mover/Mover.uplugin`, `UMoverComponent`, `DefaultMovementSet/Modes/NavWalkingMode.h` and `AsyncNavWalkingMode.h` on both pins.
<!-- skill-contract:end -->
