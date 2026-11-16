---
name: ue-motion-matching
description: "Motion Matching via the Pose Search plugin: Pose Search Schema, Database, Motion Matching node, debugging; 5.7 Chooser integration (Experimental) to filter assets with game logic."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, technical-artist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** gameplay-programmer, technical-artist
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Motion Matching (Pose Search) and Chooser integration

Motion Matching is a query-based pose selection system in the Pose Search plugin: the Motion Matching Anim Blueprint node queries channels defined by a schema (e.g. bone position and velocity) against animation stored in a Database asset; adding animation data increases fidelity without new state-machine logic.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Pose Search available; Motion Matching Chooser integration Experimental. |
| UE 5.8.4 | Available (doc page for 5.8; ChaosMover adds trajectory prediction for motion-matching workflows). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `PoseSearch` | Pose Search | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `Chooser` | Chooser | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Next-gen locomotion for player characters.
- Filtering motion-matching candidates by gameplay state (5.7 Chooser).

## When not to use

Simple NPCs where state machines suffice; retargeting -> `ue-ik-retargeting`.

## Workflow

1. Enable Pose Search (Edit > Plugins > Animation), restart.
2. Create a Pose Search Schema (Content Browser > Animation > Motion Matching > Pose Search Schema) for the skeleton; create a Database; add the Motion Matching node in the Anim Blueprint.
3. Use Epic's Game Animation Sample project for advanced setups (owner downloads Fab/samples).
4. 5.7: use the Pose Search field in Choosers to filter per-asset results by game logic (Experimental).

## Verify

- Use the Rewind Debugger / motion matching debug tools to inspect chosen poses and costs.
- Memory budget of databases on target platforms.

## Gotchas

- Database size grows with data; profile memory.
- Chooser integration is Experimental in 5.7.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Motion Matching (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine?application_version=5.8)
- [Motion Matching (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine?application_version=5.7)
- [UE 5.7 release notes - Motion Matching Chooser](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#motionmatchingchooserintegration(experimental))

## Related skills

- `ue-mover`
- `ue-ik-retargeting`
- `ue-cpp-gameplay`
