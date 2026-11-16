---
name: ue-fast-geometry-streaming
description: "Fast Geometry Streaming plugin (Experimental): World Partition runtime cell transformer turning static components into lightweight FastGeo primitives; 5.8 adds decals and lights, DefaultFastGeoStreaming.ini."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, world-builder, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** engine-programmer, world-builder, performance-analyst
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Fast Geometry Streaming (FastGeo)

Fast Geometry Streaming transforms eligible components in World Partition cells into lightweight primitives during runtime cell transformation to cut streaming and game-thread cost; PCG GPU can spawn into it via PCG FastGeo Interop.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Experimental (plugin present in 5.7.4, initial release 5.6). |
| UE 5.8.4 | Experimental (decal/point/spot/rect light components, mesh paint textures, physics resolver functions, config renamed). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `FastGeoStreaming` | FastGeo Streaming | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `PCGFastGeoInterop` | Procedural Content Generation Framework (PCG) FastGeo Interop | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Open worlds with heavy static content streaming hitches.

## When not to use

Small or linear levels; Mesh Terrain specifics -> `ue-mesh-terrain`.

## Workflow

1. Get `technical-director` sign-off (Experimental).
2. Enable the plugin; in 5.8 the config file is `DefaultFastGeoStreaming.ini` (was `FastGeoStreaming.ini`).
3. Check which components are transformable; Blueprint actors that are not fully transformable were a source of duplicated ISM instances (fixed in 5.8).
4. Measure streaming before/after with `/ue-insights-profile` and `/ue-world-partition`.

## Verify

- PIE and packaged runs; check for primitives incorrectly visible after ejecting (fixed in 5.8).

## Gotchas

- Experimental API (`IPhysicsBodyInstanceOwnerResolver` gained functions in 5.8) - expect change.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.8 release notes - Fast Geometry Streaming](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#fastgeometrystreaming(experimental))
- [UE 5.7 release notes - PCG GPU Fast Geo Interop](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#gpufastgeointerop)

## Related skills

- `ue-world-partition`
- `ue-pcg-framework`
