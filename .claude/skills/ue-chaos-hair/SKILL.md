---
name: ue-chaos-hair
description: "Groom / Chaos Hair (plugin HairStrands): Dataflow groom setup, guide-spline simulation, kinematic/sim blending, painting; 5.8 Nanite-compatible rendering and simulation, card generation, cut/curl tools."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Groom and Chaos Hair

The Hair and Groom initiative builds a hair simulation pipeline with Dataflow, skeletal meshes and guide splines: animation-driven simulation, blending kinematic and simulated strands, guide deformers and painting.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Available; Dataflow-based groom nodes (selection-aware, cached), guide simulation, blending, painting/skin weights/guide swapping. |
| UE 5.8.4 | Adds Nanite-compatible rendering and simulation, card generation to skeletal mesh, groom cut/curl tools, prototype strand rendering. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `HairStrands` | Groom | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Hero character hair; deciding strands vs cards per platform.

## When not to use

Crowds - cards only, see `ue-metahuman-crowds`.

## Workflow

1. Enable Groom; build the groom Dataflow graph using selection-aware nodes.
2. Simulate guides; blend animated vs simulated states.
3. 5.8: generate cards to skeletal mesh for lower LODs/platforms; evaluate Nanite-compatible path ("prototype strand rendering" is not production).

## Verify

- GPU cost of strands at target resolution; LOD switch to cards.

## Gotchas

- Strand rendering is expensive; plan card fallback early.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Chaos Hair](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#chaoshair)
- [UE 5.8 release notes - Chaos Hair](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#chaoshair)

## Related skills

- `ue-dataflow`
- `ue-metahuman-creator`
