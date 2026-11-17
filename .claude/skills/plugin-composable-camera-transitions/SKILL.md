---
name: plugin-composable-camera-transitions
description: "Use when ComposableCameraSystem cameras blend or react (5.7 only): transition classes (GetPercentage, OnEvaluate), modifiers (ApplyModifier), patches (ExpireCameraPatch, GetPatchAlpha), actions (CanExecute, ExpireAction), cutscene handoff."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, ux-designer, accessibility-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin ComposableCameraSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [ComposableCameraSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, ui/ux]
  content_kinds: [blueprint]
  engine_574: "plugin installed (0.1); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["Composable camera", "camera transition", "camera modifier", "camera patch", "camera action", "cutscene"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `ComposableCameraSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Composab93d661e30800V2`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# ComposableCameraSystem: transitions, modifiers, patches, actions and cutscene handoff

Transitions, modifiers and patches change the camera over time. They need lifetimes, and shakes or fast moves need comfort settings.

## What the plugin contains (read-only analysis)

- `ComposableCameraTransitionBase` (`GetPercentage`, `GetRemainingTime`, `OnEvaluate`, `IsFinished`), `ComposableCameraModifierBase::ApplyModifier`, `ComposableCameraActionBase` (`CanExecute`, `OnExecute`, `ExpireAction`), `ComposableCameraBlueprintLibrary` (`ExpireCameraPatch`, `GetPatchAlpha`, `IsPatchActive`), `AsyncPlayCutsceneSequence::StopCutsceneSequence`.
- Experimental 0.1; modules runtime/editor/uncooked (Win64, Android, Linux, LinuxArm64); depends on EngineCameras, EnhancedInput, ActorSequence. Installed for 5.7 only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | ComposableCameraSystem (experimental) 0.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Composab93d661e30800V2/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: ComposableCameraSystem (experimental) is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- Camera blends, shakes or cutscene handoffs are needed.

## When not to use

node setup (`plugin-composable-camera-nodes`), cinematic cameras (`ue-cine-camera-rigs`).

## Workflow

1. Give every transition and patch an explicit duration and expiry.
2. Use modifiers for shake and offsets with an intensity setting players can lower.
3. Hand off to cutscenes through the async cutscene action and restore the context after.
4. Test interrupting transitions mid-way.
5. Offer reduced camera motion.

## Verify

- Interrupt test log and a comfort-setting capture.

## Gotchas found in the plugin

- Patches without expiry stay forever.
- Cutscene stop without restore leaves the wrong camera.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Composab93d661e30800V2/` (read-only; never copied into the project)

## Related skills

- `plugin-composable-camera-nodes`
- `ue-ui-accessibility-hud`
- `ue-cine-camera-rigs`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when camera transitions or modifiers are used. Do NOT use it for: node setup (`plugin-composable-camera-nodes`), cinematic cameras (`ue-cine-camera-rigs`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Give every transition and patch an explicit duration and expiry.
3. Use modifiers for shake and offsets with an intensity setting players can lower.
4. Hand off to cutscenes through the async cutscene action and restore the context after.
5. Test interrupting transitions mid-way.
6. Offer reduced camera motion.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); ComposableCameraSystem (experimental) is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship shakes without an intensity option.
- NEVER leave patches without expiry.
- NEVER use on 5.8.4 (not installed).
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: test log on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Durations
- [ ] Comfort option
- [ ] Cutscene restore
- [ ] Interrupt test
- [ ] Reduced motion

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | ComposableCameraSystem (experimental) 0.1 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/Composab93d661e30800V2/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: ComposableCameraSystem (experimental) is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: installed for 5.7 only.
- 5.8.4: not installed for 5.8.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) ComposableCameraSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
