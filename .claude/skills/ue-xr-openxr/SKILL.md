---
name: ue-xr-openxr
description: "Head-mounted XR with OpenXR on 5.7.4/5.8.4: plugin priority, extension plugins, supported devices, per-pin CVars (frame synthesis on both; 5.8 stereo layer priority, PICO profile, immersive packaging). MUST use when building for VR/AR headsets."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, gameplay-programmer, performance-analyst, ux-designer, technical-artist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic comes from the CCGS UE 5.7/5.8 feature-coverage gap list; no third-party text or code was used. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# XR with OpenXR

OpenXR is the Khronos standard Unreal uses for head-mounted devices on Windows and Android. If several XR plugins ship enabled, Epic's priority order is Oculus, OpenXR, Windows Mixed Reality, SteamVR. Engine extension plugins include OpenXRHandTracking, OpenXREyeTracker, XRVisualization, OpenXRMsftHandInteraction, HP Motion Controller, OpenXRViveTracker and XRScribe; vendor features come from vendor plugins. Internally validated: Meta Quest 2/3 (PC and Android). 5.7 added OpenXR frame synthesis / Application SpaceWarp (`xr.OpenXRFrameSynthesis`, needs `r.Velocity.DirectlyRenderOpenXRMotionVectors=1`) and user presence events. 5.8 adds priority-driven stereo layer ordering (`xr.OpenXRProjectionLayerPriority`, `xr.OpenXRSortFaceLockedLayersAboveOtherLayers`), the PICO Controller plugin, experimental Steam Frame support and `bPackageForOpenXRImmersive`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (OpenXR, Supported XR Devices, XR Performance; 5.7 release notes). `UOpenXRHMDSettings`, `FOpenXRHMD` present; `xr.OpenXRFrameSynthesis` registered in `OpenXRHMD.cpp`. The 5.8 stereo-layer CVars and `bPackageForOpenXRImmersive` are NOT present in the 5.7.4 OpenXR plugin. |
| UE 5.8.4 | Documented (same pages; 5.8 release notes). `xr.OpenXRProjectionLayerPriority`, `xr.OpenXRSortFaceLockedLayersAboveOtherLayers` (OpenXRHMD.cpp) and `bPackageForOpenXRImmersive` (OpenXRHMDModule.cpp) present; frame synthesis CVar still present. |

## When to use

- A project targets PC VR, standalone Android headsets or AR head-mounted devices.
- Comfort and frame-rate budgets for XR must be set.
- Stereo layers (UI, video) are used.

## When not to use

Handheld AR on phones (Epic handheld AR docs); general packaging (`ue-build-package`); platform tiers (`ue-platform-targets`).

## Workflow

1. List headsets and runtimes; enable only the XR plugins you ship and record the priority consequence.
2. Enable needed extension plugins (hand tracking, eye tracking) explicitly; vendor-only features come from the vendor plugin and need vendor support.
3. Set the frame-rate target per headset and the comfort rules (no camera acceleration the player did not cause) in the UX spec.
4. If using frame synthesis/SpaceWarp, enable `r.Velocity.DirectlyRenderOpenXRMotionVectors=1` with `xr.OpenXRFrameSynthesis` and test on device.
5. On 5.8 with stereo layers, set layer priorities against `xr.OpenXRProjectionLayerPriority`; to keep pre-5.8 ordering set the face-locked sort CVar as the release notes describe.
6. Never use 5.8-only CVars or settings on a 5.7.4 project; check `project.yaml` first.
7. Profile on the headset (not only PC preview) with the XR performance tools; record frame time per eye/view.

## Verify

- On-device capture meeting the frame-rate target, labelled with pin, headset and runtime.
- Config diff showing XR plugins and CVars with reasons.

## Gotchas

- Several XR plugins enabled means the highest-priority one wins at launch, not the one you tested.
- Frame synthesis needs motion vectors rendered for OpenXR or it produces artifacts.
- 5.8 changed stereo layer ordering; existing projects keep working but new priority values change draw order.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Developing for Head-Mounted Experiences with OpenXR (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/developing-for-headmounted-experiences-with-openxr-in-unreal-engine?application_version=5.8)
- [Developing for Head-Mounted Experiences with OpenXR (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/developing-for-headmounted-experiences-with-openxr-in-unreal-engine?application_version=5.7)
- [Supported XR Devices (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/supported-xr-devices-in-unreal-engine?application_version=5.8)
- [Supported XR Devices (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/supported-xr-devices-in-unreal-engine?application_version=5.7)
- [XR Performance and Profiling (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/xr-performance-and-profiling-in-unreal-engine?application_version=5.8)
- [XR Performance and Profiling (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/xr-performance-and-profiling-in-unreal-engine?application_version=5.7)
- [Unreal Engine 5.8 Release Notes (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8)
- [Unreal Engine 5.7 Release Notes (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7)
- Engine source: `Engine/Plugins/Runtime/OpenXR/Source/OpenXRHMD/Private/OpenXRHMD.cpp` and `OpenXRHMDModule.cpp` (CVar and setting names checked per pin, 2026-11-16).

## Related skills

- `ue-platform-targets`
- `ue-build-package`
- `perf-profile`
- `ue-umg-commonui`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a project builds for VR or AR head-mounted devices through OpenXR. Do NOT use it for: Handheld AR on phones (Epic handheld AR docs); general packaging (`ue-build-package`); platform tiers (`ue-platform-targets`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. List headsets and runtimes; enable only the XR plugins you ship and record the priority consequence.
3. Enable needed extension plugins (hand tracking, eye tracking) explicitly; vendor-only features come from the vendor plugin and need vendor support.
4. Set the frame-rate target per headset and the comfort rules (no camera acceleration the player did not cause) in the UX spec.
5. If using frame synthesis/SpaceWarp, enable `r.Velocity.DirectlyRenderOpenXRMotionVectors=1` with `xr.OpenXRFrameSynthesis` and test on device.
6. On 5.8 with stereo layers, set layer priorities against `xr.OpenXRProjectionLayerPriority`; to keep pre-5.8 ordering set the face-locked sort CVar as ...
7. Never use 5.8-only CVars or settings on a 5.7.4 project; check `project.yaml` first.
8. Profile on the headset (not only PC preview) with the XR performance tools; record frame time per eye/view.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use 5.8-only XR CVars or settings on a 5.7.4 project; NEVER accept XR performance measured only in PC preview.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: on-device `stat unit` captures labelled with pin, headset and runtime, and the XR plugin and CVar config diff.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Only shipped XR plugins are enabled
- [ ] Frame synthesis has motion vectors enabled
- [ ] Stereo layer priorities are set on 5.8
- [ ] On-device capture meeting the frame-rate target, labelled with pin, headset and runtime.
- [ ] Config diff showing XR plugins and CVars with reasons.
- [ ] Several XR plugins enabled means the highest-priority one wins at launch, not the one you tested.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (OpenXR, Supported XR Devices, XR Performance; 5.7 release notes). `UOpenXRHMDSettings`, `FOpenXRHMD` present; `xr.OpenXRFrameSynthesis` registered in `OpenXRHMD.cpp`. The 5.8 stereo-layer CVars and `bPackageForOpenXRImmersive` are NOT present in the 5.7.4 OpenXR plugin. |
| 5.8.4 | Documented (same pages; 5.8 release notes). `xr.OpenXRProjectionLayerPriority`, `xr.OpenXRSortFaceLockedLayersAboveOtherLayers` (OpenXRHMD.cpp) and `bPackageForOpenXRImmersive` (OpenXRHMDModule.cpp) present; frame synthesis CVar still present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written only from the Epic pages below and identifier checks in the installed 5.7.4 and 5.8.4 trees; no third-party text or code.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/developing-for-headmounted-experiences-with-openxr-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/developing-for-headmounted-experiences-with-openxr-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/supported-xr-devices-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/supported-xr-devices-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/xr-performance-and-profiling-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/xr-performance-and-profiling-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
<!-- skill-contract:end -->
