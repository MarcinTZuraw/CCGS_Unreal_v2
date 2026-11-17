---
name: ue-render-lumen-hw-sw
description: "MUST use when Lumen must be enabled and hardware versus software ray tracing must be proven with a CCGS_RENDER LUMENHWSW line. Complements ue-lumen-gi; do not use it for Lumen Lite / r.Lumen.FinalGatherMethod scalability."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, performance-analyst, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine / rendering (official Lumen project settings and HW/SW CVars). Complements `ue-lumen-gi` (GI quality / Lumen Lite / FinalGatherMethod) and `ue-megalights` (direct lighting).

# Lumen setup: hardware vs software ray tracing

`ue-lumen-gi` owns High vs Medium/Lumen Lite gather (`r.Lumen.FinalGatherMethod`, 5.8-only Lite). This skill proves Lumen is the active dynamic GI method and records whether hardware or software ray tracing is in use.

Official project settings / CVars on both pins (`RendererSettings.h`, `EngineTypes.h`):

- `r.DynamicGlobalIlluminationMethod` / `EDynamicGlobalIlluminationMethod` (`None`, `Lumen`, `ScreenSpace`, `Plugin`). This proof requires `Lumen`.
- Hardware when available: `r.Lumen.HardwareRayTracing` (`bUseHardwareRayTracingForLumen`). Lumen falls back to software when HW RT is unavailable or this is off.
- Project ray tracing support: `r.RayTracing.Enable` (and the renderer setting `bEnableRayTracing`).
- Software path: `r.GenerateMeshDistanceFields` must be on for software Lumen. `r.Lumen.TraceMeshSDFs` is the official Software Ray Tracing Mode CVar.
- Related allow switch: `r.Lumen.DiffuseIndirect.Allow`. Supported flag: `r.Lumen.Supported`.

Do not invent `r.Lumen.SoftwareRayTracing`. Do not require `r.Lumen.FinalGatherMethod` or Lumen Lite here (`r.Lumen.FinalGatherMethod` is registered on 5.8.4 only; it must not be required on 5.7.4). Do not require 5.7-only Lumen CVars (for example `r.Lumen.Supported.SM5`) on 5.8.4.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RENDER LUMENHWSW pin=<5.7.4|5.8.4> method=Lumen tracing=<HW|SW> hwrt=<0|1> meshdf=<0|1>`

FAIL if the line is missing, if `method` is not `Lumen`, if `tracing` is missing, or if software tracing was required but `meshdf` is 0.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, set r.DynamicGlobalIlluminationMethod to Lumen and prove hardware or software tracing via r.Lumen.HardwareRayTracing (SW also requires r.GenerateMeshDistanceFields=1 and may use r.Lumen.TraceMeshSDFs). Launch with -RenderOffScreen. Emit CCGS_RENDER LUMENHWSW method=Lumen tracing=<HW|SW> hwrt=<0|1> meshdf=<0|1> and FAIL if method is not Lumen or SW was required with meshdf=0. Do not invent r.Lumen.SoftwareRayTracing. Do not use r.Lumen.FinalGatherMethod as this proof.`
2. `Leave Lumen Lite / Medium gather to ue-lumen-gi.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Lumen must be enabled and hardware versus software ray tracing must be proven with `CCGS_RENDER LUMENHWSW`. Do NOT use it for: Lumen Lite / `r.Lumen.FinalGatherMethod` (`ue-lumen-gi`), MegaLights (`ue-megalights`), or Lumen reflections quality (`ue-render-lumen-reflections`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the required `r.DynamicGlobalIlluminationMethod` (`Lumen`), whether hardware or software tracing is planned, and whether mesh distance fields must be on.
3. Confirm `r.Lumen.HardwareRayTracing`, `r.GenerateMeshDistanceFields`, `r.Lumen.TraceMeshSDFs` and `r.RayTracing.Enable` on this pin. Treat `r.Lumen.SoftwareRayTracing` as absent. Do not use `r.Lumen.FinalGatherMethod` as this proof.
4. After a lock and "May I write this to [paths]?", set Lumen as the GI method and the planned HW or SW path. On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.
5. Read back the CVars and capture `CCGS_RENDER LUMENHWSW`. FAIL if `method` is not `Lumen`, if `tracing` is missing, or if software tracing was required but `meshdf` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `r.Lumen.SoftwareRayTracing`.
- NEVER treat Lumen Lite / `r.Lumen.FinalGatherMethod` as this HW vs SW proof.
- NEVER require a 5.7-only Lumen CVar on 5.8.4 (or a 5.8-only CVar on 5.7.4).
- NEVER pass `-nullrhi` when proving Lumen (needs a real RHI).

### 4. Definition of Done (evidence required)

- Required evidence: the GI method, HW/SW choice, read-back of `r.Lumen.HardwareRayTracing` and `r.GenerateMeshDistanceFields`, and a `CCGS_RENDER LUMENHWSW pin=... method=Lumen tracing=<HW|SW> hwrt=<0|1> meshdf=<0|1>` line.
- FAIL if the line is missing, `method` is not `Lumen`, `tracing` is missing, or software tracing was required but `meshdf` is 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `r.DynamicGlobalIlluminationMethod` is Lumen
- [ ] `tracing` is `HW` or `SW` from `r.Lumen.HardwareRayTracing` (and `r.RayTracing.Enable` when HW)
- [ ] Software path has `r.GenerateMeshDistanceFields` on (`meshdf=1`) when SW is required
- [ ] Lumen Lite / FinalGatherMethod was not used as this proof
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_RENDER LUMENHWSW` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `r.DynamicGlobalIlluminationMethod`, `r.Lumen.HardwareRayTracing`, `r.GenerateMeshDistanceFields`, `r.Lumen.TraceMeshSDFs` and `r.RayTracing.Enable` are present. `r.Lumen.SoftwareRayTracing` was not found. A live Lumen enablement was not executed in this staging pass. |
| 5.8.4 | The same Lumen HW/SW settings are present. Do not require 5.7-only Lumen CVars on this pin. A live Lumen enablement was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: do not call 5.8-only Lumen Lite as a requirement of this skill (`ue-lumen-gi`).
- 5.8.4: do not require 5.7-only CVars such as `r.Lumen.Supported.SM5`.
- Both pins: MegaLights is a different direct-lighting stack.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Classes/Engine/RendererSettings.h`, `EngineTypes.h` (`EDynamicGlobalIlluminationMethod`).

<!-- skill-contract:end -->
