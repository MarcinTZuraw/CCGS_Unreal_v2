---
name: ue-render-tsr
description: "MUST use when Temporal Super-Resolution is set as the anti-aliasing method and proven with a CCGS_RENDER TSR line (r.AntiAliasingMethod = AAM_TSR). Do not require DLSS, FSR or XeSS (not in the official engine trees)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, engine-programmer, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance / rendering (official TSR CVars and EAntiAliasingMethod). Complements `ue-render-perf` (millisecond budgets) and `ue-cpp-materials-rendering` (mentions r.AntiAliasingMethod).

# TSR (official Epic upscaler)

This skill proves Epic's Temporal Super-Resolution.

Official identifiers on both pins (`SceneUtils.h`, `TemporalSuperResolution.cpp`):

- `r.AntiAliasingMethod` with `EAntiAliasingMethod::AAM_TSR` (DisplayName "Temporal Super-Resolution (TSR)"). Enum order: `AAM_None`, `AAM_FXAA`, `AAM_TemporalAA`, `AAM_MSAA`, `AAM_TSR`, `AAM_SMAA`.
- `AAM_MSAA` is **present**; it is only supported with forward shading (`r.MSAACount` controls samples). Do not describe MSAA as absent.
- `AAM_SMAA` is present. This proof still requires `AAM_TSR`, not SMAA or TAA.
- TSR CVars: `r.TSR.History.ScreenPercentage`, `r.TSR.ShadingRejection.Flickering`, `r.TSR.Visualize` (optional), and `r.ScreenPercentage` for the output resolution scale

DLSS, FSR and XeSS plugins were not found in the official engine trees outside Marketplace. Do not require them and do not invent their CVars as this proof.

There is a typo CVar `r.TSR.AplhaChannel` in source alongside `r.TSR.AlphaChannel`. Prefer the correctly spelled `r.TSR.AlphaChannel` if an alpha history CVar is needed; do not treat the typo name as the preferred spelling. Do not require 5.8-only or 5.7-only `r.TSR.ThinGeometryDetection.*` variants on the other pin.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RENDER TSR pin=<5.7.4|5.8.4> method=AAM_TSR screenpct=<float>`

FAIL if the line is missing, if `method` is not `AAM_TSR`, or if DLSS/FSR/XeSS was required as the official upscaler.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, set r.AntiAliasingMethod to AAM_TSR and record r.ScreenPercentage / r.TSR.History.ScreenPercentage. Launch with -RenderOffScreen. Emit CCGS_RENDER TSR method=AAM_TSR screenpct=<float> and FAIL if method is not AAM_TSR. Do not require DLSS, FSR or XeSS. Do not describe AAM_MSAA as absent (it is only supported with forward shading).`
2. `Do not treat AAM_TemporalAA as this proof.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official TSR must be set as the anti-aliasing method and emit `CCGS_RENDER TSR`. Do NOT use it for: inventing DLSS/FSR/XeSS as official tree requirements, or treating `AAM_MSAA` as absent (it is only supported with forward shading).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the required anti-aliasing method (`AAM_TSR`), and the planned `r.ScreenPercentage` / `r.TSR.History.ScreenPercentage` values.
3. Confirm `r.AntiAliasingMethod` and `EAntiAliasingMethod::AAM_TSR` on this pin. `AAM_MSAA` is present but only supported with forward shading — do not call it absent. Do not require DLSS, FSR or XeSS from the official trees.
4. After a lock and "May I write this to [paths]?", set `r.AntiAliasingMethod` to `AAM_TSR` and read the CVars back. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RENDER TSR`. FAIL if `method` is not `AAM_TSR` or if DLSS/FSR/XeSS was required as the official upscaler.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER require DLSS, FSR or XeSS as official (non-Marketplace) engine-tree upscalers.
- NEVER describe `AAM_MSAA` as absent; it is only supported with forward shading.
- NEVER treat `AAM_TemporalAA` or `AAM_SMAA` as a TSR PASS.
- NEVER pass `-nullrhi` when proving TSR.

### 4. Definition of Done (evidence required)

- Required evidence: the `r.AntiAliasingMethod` value (`AAM_TSR`), screen-percentage CVars, and a `CCGS_RENDER TSR pin=... method=AAM_TSR screenpct=...` line.
- FAIL if the line is missing, `method` is not `AAM_TSR`, or DLSS/FSR/XeSS was required as the official upscaler.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `r.AntiAliasingMethod` is `AAM_TSR`
- [ ] `r.ScreenPercentage` / `r.TSR.History.ScreenPercentage` were recorded when planned
- [ ] `AAM_MSAA` was not called absent
- [ ] DLSS / FSR / XeSS were not required from the official trees
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_RENDER TSR` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `r.AntiAliasingMethod`, `AAM_TSR`, `r.TSR.History.ScreenPercentage` and `r.ScreenPercentage` are present. DLSS/FSR/XeSS were not found as official non-Marketplace plugins. A live TSR enablement was not executed in this staging pass. |
| 5.8.4 | The same TSR identifiers are present. Do not require pin-only ThinGeometryDetection CVars on the other pin. A live TSR enablement was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: MSAA is only supported with forward shading; TSR is the official Epic upscaler for this proof.
- Both pins: millisecond budgets belong in `ue-render-perf`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `SceneUtils.h` (`EAntiAliasingMethod::AAM_TSR`); `r.AntiAliasingMethod`; `r.TSR.History.ScreenPercentage`.

<!-- skill-contract:end -->
