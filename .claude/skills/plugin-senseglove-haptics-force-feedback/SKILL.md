---
name: plugin-senseglove-haptics-force-feedback
description: "Use when SenseGlove haptics are designed: QueueCommand_ForceFeedbackLevel(s), vibro levels, custom waveforms (SendCustomWaveform, SGCustomWaveformKismetLibrary), wrist squeeze, flexion locks with feature checks, StopAllHaptics and comfort limits."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, sound-designer, ux-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin SenseGlove (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [SenseGlove]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, audio]
  content_kinds: [blueprint]
  engine_574: "plugin installed (2.8.1); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.9.2); workflow NOT ASSESSED until run"
  trigger_keywords: ["SenseGlove", "force feedback", "vibration", "custom waveform", "wrist squeeze", "flexion lock"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `SenseGlove`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/TheSense4bae88a75ae8V9`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# SenseGlove: force feedback, vibration, custom waveforms and safety limits

Force feedback and vibration sell grabbing and touch, but they act on users' hands. Levels need limits, features must be checked per glove, and everything stops on pause.

## What the plugin contains (read-only analysis)

- `SGHandLayerKismetLibrary`: `QueueCommand_ForceFeedbackLevel(s)`, `QueueCommand_VibroLevels`, `QueueCommand_WristSqueeze`, `QueueCommand_FlexionLock`/`ClearFlexionLock`, `SendHaptics`, `SendCustomWaveform`, `StopAllHaptics`, `SupportsCustomWaveform`, `SupportsWristSqueeze`, `SupportsFlexionLocks`.
- `SGCustomWaveformKismetLibrary` (amplitude, attack/decay, frequency); `SGHapticGloveKismetLibrary` (`QueueForceFeedbackLevel`, `StopHaptics`).
- Many runtime modules (`SenseGloveCore`, `SenseGloveConnect`, `SenseGloveBackend`, `SenseGloveTracking`, Kismet wrappers) for Win64, Linux, Android; depends on OpenXR and AndroidPermission. Hardware: SenseGlove Nova / Nova 2 haptic gloves.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | SenseGlove 2.8.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/TheSense4bae88a75ae8V9/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | SenseGlove 2.9.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/TheSensef503668baaecV10/`. Public header list identical by name to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Grabbing, touching or impacts need haptics on SenseGlove.

## When not to use

setup (`plugin-senseglove-setup-calibration`), controller rumble (engine force feedback).

## Workflow

1. Check feature support per glove before using waveforms, squeeze or flexion locks.
2. Map materials/objects to force and vibration levels in a data table with maximums.
3. Clear flexion locks and stop haptics on release, pause and level exit.
4. Offer a haptic intensity setting.
5. Test long sessions for comfort.

## Verify

- Haptic table with limits and a pause/exit stop test.

## Gotchas found in the plugin

- Stuck flexion locks hold fingers.
- Strong continuous vibration is uncomfortable.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/TheSense4bae88a75ae8V9/` (read-only; never copied into the project)

## Related skills

- `plugin-senseglove-setup-calibration`
- `ue-xr-openxr`
- `ue-ui-accessibility-hud`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when SenseGlove haptics are designed. Do NOT use it for: setup (`plugin-senseglove-setup-calibration`), controller rumble (engine force feedback).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Check feature support per glove before using waveforms, squeeze or flexion locks.
3. Map materials/objects to force and vibration levels in a data table with maximums.
4. Clear flexion locks and stop haptics on release, pause and level exit.
5. Offer a haptic intensity setting.
6. Test long sessions for comfort.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); SenseGlove is installed for both pins (2.8.1 on 5.7.4, 2.9.2 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER leave flexion locks or haptics running after release or pause.
- NEVER exceed the defined maximums.
- NEVER use unsupported features without checks.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: haptic table and stop test on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Feature checks
- [ ] Level table
- [ ] Stop on release/pause
- [ ] Intensity option
- [ ] Comfort test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | SenseGlove 2.8.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/TheSense4bae88a75ae8V9/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | SenseGlove 2.9.2 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/TheSensef503668baaecV10/`. Public header list identical by name to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: same API as 5.8 copy.
- 5.8.4: same API as 5.7 copy.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) SenseGlove tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
