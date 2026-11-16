---
name: ue-substrate
description: "Substrate (production-ready, default for new projects from 5.7): Adaptive vs Blendable GBuffer, opting in existing projects, r.Substrate.* settings; 5.8 X-Rite AxF import and experimental Toon/NPR shading."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, art-director
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Substrate materials

Substrate is a modular, physically grounded material framework replacing fixed shading models. Two rendering paths: Adaptive GBuffer (per-pixel topology, layered closures on modern hardware) and Blendable GBuffer (simplified fallback for broad platform support).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Production-ready, enabled by default for new projects; upgraded projects stay non-Substrate until opted in. |
| UE 5.8.4 | Production-ready; adds AxF measured-material import and Substrate Toon/NPR shading (Experimental, Blendable GBuffer only). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| (engine material system - no plugin) | - | 5.7.4 and 5.8.4 | n/a |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Starting a project's material library or deciding whether to opt an upgraded project in.
- Stylized/toon looks on 5.8.

## When not to use

Shader compile/packaging issues -> `/ue-packaging`.

## Workflow

1. Check the project: new 5.7+ projects have Substrate on; existing projects opt in via Project Settings > Rendering (Substrate materials) and restart. Decide via `/architecture-decision` - it changes every material.
2. Pick the GBuffer format per platform (Adaptive vs Blendable).
3. Budget with Project Settings / cvars `r.Substrate.BytesPerPixel` and `r.Substrate.MaxClosureCount`.
4. Decals: Blendable GBuffer supports blendable and DBuffer decals (DBuffer default on); normal read in DBuffer is experimental via `r.Substrate.DBufferPass`.
5. 5.8 NPR: Substrate Toon BSDF + Toon Profile asset (Experimental, built on Blendable GBuffer). 5.8 AxF: import X-Rite AxF (from Pantora) as Substrate.

## Verify

- Review materials on the lowest target platform; shader complexity view; unmeasured = `NOT ASSESSED`.

## Gotchas

- Opting in an old project is a project-wide visual change - snapshot reference shots first.
- Toon shading is Experimental and Blendable-only.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Overview of Substrate Materials (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine?application_version=5.8)
- [Overview of Substrate Materials (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine?application_version=5.7)
- [UE 5.7 release notes - Substrate](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#substrate)
- [UE 5.8 release notes - Substrate NPR](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#substratenprshading(experimental))

## Related skills

- `ue-asset-pipeline`
- `ue-import-interchange`
