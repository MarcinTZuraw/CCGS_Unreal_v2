---
name: plugin-easyultrawide-camera-fov
description: "Support 21:9/32:9 and 4:3 screens with EasyUltrawide: camera modifier converting FOV to Hor+ from TargetAspectRatio, FOV override/clamp, MaximumAspectRatio pillarbox, monitor info library. Use when FOV and aspect handling are set up or tested."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, ux-designer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin EasyUltrawide (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [EasyUltrawide]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [gameplay-programmer, ux-designer, qa]
  content_kinds: [cpp, config]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["ultrawide", "Hor+", "FOV", "aspect ratio", "pillarbox", "UEasyUltrawideCameraModifier"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `EasyUltrawide`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/EasyUltrawide`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# EasyUltrawide: Hor+ field of view, letterbox and pillarbox for ultrawide and narrow screens

Unreal keeps the horizontal FOV fixed by default, so ultrawide players see less vertically and 4:3 players get stretched views. EasyUltrawide adds a camera modifier that recomputes the FOV as Hor+ relative to the aspect ratio the game was designed for, letterboxes narrower screens and pillarboxes beyond a maximum. Settings live in Project Settings, so the work is mostly choosing numbers and testing resolutions.

## What the plugin contains (read-only analysis)

- `Source/EasyUltrawide/Private/EasyUltrawideSettings.h` (`UEasyUltrawideSettings : UDeveloperSettings`, config): `bEnableCameraModifier` (true), `bOverrideDesiredFOV` + `DesiredFOV` (5-170), `bClampDesiredFOV` + `ClampDesiredFOVRangeMin/Max`, `TargetAspectRatio` (1.3333-3.6666, "typically 16:9"), `bLimitAspectRatio` + `MaximumAspectRatio` (1.7777-3.6666, pillarbox above).
- `Private/EasyUltrawideCameraModifier.cpp`: FOV override or clamp first, then `HorizontalFOVToHorizontalPlus(FOV, TargetAspectRatio, AspectRatio)`, `bConstrainAspectRatio = true`; display method Default / LetterBox / PillarBox from `GetRecommendedDisplayMethod`; logs "EasyUltrawide::ModifyCamera Resolution [...] OrygFOV [...] Corrected...".
- `Public/EasyUltrawidePlayerCameraManager.h` (`AEasyUltrawidePlayerCameraManager`) and `UEasyUltrawideCameraModifier` (`ActivateModifier`, `DeactivateModifier`).
- `Public/EasyUltrawideBlueprintLibrary.h`: `GetMonitorsInfo`, `GetPrimaryMonitorInfo` (native size, max resolution, work area, DPI, primary flag).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `EasyUltrawide` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Mac, Linux. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- The game must look correct on 16:9, 21:9, 32:9 and 4:3/16:10.
- Players report fish-eye or cropped views on wide screens.

## When not to use

UI safe zones and HUD anchoring (`ue-umg-specialist` topics), camera feel tuning in general.

## Workflow

1. Decide the design aspect (`TargetAspectRatio`, usually 1.7777) and the widest supported aspect (`MaximumAspectRatio`, for example 2.37 for 21:9 or 3.5556 for 32:9); write both into the UX spec.
2. Use `AEasyUltrawidePlayerCameraManager` as the player camera manager class (or add the modifier to an own manager) and keep `bEnableCameraModifier` on.
3. Pick FOV policy: per-camera FOVs with optional clamp (`bClampDesiredFOV`) or one global `DesiredFOV`; keep the player-facing FOV slider feeding the camera, not the plugin setting.
4. Check gameplay fairness: Hor+ shows more to the sides on ultrawide; for competitive modes cap with `bLimitAspectRatio`.
5. Test a resolution matrix in windowed mode: 1920x1080, 2560x1080, 3440x1440, 5120x1440, 1024x768, 1920x1200; capture a screenshot of the same scene for each.
6. Turn off or reduce the per-frame "ModifyCamera" log in builds where log volume matters.

## Verify

- Screenshot matrix shows the same vertical framing on all aspects up to the maximum, letterbox below the target and pillarbox above the maximum.
- Log lines show the corrected FOV values per resolution.

## Gotchas found in the plugin

- The plugin setting `DesiredFOV` overrides every camera when enabled, including cutscene cameras.
- Min greater than max in the clamp trips an ensure.
- The modifier logs every camera update at Log level.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Blueprint Function Libraries (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprint-function-libraries-in-unreal-engine?application_version=5.7)
- [Blueprint Function Libraries (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprint-function-libraries-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/EasyUltrawide/` (read-only; never copied into the project)

## Related skills

- `plugin-widgetmanager-layered-hud`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when field of view and aspect ratio handling for ultrawide or narrow screens is set up with EasyUltrawide. Do NOT use it for: UI safe zones and HUD anchoring (`ue-umg-specialist` topics), camera feel tuning in general.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write TargetAspectRatio and MaximumAspectRatio into the UX spec.
3. Install the camera manager or modifier and keep it enabled.
4. Choose the FOV policy and route the player FOV slider to the camera.
5. Decide the competitive aspect cap.
6. Capture the resolution matrix screenshots and compare with the spec.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship without testing at least one 21:9, one 32:9 and one 4:3 resolution.
- NEVER enable the global FOV override when cinematics rely on authored FOVs.
- NEVER promise "no stretching" without screenshots from the matrix.
- NEVER ship a product build with this `licencja_nieznana` plugin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the UX spec values, the screenshot matrix (six resolutions), and the log lines with corrected FOV per resolution.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Target and maximum aspect written in the spec
- [ ] Camera manager or modifier active
- [ ] FOV slider feeds the camera
- [ ] Competitive cap decided
- [ ] Resolution matrix captured

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `EasyUltrawide` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Mac, Linux. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `bConstrainAspectRatio` is forced on, so project-level aspect settings on cameras are overridden.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) EasyUltrawide tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Blueprint Function Libraries (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprint-function-libraries-in-unreal-engine?application_version=5.7)
- [Blueprint Function Libraries (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprint-function-libraries-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
