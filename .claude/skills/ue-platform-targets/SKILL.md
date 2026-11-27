---
name: ue-platform-targets
description: "Target-platform setup for 5.7.4/5.8.4: device profiles and memory buckets, AutoSDK and UE_SDKS_ROOT, platform guides per pin, 5.8 Windows ARM64/ARM64EC game targets. MUST use when a new target platform or device tier is added."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [devops-engineer, release-manager, performance-analyst, engine-programmer, technical-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic comes from the CCGS UE 5.7/5.8 feature-coverage gap list; no third-party text or code was used. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Platform targets and device profiles

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Platform scaling is configured with device profiles: Epic recommends a project `Config/DefaultDeviceProfiles.ini` overriding the engine `BaseDeviceProfiles.ini`, with iOS and Android selecting profiles through selector plugins (default iOSDeviceProfileSelector / AndroidDeviceProfileSelector) and memory buckets (for example `DefaultMemoryBucket_MinGB`) for memory-based options. SDKs can be distributed with AutoSDK: UnrealBuildTool selects its preferred SDK version per platform, developers sync a separate AutoSDK tree and set `UE_SDKS_ROOT`. 5.8 adds experimental Windows ARM64 game targets: native ARM64 or ARM64EC (interoperates with x64 DLLs), single or combined builds via `RunUAT BuildCookRun -clientarchitecture=...`; the editor itself does not run on ARM64.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented: Sharing and Releasing Projects (lists iOS/tvOS guides), Device Profiles, AutoSDK. `UDeviceProfile`, `UDeviceProfileManager` present. Windows ARM64 page does not exist for 5.7. |
| UE 5.8.4 | Documented: same pages plus Windows ARM64 Support (Experimental, 5.8 page) and the C++ cooking development reference listed on the Sharing page. 5.8 release notes add experimental iOS Shader Model 6 (A15+). |

## When to use

- Adding a platform (Android, iOS, Windows ARM64, console) or a device tier.
- Setting texture pools, resolution or feature levels per device class.
- Setting up build machines with platform SDKs.

## When not to use

Packaging mechanics and cook logs (`ue-build-package`); XR headsets (`ue-xr-openxr`); store submission (`wf-steam-publish`, `release-checklist`).

## Workflow

1. List target platforms and device tiers with minimum hardware in the technical design; mark experimental targets (Windows ARM64, iOS SM6 on 5.8) as needing sign-off.
2. Create or edit `Config/DefaultDeviceProfiles.ini` in the project; never edit engine `BaseDeviceProfiles.ini`.
3. Map tiers to scalability values and memory buckets; document each override with the reason.
4. For SDKs use AutoSDK on build machines: separate repository, `UE_SDKS_ROOT` set per machine, version matching UBT preference for the pin.
5. On 5.8 Windows ARM64: install the VS2022 ARM64 build tools, choose ARM64 (dedicated builds) or ARM64EC (x64-only middleware), and build with `-clientarchitecture`; combined builds need the command line.
6. Package and launch on real hardware per tier; capture frame time and memory.
7. Record per-platform results and open issues in the release checklist.

## Verify

- Packaged build launched on each tier with `stat unit` and memory captures, labelled with pin and device.
- `DefaultDeviceProfiles.ini` diff reviewed with reasons per override.

## Gotchas

- ARM64 support is for game targets only; the editor cannot be used on ARM64 (Epic).
- Combined arm64+x64 builds double executables and need the bootstrapper.
- Do not point AutoSDK at Epic's template folder; it is only a layout example (Epic).

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Sharing and Releasing Projects (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sharing-and-releasing-projects-for-unreal-engine?application_version=5.8)
- [Sharing and Releasing Projects (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/sharing-and-releasing-projects-for-unreal-engine?application_version=5.7)
- [Setting Device Profiles (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-device-profiles-in-unreal-engine?application_version=5.8)
- [Setting Device Profiles (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-device-profiles-in-unreal-engine?application_version=5.7)
- [AutoSDK Reference (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-autosdk-system-in-unreal-engine?application_version=5.8)
- [AutoSDK Reference (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-autosdk-system-in-unreal-engine?application_version=5.7)
- [Windows ARM64 Support (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/windows-arm64-support-in-unreal-engine-5-8?application_version=5.8)
- [Unreal Engine 5.8 Release Notes (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8)

## Related skills

- `ue-build-package`
- `ue-build-package`
- `ue-xr-openxr`
- `perf-profile`
- `release-checklist`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a target platform, device tier or SDK setup is added or changed. Do NOT use it for: Packaging mechanics and cook logs (`ue-build-package`); XR headsets (`ue-xr-openxr`); store submission (`wf-steam-publish`, `release-checklist`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. List target platforms and device tiers with minimum hardware in the technical design; mark experimental targets (Windows ARM64, iOS SM6 on 5.8) as ...
3. Create or edit `Config/DefaultDeviceProfiles.ini` in the project; never edit engine `BaseDeviceProfiles.ini`.
4. Map tiers to scalability values and memory buckets; document each override with the reason.
5. For SDKs use AutoSDK on build machines: separate repository, `UE_SDKS_ROOT` set per machine, version matching UBT preference for the pin.
6. On 5.8 Windows ARM64: install the VS2022 ARM64 build tools, choose ARM64 (dedicated builds) or ARM64EC (x64-only middleware), and build with ...
7. Package and launch on real hardware per tier; capture frame time and memory.
8. Record per-platform results and open issues in the release checklist.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER edit engine BaseDeviceProfiles.ini; NEVER ship an experimental target (Windows ARM64, iOS SM6) without sign-off.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: packaged builds launched on each tier with `stat unit` and memory captures, and the reviewed DefaultDeviceProfiles.ini diff.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every device-profile override has a reason
- [ ] AutoSDK lives outside the game repository
- [ ] ARM64 vs ARM64EC choice is recorded
- [ ] Packaged build launched on each tier with `stat unit` and memory captures, labelled with pin and device.
- [ ] `DefaultDeviceProfiles.ini` diff reviewed with reasons per override.
- [ ] ARM64 support is for game targets only; the editor cannot be used on ARM64 (Epic).

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented: Sharing and Releasing Projects (lists iOS/tvOS guides), Device Profiles, AutoSDK. `UDeviceProfile`, `UDeviceProfileManager` present. Windows ARM64 page does not exist for 5.7. |
| 5.8.4 | Documented: same pages plus Windows ARM64 Support (Experimental, 5.8 page) and the C++ cooking development reference listed on the Sharing page. 5.8 release notes add experimental iOS Shader Model 6 (A15+). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written only from the Epic pages below and identifier checks in the installed 5.7.4 and 5.8.4 trees; no third-party text or code.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sharing-and-releasing-projects-for-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/sharing-and-releasing-projects-for-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-device-profiles-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-device-profiles-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-autosdk-system-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-autosdk-system-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/windows-arm64-support-in-unreal-engine-5-8?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
<!-- skill-contract:end -->
