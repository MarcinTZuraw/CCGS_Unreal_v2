---
name: ue-render-path-tracer
description: "MUST use when the official Path Tracer must be used for a reference render and a CCGS_RENDER PATHTRACER line is required (r.PathTracing, EViewModeIndex::VMI_PathTracing, SamplesPerPixel / MaxBounces)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [art-director, engine-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Art / rendering (official Path Tracer CVars and view mode). Complements `ue-movie-render-graph` (Movie Render Graph / MRQ, not this Path Tracer proof) and `ue-render-lumen-hw-sw`.

# Path Tracer reference renders

Movie Render Graph stays in `ue-movie-render-graph`. This skill proves the official Path Tracer as a reference view.

Official identifiers on both pins:

- CVar `r.PathTracing` (registered in `PathTracing.cpp`; this is the enable CVar — do not invent `r.PathTracing.Enable`)
- View mode `EViewModeIndex::VMI_PathTracing` (value 27, DisplayName "Path Tracing") in `EngineBaseTypes.h`
- Quality: `r.PathTracing.SamplesPerPixel`, `r.PathTracing.MaxBounces`
- `r.PathTracing.Experimental` exists on both pins; treat features gated by it as experimental, not as the default proof requirement

Do not require 5.7-only Path Tracer CVars on 5.8.4 (`r.PathTracing.EnableCameraBackfaceCulling`, `r.PathTracing.TraceOpaqueFirst`, `r.PathTracing.Visualize.EnableEmissive`, `r.PathTracing.Visualize.MaxBounces`). Do not invent a Path Tracer UClass as the enable path.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi` (Path Tracer needs a real RHI).

Proof line:

`CCGS_RENDER PATHTRACER pin=<5.7.4|5.8.4> enabled=<0|1> spp=<int> bounces=<int>`

FAIL if the line is missing, if `enabled` is 0, if `spp` is 0 when a reference render was required, or if `r.PathTracing.Enable` was invented as the enable CVar.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable the Path Tracer with r.PathTracing and view mode EViewModeIndex::VMI_PathTracing. Set r.PathTracing.SamplesPerPixel and r.PathTracing.MaxBounces. Launch with -RenderOffScreen (never -nullrhi). Emit CCGS_RENDER PATHTRACER enabled=1 spp=<int> bounces=<int> and FAIL if enabled is 0 or spp is 0 when a reference was required. Do not invent r.PathTracing.Enable.`
2. `Do not treat a Lumen or Movie Render Graph pass as this proof.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the official Path Tracer must be used for a reference render and emit `CCGS_RENDER PATHTRACER`. Do NOT use it for: Movie Render Graph setup (`ue-movie-render-graph`), Lumen real-time GI (`ue-render-lumen-hw-sw`), or inventing `r.PathTracing.Enable`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the required `r.PathTracing` state, `EViewModeIndex::VMI_PathTracing`, and the planned `r.PathTracing.SamplesPerPixel` / `r.PathTracing.MaxBounces`.
3. Confirm those identifiers on this pin. The enable CVar is `r.PathTracing`, not `r.PathTracing.Enable`. Do not require 5.7-only Path Tracer CVars on 5.8.4. Treat `r.PathTracing.Experimental` gates as experimental.
4. After a lock and "May I write this to [paths]?", enable the Path Tracer view and write the reference render. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RENDER PATHTRACER`. FAIL if `enabled` is 0, if `spp` is 0 when required, or if `r.PathTracing.Enable` was invented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `r.PathTracing.Enable`; the registered enable CVar is `r.PathTracing`.
- NEVER require 5.7-only Path Tracer visualize/backface CVars on 5.8.4.
- NEVER treat a Lumen or MRQ beauty pass as this Path Tracer proof unless `r.PathTracing` was actually enabled.
- NEVER pass `-nullrhi` for a Path Tracer reference render.

### 4. Definition of Done (evidence required)

- Required evidence: the `r.PathTracing` state, view mode `VMI_PathTracing`, spp/bounces, the output path, and a `CCGS_RENDER PATHTRACER pin=... enabled=<0|1> spp=... bounces=...` line.
- FAIL if the line is missing, `enabled` is 0, `spp` is 0 when a reference render was required, or `r.PathTracing.Enable` was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Enable used `r.PathTracing` and/or `EViewModeIndex::VMI_PathTracing`
- [ ] `spp` came from `r.PathTracing.SamplesPerPixel`; bounces from `r.PathTracing.MaxBounces`
- [ ] `r.PathTracing.Enable` was not invented
- [ ] 5.7-only Path Tracer CVars were not required on 5.8.4
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_RENDER PATHTRACER` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `r.PathTracing`, `VMI_PathTracing`, `r.PathTracing.SamplesPerPixel` and `r.PathTracing.MaxBounces` are present. `r.PathTracing.Enable` is not the registered enable name. A live reference render was not executed in this staging pass. |
| 5.8.4 | The same Path Tracer enable CVar, view mode and quality CVars are present. Do not require 5.7-only Path Tracer CVars on this pin. A live reference render was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: some Path Tracer visualize CVars exist only on this pin; do not back-port them as a 5.8 requirement.
- 5.8.4: still enable with `r.PathTracing`, not an invented `.Enable` suffix.
- Both pins: MRQ graph work stays in `ue-movie-render-graph`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `PathTracing.cpp` (`TEXT("r.PathTracing")`); `EngineBaseTypes.h` (`VMI_PathTracing = 27`).

<!-- skill-contract:end -->
