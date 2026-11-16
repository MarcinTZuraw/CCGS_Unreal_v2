---
name: ue-mutable
description: "Mutable runtime skeletal mesh customization: 5.7 Dataless Customizable Objects (Experimental); 5.8 production ready, skeletal mesh pin, parallel updates for crowds. Plugins Mutable, MutableClothing, MutableDataflow."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, gameplay-programmer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Mutable (Customizable Objects)

Mutable generates skeletal meshes, materials and textures at runtime from Customizable Objects (character creators, gear variations). Dataless objects evaluate parameters at runtime instead of compile time for faster compiles, smaller packages and normal encryption/packaging.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Available; Dataless Mutable Experimental. |
| UE 5.8.4 | Production ready. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `Mutable` | Mutable | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `MutableClothing` | Mutable Clothing | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `MutableDataflow` | Mutable Dataflow Extensions | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `MutableAssetUserData` | Mutable Asset User Data | 5.8.4 | 5.8.4: true |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Character customization systems; variation for crowds.

## When not to use

Static variants only - plain assets are simpler.

## Workflow

1. Enable Mutable; author a Customizable Object.
2. Consider converting to dataless (5.7 Experimental, 5.8 production) for iteration and patching; it is optimised for mesh operations and simple texture composition.
3. 5.8: use the skeletal mesh pin instead of per-section work; parallel updates help crowd throughput.

## Verify

- Measure generation time and memory per instance on target hardware.

## Gotchas

- On 5.7.4 dataless is Experimental - sign-off needed.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Dataless Mutable](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#datalessmutable(experimental))
- [UE 5.8 release notes - Mutable](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#mutable)

## Related skills

- `ue-metahuman-crowds`
- `ue-chaos-cloth`
