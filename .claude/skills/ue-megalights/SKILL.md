---
name: ue-megalights
description: "MegaLights direct lighting (Beta 5.7, Production Ready 5.8): many shadowed area lights via hardware ray tracing; enable in Project Settings > Rendering > Direct Lighting; documented cvars, debug views, scalability."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, engine-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, engine-programmer, performance-analyst
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# MegaLights

MegaLights is a direct-lighting path that lets artists place orders of magnitude more dynamic, shadowed area lights, using ray tracing for soft shadows, and also reduces unshadowed light evaluation cost; it supports Volumetric Fog and translucency and is designed for current-generation consoles.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Beta (adds directional light, Niagara particle lights, translucency, hair strands support). |
| UE 5.8.4 | Production Ready (less noise, transmission, froxel translucency, lighting channels, cloud shadows, first-person weapon support, Light finder and Ray visualizer tools). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| (engine renderer feature - no plugin) | - | 5.7.4 and 5.8.4 | n/a |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Lighting-heavy interiors, night cities, many textured area lights.
- Diagnosing MegaLights noise or cost.

## When not to use

Platforms without hardware ray tracing - the setting is unavailable. Global illumination -> `ue-lumen-gi`.

## Workflow

1. Project Settings > Rendering: enable **Support Hardware Ray Tracing** first; then Rendering > Direct Lighting > MegaLights (config change - lock + ask).
2. Once enabled all local lights use MegaLights. Opt a light out with the light component's *Allow MegaLights*; choose *MegaLights Shadow Method* (Default / Ray Tracing / Virtual Shadow Map). Post Process Volumes can enable/disable it per area.
3. Directional lights are off by default: `r.MegaLights.DirectionalLights 1`.
4. Disable per scalability level or device profile with `r.MegaLights.Allowed 0`.
5. Niagara: particle lights are only handled when enabled in the asset (Light Renderer module, Allow MegaLights) unless `r.MegaLights.SimpleLightMode` says otherwise.
6. Far-field traces: `r.MegaLights.HardwareRayTracing.FarField` in DefaultEngine.ini, requires World Partition HLOD.
7. Alpha-masked surfaces in ray tracing: `r.MegaLights.HardwareRayTracing.EvaluateMaterialMode 1` (cost).

## Verify

- Debug a pixel with `r.MegaLights.Debug 1` (+ `r.ShaderPrint.Lock 1`); use the lighting-complexity heatmap and light list.
- Performance knobs documented by Epic: `r.MegaLights.DownsampleMode`, `r.MegaLights.NumSamplesPerPixel`, `r.LightCulling.*`; disable async compute with `r.RDG.AsyncCompute 0` only while profiling.
- Record GPU timings with `/ue-insights-profile`; unmeasured = `NOT ASSESSED`.

## Gotchas

- Avoid lights inside geometry; tighten light bounds.
- Missing shadows at distance may be ray-tracing scene culling (`r.RayTracing.Culling.*`) or Nanite fallback meshes (set Fallback Target to Relative Error).
- On the 5.7 pin this is Beta: get `technical-director` sign-off.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [MegaLights (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/megalights-in-unreal-engine?application_version=5.8)
- [MegaLights (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/megalights-in-unreal-engine?application_version=5.7)
- [UE 5.7 release notes - MegaLights (Beta)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#megalights(beta))
- [UE 5.8 release notes - MegaLights](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#megalights)

## Related skills

- `ue-lumen-gi`
- `ue-niagara`
- `ue-insights-profile`
