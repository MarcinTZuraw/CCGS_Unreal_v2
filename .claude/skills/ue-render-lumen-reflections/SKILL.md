---
name: ue-render-lumen-reflections
description: "MUST use when Lumen Reflections must be set as the reflection method and proven with a CCGS_RENDER LUMENREFL line (r.ReflectionMethod, r.Lumen.Reflections.Allow, optional HW reflection traces). Complements ue-lumen-gi Medium-quality SSR notes."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [art-director, engine-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Art / rendering (official reflection method and Lumen reflection CVars). Complements `ue-lumen-gi` (Medium reflection quality may disable Lumen Reflections in favour of SSR) and `ue-render-lumen-hw-sw`.

# Lumen Reflections setup

`ue-lumen-gi` already notes that 5.8 Medium reflection quality can disable Lumen Reflections and use SSR. This skill proves Lumen Reflections as the active method and records official reflection CVars.

Official settings on both pins:

- `r.ReflectionMethod` / `EReflectionMethod` (`None`, `Lumen`, `ScreenSpace`)
- `r.Lumen.Reflections.Allow`
- Hardware reflection traces: `r.Lumen.Reflections.HardwareRayTracing` (and related `HitLighting`, `FarField` when used)
- `r.Lumen.Reflections.MaxBounces`
- Optional translucency: `r.Lumen.TranslucencyReflections.FrontLayer.Allow` / `Enable` (project enable also exists as `r.Lumen.TranslucencyReflections.FrontLayer.EnableForProject`)
- Debug: `r.Lumen.Reflections.VisualizeTraces` (optional, not required)

This proof requires `r.ReflectionMethod` = Lumen and `r.Lumen.Reflections.Allow` on. Do not treat a Medium scalability SSR fallback as a PASS for this line. Do not invent unsourced reflection CVars. Do not require 5.8-only or 5.7-only Lumen reflection CVars on the other pin.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RENDER LUMENREFL pin=<5.7.4|5.8.4> method=Lumen allow=<0|1> hwrt=<0|1> bounces=<int>`

FAIL if the line is missing, if `method` is not `Lumen`, or if `allow` is 0.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, set r.ReflectionMethod to Lumen and r.Lumen.Reflections.Allow=1. Record r.Lumen.Reflections.HardwareRayTracing and r.Lumen.Reflections.MaxBounces. Launch with -RenderOffScreen. Emit CCGS_RENDER LUMENREFL method=Lumen allow=1 hwrt=<0|1> bounces=<int> and FAIL if method is not Lumen or allow is 0. Do not treat Medium-quality SSR as this proof.`
2. `Leave Lumen Lite / FinalGatherMethod to ue-lumen-gi.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Lumen Reflections must be set as the reflection method and proven with `CCGS_RENDER LUMENREFL`. Do NOT use it for: Lumen Lite / FinalGather (`ue-lumen-gi`), HW vs SW GI setup (`ue-render-lumen-hw-sw`), or treating Medium-quality SSR as this proof.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the required reflection method (`Lumen`), whether hardware reflection traces are planned, and the `MaxBounces` value if specified.
3. Confirm `r.ReflectionMethod`, `r.Lumen.Reflections.Allow`, `r.Lumen.Reflections.HardwareRayTracing` and `r.Lumen.Reflections.MaxBounces` on this pin. Do not invent unsourced reflection CVars.
4. After a lock and "May I write this to [paths]?", set Lumen Reflections on and read the CVars back. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RENDER LUMENREFL`. FAIL if `method` is not `Lumen` or `allow` is 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER treat a Medium-quality SSR fallback as a Lumen Reflections PASS.
- NEVER invent unsourced `r.Lumen.Reflections.*` names.
- NEVER require a pin-only Lumen reflection CVar on the other pin.
- NEVER pass `-nullrhi` when proving Lumen Reflections.

### 4. Definition of Done (evidence required)

- Required evidence: the reflection method, allow/HW flags, bounce count, CVar read-back, and a `CCGS_RENDER LUMENREFL pin=... method=Lumen allow=<0|1> hwrt=<0|1> bounces=...` line.
- FAIL if the line is missing, `method` is not `Lumen`, or `allow` is 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `r.ReflectionMethod` is Lumen and `r.Lumen.Reflections.Allow` is on
- [ ] `hwrt` and `bounces` were read from official CVars when planned
- [ ] Medium-quality SSR was not counted as this proof
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_RENDER LUMENREFL` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `r.ReflectionMethod`, `r.Lumen.Reflections.Allow`, `r.Lumen.Reflections.HardwareRayTracing` and `r.Lumen.Reflections.MaxBounces` are present. A live reflections enablement was not executed in this staging pass. |
| 5.8.4 | The same Lumen reflection CVars are present. A live reflections enablement was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: Medium scalability may turn Lumen Reflections off; that is a FAIL for this proof, and a topic for `ue-lumen-gi`.
- Both pins: GI HW vs SW is `ue-render-lumen-hw-sw`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `EngineTypes.h` (`EReflectionMethod`); `r.Lumen.Reflections.Allow` / `HardwareRayTracing` / `MaxBounces`.

<!-- skill-contract:end -->
