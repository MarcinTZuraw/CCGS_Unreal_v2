---
name: ue-motion-design
description: "Motion Design toolset (plugin Avalanche; Production Ready in 5.7): Text3D rich text, Transition Logic default scene, Remote Control UX, Scene State, Data Link - broadcast-style motion graphics, menus, title cards."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, technical-artist, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** ui-programmer, technical-artist, art-director
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Motion Design (Avalanche)

Motion Design is Epic's 2D/3D motion-graphics toolset (broadcast graphics, title cards); 5.7 hardened packaging, Text3D rich text and masking, Transition Logic, Remote Control, Scene State and Material Designer.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Production Ready. |
| UE 5.8.4 | Available (plugin present). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `Avalanche` | Motion Design | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Title sequences, trailers' graphics, stylized 3D menus.

## When not to use

Gameplay UI -> `/ue-umg-commonui`.

## Workflow

1. Enable Motion Design; use Text3D style sets for rich text sections.
2. Use *Create Transition Logic Default Scene* to generate In/Out/Layer Change sequences.
3. Remote Control: categories and String List controllers.

## Verify

- Package a test build containing the motion design level (packaging was hardened in 5.7).

## Gotchas

- Broadcast-oriented; check performance before using in-game.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Motion Design](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#motiondesignproductionready)

## Related skills

- `ue-umg-commonui`
- `ue-sequencer-anim-tools`
