---
name: ue-metasound-node-config
description: "MetaSound programmer features: Node Configuration (5.7; 5.8 Experimental expansions, FClassInterface stable), MetaSound Templates (5.8 Experimental), Format/Channel Agnostic Types (CAT) and new CAT nodes."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [audio-director, engine-programmer, sound-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** audio-director, engine-programmer, sound-designer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# MetaSound Node Configuration, Templates and CAT

Node Configuration lets a MetaSound node change its own inputs/outputs via the Details panel; Templates (5.8) are C++ UStructs that rebuild a MetaSound graph from designer-facing properties; CAT carries multichannel audio of any format in one pin type.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Node Configuration introduced; CAT audio-rate multichannel type. |
| UE 5.8.4 | Node Configuration Experimental expansions; Templates Experimental; CAT Experimental with Ambisonics, Wave Player 2.0, CAT Mixer, Grain Player. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `Metasound` | MetaSound | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Writing custom MetaSound nodes in C++; building designer-friendly sound tools.

## When not to use

Plain MetaSound authoring -> `/ue-metasounds`.

## Workflow

1. 5.8: use `FMetaSoundDynamicInterfaceNodeConfiguration` for sub-interface counts; the Node Update Transform API for interface migrations; `FNodeClassMetadata::DefaultInterface` takes `FClassInterface` (no longer experimental).
2. Templates: designers pick a template from the MetaSound Editor toolbar; a Randomizer template ships as reference; convertible back to a standard MetaSound.
3. CAT (5.8): data-defined formats, first-order Ambisonics, automatic transcoding at graph boundaries.

## Verify

- Unit/automation tests for custom nodes; listen tests on target speaker layouts.

## Gotchas

- Experimental APIs; removed deprecated helpers in 5.8 may break 5.7 code - branch by pin.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - MetaSound Node Configuration](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#metasoundnodeconfiguration)
- [UE 5.8 release notes - MetaSound Templates](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#metasoundtemplates(experimental))

## Related skills

- `ue-metasounds`
- `ue-audio-insights`
