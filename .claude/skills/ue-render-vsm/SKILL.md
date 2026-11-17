---
name: ue-render-vsm
description: "MUST use when Virtual Shadow Maps are enabled or proven with a CCGS_RENDER VSM line (r.Shadow.Virtual.Enable, EShadowMapMethod::VirtualShadowMaps). Complements ue-megalights; VSM is unsupported with Forward Shading."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, performance-analyst, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine / rendering (official VSM project setting and CVars). Complements `ue-megalights` (hardware-RT area lights) and `ue-render-nanite-meshes`.

# Virtual Shadow Maps

MegaLights stays in `ue-megalights`. This skill proves Virtual Shadow Maps.

Official settings on both pins (`EngineTypes.h`, `RendererSettings.h`):

- `r.Shadow.Virtual.Enable` (must match `EShadowMapMethod`: `ShadowMaps` or `VirtualShadowMaps`)
- The enum value `EShadowMapMethod::VirtualShadowMaps` is present on both pins. It is **not absent**. The renderer setting tooltip states that Virtual Shadow Maps are **not supported** when Forward Shading is enabled for the project; the project automatically uses Shadow Maps in that configuration. Record forward shading as a blocked/not-supported case (NOT ASSESSED or FAIL per the plan), do not describe the enum as missing.
- Debug / stats (optional but official): `r.Shadow.Virtual.ShowStats`, `r.Shadow.Virtual.Visualize`, `r.Shadow.Virtual.Cache`

Do not invent `r.Shadow.Virtual` as a bare enable CVar (the registered enable name is `r.Shadow.Virtual.Enable`). Do not require 5.7-only VSM CVars (`r.Shadow.Virtual.ForceOnlyVirtualShadowMaps`, `r.Shadow.Virtual.NonNaniteVSM`, `r.Shadow.Virtual.DistantLightForceCacheFootprintFraction`, `r.Shadow.Virtual.UseConservativeDistantLightThreshold`) on 5.8.4, or 5.8-only VSM CVars on 5.7.4.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RENDER VSM pin=<5.7.4|5.8.4> enable=<0|1> forward_shading=<0|1> stats=<0|1>`

FAIL if the line is missing, if `enable` is 0 when VSM was required, if VSM was required while `forward_shading` is 1, or if `EShadowMapMethod::VirtualShadowMaps` was described as absent.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, set r.Shadow.Virtual.Enable so EShadowMapMethod is VirtualShadowMaps. If Forward Shading is enabled, VSM is not supported (enum is present; do not call it absent) — do not require enable=1 in that configuration. Launch with -RenderOffScreen. Emit CCGS_RENDER VSM enable=<0|1> forward_shading=<0|1> stats=<0|1> and FAIL if VSM was required under Forward Shading or the enum was described as absent. Do not invent r.Shadow.Virtual as the enable CVar.`
2. `Leave MegaLights to ue-megalights.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Virtual Shadow Maps must be enabled or proven with `CCGS_RENDER VSM`. Do NOT use it for: MegaLights (`ue-megalights`), or describing `EShadowMapMethod::VirtualShadowMaps` as absent when Forward Shading makes VSM not supported.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether VSM must be on, whether the project uses Forward Shading, and whether `r.Shadow.Virtual.ShowStats` or `r.Shadow.Virtual.Visualize` is required.
3. Confirm `r.Shadow.Virtual.Enable` and `EShadowMapMethod::VirtualShadowMaps` on this pin. If Forward Shading is on, VSM is not supported (the project falls back to Shadow Maps); do not treat the enum as missing. Do not invent a bare `r.Shadow.Virtual` enable CVar.
4. After a lock and "May I write this to [paths]?", set VSM only when Forward Shading is off. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RENDER VSM`. FAIL if `enable` is 0 when VSM was required, if VSM was required under Forward Shading, or if the VirtualShadowMaps enum was described as absent.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a bare `r.Shadow.Virtual` enable CVar; the registered name is `r.Shadow.Virtual.Enable`.
- NEVER describe `EShadowMapMethod::VirtualShadowMaps` as absent; under Forward Shading it is present but VSM is not supported.
- NEVER require 5.7-only or 5.8-only VSM CVars on the other pin.
- NEVER pass `-nullrhi` when proving VSM.

### 4. Definition of Done (evidence required)

- Required evidence: the `r.Shadow.Virtual.Enable` value, Forward Shading state, optional ShowStats/Visualize, and a `CCGS_RENDER VSM pin=... enable=<0|1> forward_shading=<0|1> stats=<0|1>` line.
- FAIL if the line is missing, `enable` is 0 when VSM was required, VSM was required while Forward Shading is on, or `EShadowMapMethod::VirtualShadowMaps` was described as absent.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `r.Shadow.Virtual.Enable` matches the plan
- [ ] Forward Shading was checked; VSM was not required when it is not supported in that configuration
- [ ] `EShadowMapMethod::VirtualShadowMaps` was not called absent
- [ ] Pin-only VSM CVars were not required on the other pin
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_RENDER VSM` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `r.Shadow.Virtual.Enable`, `EShadowMapMethod::VirtualShadowMaps`, `r.Shadow.Virtual.ShowStats` and `r.Shadow.Virtual.Visualize` are present. VSM is not supported with Forward Shading. A live VSM enablement was not executed in this staging pass. |
| 5.8.4 | The same VSM settings are present. Do not require 5.7-only VSM CVars on this pin. A live VSM enablement was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: Forward Shading -> VSM not supported (fallback to Shadow Maps), enum still present.
- Both pins: MegaLights is a different feature.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `EngineTypes.h` (`EShadowMapMethod`); `RendererSettings.h` (VSM vs Forward Shading tooltip); `r.Shadow.Virtual.Enable`.

<!-- skill-contract:end -->
