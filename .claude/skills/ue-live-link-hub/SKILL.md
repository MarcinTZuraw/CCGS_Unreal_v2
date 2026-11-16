---
name: ue-live-link-hub
description: "Live Link Hub (plugin LiveLinkHub): stream/record mocap to editors; 5.7 data preview, broadcast component, pausable subjects, Unreal Device (Exp). MUST use when Live Link Hub is used for mocap or device streaming."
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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Live Link Hub is used for mocap or device streaming. Do NOT use it for: Solving facial capture -> `ue-metahuman-animator`. Retargeting -> `ue-ik-retargeting`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. 5.7: preview Live Link data with the Live Link Data Preview actor; turn actors into Live Link subjects with the Live Link Broadcast component ...
3. 5.8: device framework controls recording devices over IP (Live Link Face, AJA decks, Sound Devices recorders, OBS); set timecode/timestep of all ...
4. Mocap Manager (5.7): dynamic prop attachment component, improved performer mesh creation; (5.8 Beta): auto-cameras, custom workflow UIs, face ...
5. Recordings from older versions can be upgraded from the recording list's right-click menu (5.7).
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER record takes without timecode sync.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the Live Link Hub session file and a recorded take played back in Sequencer.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Timecode is synced
- [ ] Latency is measured
- [ ] Devices and subjects are documented
- [ ] Dry-run a take end-to-end; confirm timecode matches across clients.
- [ ] Unrun steps are `NOT ASSESSED`.
- [ ] Broadcast animation framerate equals the game-thread framerate (5.7 notes).

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Available; Live Link Hub Unreal Device is Experimental. |
| 5.8.4 | Production-Ready (Epic's 5.8 announcement); Mocap Manager is Beta. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `LiveLinkHub` (Live Link Hub): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `LiveLink` (Live Link): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `LiveLinkDevice` (Live Link Device Framework): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `LiveLinkUnrealDevice` (Live Link Hub Unreal Device): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/live-link-hub-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/live-link-hub-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#virtualproduction
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#livelinkhub-deviceframework
- https://www.unrealengine.com/news/unreal-engine-5-8-is-now-available
<!-- skill-contract:end -->
