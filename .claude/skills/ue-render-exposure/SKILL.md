---
name: ue-render-exposure
description: "MUST use when post-process exposure standards are set or proven with a CCGS_RENDER EXPOSURE line (r.DefaultFeature.AutoExposure, FPostProcessSettings::AutoExposureMethod on APostProcessVolume). Complements ue-cpp-materials-rendering."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [art-director, engine-programmer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Lumen, Nanite, Virtual Shadow Maps, Substrate, Path Tracer, TSR, Virtual Textures, post-process/exposure, and the official renderer CVars named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Art / rendering (official auto-exposure CVars and FPostProcessSettings). Complements `ue-cpp-materials-rendering` (C++ post-process settings tables) and `ue-render-perf`.

# Post-process exposure standards

C++ field-by-field post-process tables stay in `ue-cpp-materials-rendering`. This skill proves project and volume exposure standards.

Official identifiers on both pins:

- Project defaults: `r.DefaultFeature.AutoExposure`, `r.DefaultFeature.AutoExposure.Method`, `r.DefaultFeature.AutoExposure.Bias`, `r.DefaultFeature.AutoExposure.ExtendDefaultLuminanceRange`
- Quality: `r.EyeAdaptationQuality`; optional override `r.EyeAdaptation.MethodOverride`
- Volume: `APostProcessVolume` (not `UPostProcessVolume`) holds `FPostProcessSettings Settings`. Metering is `FPostProcessSettings::AutoExposureMethod` of type `EAutoExposureMethod` (`AEM_Histogram`, `AEM_Basic`, `AEM_Manual`) in `Scene.h`. Do not treat this property as if it lived on `AVolume` or on `ACameraActor`.
- Project UI enum `EAutoExposureMethodUI` on `URendererSettings` uses the same Histogram / Basic / Manual names; it is a different type from `EAutoExposureMethod` on `FPostProcessSettings`. Quote the owner that was actually set.
- `ELocalExposureMethod::Fusion` is present and marked Experimental in its DisplayName. If used, label it experimental; do not describe Fusion as absent. `Bilateral` is the non-experimental local-exposure method.

Do not invent `r.EyeAdaptation` as a bare enable CVar (quality is `r.EyeAdaptationQuality`). On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_RENDER EXPOSURE pin=<5.7.4|5.8.4> autoexposure=<0|1> method=<AEM_Histogram|AEM_Basic|AEM_Manual> volumes=<int>`

FAIL if the line is missing, if `autoexposure` is 0 when auto-exposure was required, if `method` is missing, or if `UPostProcessVolume` was used as the volume class.


## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, set r.DefaultFeature.AutoExposure and r.DefaultFeature.AutoExposure.Method, and/or set FPostProcessSettings::AutoExposureMethod on an APostProcessVolume (not UPostProcessVolume). Launch with -RenderOffScreen. Emit CCGS_RENDER EXPOSURE autoexposure=<0|1> method=<AEM_Histogram|AEM_Basic|AEM_Manual> volumes=<int> and FAIL if method is missing or UPostProcessVolume was used. If ELocalExposureMethod::Fusion is used, label it Experimental; do not call it absent.`
2. `Leave C++ post-process field tables to ue-cpp-materials-rendering.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when post-process exposure standards must be set or proven with `CCGS_RENDER EXPOSURE`. Do NOT use it for: the C++ post-process field tables (`ue-cpp-materials-rendering`), or inventing `UPostProcessVolume` / putting `AutoExposureMethod` on the wrong class.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the required `r.DefaultFeature.AutoExposure` state, the metering method, and any `APostProcessVolume` that must override `FPostProcessSettings::AutoExposureMethod`.
3. Confirm those CVars and types on this pin. The volume class is `APostProcessVolume`; the method lives on `FPostProcessSettings`. `ELocalExposureMethod::Fusion` is experimental, not absent. Do not invent `r.EyeAdaptation` as a bare enable CVar.
4. After a lock and "May I write this to [paths]?", apply the project and/or volume settings and read them back. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_RENDER EXPOSURE`. FAIL if `autoexposure` is 0 when required, if `method` is missing, or if `UPostProcessVolume` was used as the class.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_RENDER` line is missing or when a written FAIL threshold is crossed.
- NEVER use `UPostProcessVolume`; the official volume class is `APostProcessVolume`.
- NEVER treat `FPostProcessSettings::AutoExposureMethod` as a property of `AVolume` or `ACameraActor`.
- NEVER describe `ELocalExposureMethod::Fusion` as absent; it is present and Experimental.
- NEVER invent `r.EyeAdaptation` as a bare enable CVar (`r.EyeAdaptationQuality` is the quality CVar).
- NEVER pass `-nullrhi` when proving exposure.

### 4. Definition of Done (evidence required)

- Required evidence: the project auto-exposure CVars, the owning type of the method (`URendererSettings` / `EAutoExposureMethodUI` or `FPostProcessSettings::AutoExposureMethod`), volume paths, and a `CCGS_RENDER EXPOSURE pin=... autoexposure=<0|1> method=<AEM_Histogram|AEM_Basic|AEM_Manual> volumes=...` line.
- FAIL if the line is missing, `autoexposure` is 0 when auto-exposure was required, `method` is missing, or `UPostProcessVolume` was used as the volume class.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Project used `r.DefaultFeature.AutoExposure` / `r.DefaultFeature.AutoExposure.Method` as planned
- [ ] Volume overrides used `APostProcessVolume.Settings` (`FPostProcessSettings::AutoExposureMethod`)
- [ ] `UPostProcessVolume` was not used
- [ ] `ELocalExposureMethod::Fusion` was labelled experimental if used, not called absent
- [ ] 5.7.4 used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_RENDER EXPOSURE` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `r.DefaultFeature.AutoExposure` and method CVars, `APostProcessVolume` / `FPostProcessSettings::AutoExposureMethod`, and `EAutoExposureMethod` are present. `UPostProcessVolume` is not the volume class. A live exposure pass was not executed in this staging pass. |
| 5.8.4 | The same exposure CVars and types are present. A live exposure pass was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: quote `FPostProcessSettings::AutoExposureMethod`, not a guessed camera property.
- Both pins: Fusion local exposure is Experimental.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `RendererSettings.h` (`r.DefaultFeature.AutoExposure`); `PostProcessVolume.h` (`APostProcessVolume`); `Scene.h` (`FPostProcessSettings::AutoExposureMethod`, `EAutoExposureMethod`).

<!-- skill-contract:end -->
