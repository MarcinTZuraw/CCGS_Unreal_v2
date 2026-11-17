---
name: ue-render-virtual-textures
description: "MUST use when streaming Virtual Textures (not landscape RVT) must be enabled or proven with a CCGS_RENDER VT line (r.VirtualTextures, r.VT.PoolSizeScale, UVirtualTexture2D). Complements ue-landscape-rvt-and-grass."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, performance-analyst, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine (official streaming VT CVars and UVirtualTexture2D). Complements `ue-landscape-rvt-and-grass` (Runtime Virtual Texture volumes, landscape grass) and `ue-cpp-materials-rendering`.

# Streaming Virtual Textures (not landscape RVT)

Landscape Runtime Virtual Textures stay in `ue-landscape-rvt-and-grass`. This skill proves **streaming** Virtual Textures.

Official identifiers on both pins:

- Enable: `r.VirtualTextures` (renderer project setting)
- Pool / budget: `r.VT.PoolSizeScale`, `r.VT.MaxUploadsPerFrame`
- Debug: `r.VT.Visualize`, optional `r.VT.Residency.Show`
- Streaming texture class: `UVirtualTexture2D` (extends `UTexture2D`, `VirtualTexture.h`). Base `UVirtualTexture` is a distinct `UObject` type — do not call `UVirtualTexture2D` methods as if they lived on `UTexture` or on `URuntimeVirtualTexture`.

Do not use `URuntimeVirtualTexture`, RVT volumes, or `r.VT.RVT.*` as this proof (those belong to `ue-landscape-rvt-and-grass`). Do not invent `UVirtualTexture2D` factories that are not in `VirtualTexture.h`. Do not require 5.8-only or 5.7-only `r.VT.*` CVars (`r.VT.UploadUseLegacyPath` is 5.7-only; several upload/time-budget CVars are 5.8-only) on the other pin.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RENDER VT pin=<5.7.4|5.8.4> enabled=<0|1> textures=<int> pool_scale=<float>`

FAIL if the line is missing, if `enabled` is 0, if `textures` is 0, or if an RVT volume / `URuntimeVirtualTexture` was counted as this streaming-VT proof.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, set r.VirtualTextures=1 and prove streaming UVirtualTexture2D assets (not URuntimeVirtualTexture). Record r.VT.PoolSizeScale and r.VT.MaxUploadsPerFrame. Launch with -RenderOffScreen. Emit CCGS_RENDER VT enabled=1 textures=<int> pool_scale=<float> and FAIL if enabled is 0, textures is 0, or an RVT volume was counted. Do not call UVirtualTexture2D APIs as if they belonged to URuntimeVirtualTexture.`
2. `Leave landscape RVT to ue-landscape-rvt-and-grass.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when streaming Virtual Textures must be enabled or proven with `CCGS_RENDER VT`. Do NOT use it for: landscape Runtime Virtual Textures (`ue-landscape-rvt-and-grass`), or calling `UVirtualTexture2D` APIs as if they belonged to `URuntimeVirtualTexture`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the required `r.VirtualTextures` state, the `UVirtualTexture2D` assets, and the planned `r.VT.PoolSizeScale` / `r.VT.MaxUploadsPerFrame` values.
3. Confirm `r.VirtualTextures` and `UVirtualTexture2D` on this pin. Do not count `URuntimeVirtualTexture` or `r.VT.RVT.*` here. Do not require pin-only `r.VT.*` CVars on the other pin.
4. After a lock and "May I write this to [paths]?", enable streaming VT and read the CVars back. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RENDER VT`. FAIL if `enabled` is 0, if `textures` is 0, or if RVT assets were counted as this proof.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER count `URuntimeVirtualTexture` or landscape RVT volumes as this streaming-VT proof.
- NEVER call `UVirtualTexture2D` APIs as if they lived on `UTexture` or `URuntimeVirtualTexture`.
- NEVER require 5.7-only `r.VT.UploadUseLegacyPath` on 5.8.4, or 5.8-only `r.VT.*` time-budget CVars on 5.7.4.
- NEVER pass `-nullrhi` when proving virtual textures.

### 4. Definition of Done (evidence required)

- Required evidence: the `r.VirtualTextures` state, `UVirtualTexture2D` counts, pool CVars, and a `CCGS_RENDER VT pin=... enabled=<0|1> textures=... pool_scale=...` line.
- FAIL if the line is missing, `enabled` is 0, `textures` is 0, or an RVT / `URuntimeVirtualTexture` asset was counted as this proof.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `r.VirtualTextures` is on (`enabled=1`)
- [ ] Assets are `UVirtualTexture2D` (`textures>=1`)
- [ ] Landscape RVT / `URuntimeVirtualTexture` was not counted
- [ ] Pin-only `r.VT.*` CVars were not required on the other pin
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_RENDER VT` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `r.VirtualTextures`, `r.VT.PoolSizeScale`, `r.VT.MaxUploadsPerFrame`, `r.VT.Visualize` and `UVirtualTexture2D` are present. A live streaming-VT enablement was not executed in this staging pass. |
| 5.8.4 | The same streaming VT CVars and `UVirtualTexture2D` are present. Do not require 5.7-only or 5.8-only `r.VT.*` CVars on the wrong pin. A live streaming-VT enablement was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `r.VT.UploadUseLegacyPath` is 5.7-only and is not this proof.
- 5.8.4: do not require that CVar; do not require 5.8-only upload time-budget CVars on 5.7.
- Both pins: landscape RVT stays in `ue-landscape-rvt-and-grass`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `RendererSettings.h` (`r.VirtualTextures`); `VirtualTexture.h` (`UVirtualTexture2D`); `r.VT.PoolSizeScale`, `r.VT.MaxUploadsPerFrame`.

<!-- skill-contract:end -->
