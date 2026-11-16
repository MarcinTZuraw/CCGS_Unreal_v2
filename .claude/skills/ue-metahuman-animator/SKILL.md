---
name: ue-metahuman-animator
description: "MetaHuman Animator (plugin MetaHuman): stereo calibration, Live Link real-time via Blueprint (5.7), single-camera body capture (5.8 Experimental), batch processing API and Linux/macOS (5.8)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, unreal-specialist
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# MetaHuman Animator and Live Link Face

MetaHuman Animator turns captured performances (stereo head-mounted cameras, phones via Live Link Face, and in 5.8 a single camera for bodies) into MetaHuman animation, offline or in real time.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Available. Live Link real-time animation via Blueprint, improved checkerboard calibration, Calibration Diagnostics plugin (Experimental), more camera options in Live Link Face. |
| UE 5.8.4 | Available. Single-camera body capture (Experimental), batch processing API, Linux/macOS, improved solve/curves, Live Link Face video streaming. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `MetaHuman` | MetaHuman Animator | 5.7.4 and 5.8.4 | 5.7.4: not set; 5.8.4: not set |
| `MetaHumanLiveLink` | MetaHuman Live Link | 5.7.4 and 5.8.4 | 5.7.4: not set; 5.8.4: not set |
| `MetaHumanCalibrationDiagnostics` | MetaHuman Animator Calibration Diagnostics | 5.7.4 and 5.8.4 | 5.7.4: not set; 5.8.4: not set |
| MetaHumanBodyTracker (Fab: Markerless Motion Capture) | Fab download, 5.8 | not in the engine tree (Fab download per Epic docs) | n/a |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Planning a facial/body capture pipeline.
- Batch-processing captured takes (5.8 API).

## When not to use

Character creation -> `ue-metahuman-creator`. Studio mocap streaming and devices -> `ue-live-link-hub`.

## Workflow

1. Pick the capture path per pin: 5.7 = face (stereo or Live Link Face); 5.8 adds single-camera body (and face+body) capture as Experimental - the Markerless Motion Capture plugin comes from Fab (owner's Epic account).
2. Stereo: capture the checkerboard take, generate calibration, validate it with the Calibration Diagnostics plugin (Experimental).
3. Real-time: Live Link sources are accessible through the Blueprint interface (5.7). Live Link Face on iOS/Android can use more cameras (5.7) and streams video into Media Profiles (5.8).
4. Follow Epic's capture guidelines before recording.
5. 5.8: use the batch processing API (solve -> review -> export) for large take volumes.

## Verify

- Review solved animation on the target MetaHuman in Sequencer; note solve quality issues per take.
- Real-time on Linux uses Live Link Face only (5.8 notes).

## Gotchas

- Editor-only solution, not a runtime feature (5.8 notes for Linux/macOS).
- Body capture from one camera is Experimental in 5.8.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - MetaHuman Animator](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#metahumananimator)
- [UE 5.8 release notes - MetaHuman Animator](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#metahumananimator)
- [Animation from Mono Video Capture](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-animation-from-mono-video-capture-in-unreal-engine?application_version=5.8)
- [Performance capture guidelines](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-animator-performance-capture-guidelines-in-unreal-engine?application_version=5.8)

## Related skills

- `ue-metahuman-creator`
- `ue-live-link-hub`
- `ue-ik-retargeting`
