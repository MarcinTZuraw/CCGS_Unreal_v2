---
name: ue-live-link-hub
description: "Live Link Hub (plugin LiveLinkHub): stream/record mocap to editors; 5.7 data preview, broadcast component, pausable subjects, Unreal Device (Exp); 5.8 production-ready device framework, timecode, video monitoring."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, unreal-specialist, devops-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, unreal-specialist, devops-engineer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Live Link Hub and Mocap Manager

Live Link Hub is a stand-alone application that connects to motion-capture sources, modifies and records their data, and streams it to multiple editor sessions on the network (solo users up to professional stages). Mocap Manager is the editor-side workflow for performers, props and takes.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Available; Live Link Hub Unreal Device is Experimental. |
| UE 5.8.4 | Production-Ready (Epic's 5.8 announcement); Mocap Manager is Beta. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `LiveLinkHub` | Live Link Hub | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `LiveLink` | Live Link | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `LiveLinkDevice` | Live Link Device Framework | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `LiveLinkUnrealDevice` | Live Link Hub Unreal Device | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Setting up a mocap session (face, body, props) feeding Unreal.
- Synchronizing timecode/slate/take across devices.

## When not to use

Solving facial capture -> `ue-metahuman-animator`. Retargeting -> `ue-ik-retargeting`.

## Workflow

1. 5.7: preview Live Link data with the Live Link Data Preview actor; turn actors into Live Link subjects with the Live Link Broadcast component (Transform, Camera, Animation roles); pause/unpause subjects; control Take Recorder slate/record on editor clients with the experimental Live Link Unreal Device plugin.
2. 5.8: device framework controls recording devices over IP (Live Link Face, AJA decks, Sound Devices recorders, OBS); set timecode/timestep of all clients from the Hub's media profile; monitor video (RTSP, AJA, BlackMagic, NDI).
3. Mocap Manager (5.7): dynamic prop attachment component, improved performer mesh creation; (5.8 Beta): auto-cameras, custom workflow UIs, face preview, Hub device integration.
4. Recordings from older versions can be upgraded from the recording list's right-click menu (5.7).

## Verify

- Dry-run a take end-to-end; confirm timecode matches across clients.
- Unrun steps are `NOT ASSESSED`.

## Gotchas

- Broadcast animation framerate equals the game-thread framerate (5.7 notes).
- Third-party mocap plugins (OptiTrack, Vicon) are vendor updates, not Epic plugins.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Live Link Hub (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/live-link-hub-in-unreal-engine?application_version=5.8)
- [Live Link Hub (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/live-link-hub-in-unreal-engine?application_version=5.7)
- [UE 5.7 release notes - Live Link](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#virtualproduction)
- [UE 5.8 release notes - Live Link Hub](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#livelinkhub-deviceframework)
- [UE 5.8 announcement (Production-Ready)](https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available)

## Related skills

- `ue-metahuman-animator`
- `ue-ik-retargeting`
- `ue-sequencer-anim-tools`
