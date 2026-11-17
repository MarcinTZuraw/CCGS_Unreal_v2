---
name: plugin-lgui-events-navigation
description: "Use when LGUI widgets must respond to mouse, touch, VR pointers or gamepad: LGUIEventSystem pointer events, raycasters, UISelectableComponent navigation targets and transitions, and accessibility of focus."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, ux-designer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin LGUI (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [LGUI]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [ui/ux]
  content_kinds: [blueprint]
  engine_574: "plugin installed (3.4.24); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (3.4.25); workflow NOT ASSESSED until run"
  trigger_keywords: ["LGUI events", "LGUIEventSystem", "UISelectableComponent", "gamepad navigation", "raycaster", "pointer events"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `LGUI`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# LGUI: event system, raycasters, selectables and gamepad navigation

LGUI routes input through its own event system and raycasters. Navigation for gamepad and VR needs explicit selectable links and visible focus.

## What the plugin contains (read-only analysis)

- `ULGUIEventSystem`: `ExecuteEvent_OnPointerClick`/`Enter`/`Exit`/`Down`/`Drag`..., `ActivateNavigationInput`, `ClearEvent`; `UUISelectableComponent` (`GetNavigationLeft`/`Right`/`Up`/`Down`, explicit targets, highlighted/disabled colours and sprites); `UUISelectableTransitionComponent`.
- Modules `LGUI`, `LGUIEditor`, `LGUIComponentVisualizer`, `LGUIK2Nodes`, `LTween` (runtime on Win64, Mac, Linux, iOS, Android). LGUI is a separate UI system from UMG with its own canvas, batching and event system.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | LGUI 3.4.24 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | LGUI 3.4.25 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/LGUI3DUI1e96f9daaf2aV8/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Menus or world panels in LGUI need controller or VR input.

## When not to use

UMG CommonUI input (`ue-ui-commonui-actions`), LGUI layout (`plugin-lgui-canvas-3d-ui`).

## Workflow

1. Place the needed raycasters (screen, world, VR) and set their priorities.
2. Link selectables explicitly where automatic navigation picks wrong neighbours.
3. Make focus visible with highlighted states that pass contrast checks.
4. Test mouse, gamepad and VR pointer on each screen.
5. Log events in a debug build to catch double handling.

## Verify

- Input test matrix per screen and focus screenshots.

## Gotchas found in the plugin

- Two raycasters can both handle one click.
- Disabled selectables still block raycasts unless configured.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7/` (read-only; never copied into the project)

## Related skills

- `ue-ui-commonui-actions`
- `ue-ui-accessibility-hud`
- `plugin-lgui-canvas-3d-ui`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when LGUI widgets handle input. Do NOT use it for: UMG CommonUI input (`ue-ui-commonui-actions`), LGUI layout (`plugin-lgui-canvas-3d-ui`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Place the needed raycasters (screen, world, VR) and set their priorities.
3. Link selectables explicitly where automatic navigation picks wrong neighbours.
4. Make focus visible with highlighted states that pass contrast checks.
5. Test mouse, gamepad and VR pointer on each screen.
6. Log events in a debug build to catch double handling.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); LGUI is installed for both pins (3.4.24 on 5.7.4, 3.4.25 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship screens without gamepad navigation if gamepad is supported.
- NEVER rely on colour alone for focus.
- NEVER leave overlapping raycasters unprioritised.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: input test matrix on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Raycasters
- [ ] Explicit navigation
- [ ] Visible focus
- [ ] Input matrix
- [ ] Event log

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | LGUI 3.4.24 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LGUI3DUI740fa10bd9f6V7/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | LGUI 3.4.25 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/LGUI3DUI1e96f9daaf2aV8/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: same API as 5.8 copy.
- 5.8.4: same API as 5.7 copy.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) LGUI tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
