---
name: ue-movie-render-graph
description: "Movie Render Graph (Production Ready 5.8; plugin MovieRenderPipeline): graph configs, 5.7 MPC modifier, per-output burn-in, naming tokens, EXR metadata; 5.8 Light Modifier, Accumulation DOF, new Queue window."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, release-manager]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, release-manager
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Movie Render Graph / Movie Render Queue

Movie Render Graph is the graph-based configuration for Movie Render Queue renders (trailers, marketing, cinematics). In 5.8 graph configs support all major legacy preset features; future features are graph-only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Movie Render Graph available (MPC Modifier, burn-in per output, naming control, EXR metadata per layer). |
| UE 5.8.4 | Production Ready; new features are graph-only; Light Modifier, Accumulation DOF, basic-config Queue window. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `MovieRenderPipeline` | Movie Render Queue | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `AccumulationDOF` | Accumulation Depth of Field | 5.8.4 | 5.8.4: not set |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Trailer/cinematic renders, multi-layer outputs for compositing.

## When not to use

Real-time captures for QA - use automation/Insights.

## Workflow

1. Enable Movie Render Queue; build a graph config (prefer graphs over legacy presets).
2. 5.7: MPC Modifier per render layer; burn-in per output type; naming tokens incl. `{renderer_name}`/`{renderer_sub_name}`; EXR metadata per layer.
3. 5.8: Light Modifier per layer (Light Actor Type Condition on Collection); Accumulation DOF (render time grows linearly with samples); new Queue window basic config savable as a graph.
4. Render outputs are generated assets - store outside Content/ and log provenance.

## Verify

- Render a 2-second test; check EXR layers/metadata in the comp tool; audio submix if needed (5.8).

## Gotchas

- Accumulation DOF is costly per sample.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Movie Render Graph](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#materialparametercollectionmodifier)
- [UE 5.8 release notes - Movie Render Graph](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#movierendergraph(productionready))

## Related skills

- `ue-sequencer-anim-tools`
- `ue-composure`
