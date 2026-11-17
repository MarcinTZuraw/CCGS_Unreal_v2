---
name: plugin-widgetmanager-layered-hud
description: "Organise HUD and menus with WidgetManagerService: AWidgetManagerServiceHUD creates UBaseWidget classes, layer = viewport Z-order, one active widget per layer, exact-class lookup, Hidden vs SelfHitTestInvisible. Use when screens are switched by layer."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, ue-umg-specialist, ux-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin WidgetManagerService (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [WidgetManagerService]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [ui-programmer, ux-designer]
  content_kinds: [cpp, blueprint, widget]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["widget manager", "HUD layers", "UBaseWidget", "ActivateWidgetByClass", "menu stack", "AWidgetManagerServiceHUD"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `WidgetManagerService`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/WidgetManagerService`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# WidgetManagerService: one-active-widget-per-layer HUD and menu switching

The plugin is a small screen manager: the HUD creates every listed widget at start, adds it to the viewport with its layer as Z-order and hides it; the game-instance subsystem then shows exactly one widget per layer. It is a quick way to structure HUD, pause menu and pop-ups for a prototype. It does not handle input mode, focus, back-stack or gamepad navigation, which a shipped UI needs.

## What the plugin contains (read-only analysis)

- `Source/WidgetManagerService/Public/WidgetManagerServiceHUD.h` (`AWidgetManagerServiceHUD : AHUD`): `WidgetClasses`, `CreatedWidgets`, `InitialWidgetClass`, `bUseEditorInitialWidget` + `EditorInitialWidgetClass`, `AutoInitializer`; `InitializeWidgets`, `SetInitialWidget`; widgets are added with `AddToViewport(Layer)` and set Hidden.
- `Public/BaseWidget.h` (`UBaseWidget : UUserWidget`): `Layer`, `bIsActive`, `SetLayer`, `SetActive`, events `OnShow`, `OnHide`.
- `Private/WidgetManagerGameSubsystem.cpp` (`UGameInstanceSubsystem`): `RegisterWidget(widget, layer)`, `ActivateWidget` hides the current widget of the same layer (`Hidden`) and shows the new one as `SelfHitTestInvisible`; `ActivateWidgetByClass` / `DisableWidgetByClass` / `GetWidgetByClass` compare `GetClass() == Class` exactly (child classes do not match) and stop at the first hit.
- Allow list Win64, Mac, Linux.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `WidgetManagerService` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Mac, Linux. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A prototype needs HUD, pause menu and pop-ups switched cleanly.
- Two screens fight for the same space or input.

## When not to use

CommonUI activatable stacks and gamepad focus (`ue-commonui-setup` if present, or the UMG specialist skills), HUD art and layout (`ue-umg-specialist` agent).

## Workflow

1. Write the layer table: layer number (also the viewport Z-order), purpose (0 HUD, 10 menus, 20 pop-ups, 30 system), and which screens live on each layer.
2. Derive every managed screen from `UBaseWidget`, set its `Layer`, and list its class in the HUD `WidgetClasses`; set `InitialWidgetClass` (and an editor-only initial widget when testing).
3. Switch screens only through `ActivateWidgetByClass`; remember the match is exact, so pass the concrete Blueprint class, not a parent.
4. Handle input and focus yourself in `OnShow`/`OnHide`: set input mode (Game, UI, GameAndUI), show the cursor, set keyboard/gamepad focus to the first button.
5. Add a back-stack in own code if menus nest (the plugin keeps only one active widget per layer and no history).
6. Test: open and close every screen with keyboard, mouse and gamepad; confirm hidden screens do not receive clicks.

## Verify

- Screen-flow test log: every transition shows exactly one active widget per layer.
- Gamepad-only pass reaches every button of every menu.

## Gotchas found in the plugin

- Exact class match: a child Blueprint class is not found by its parent class.
- Hidden widgets still exist and tick; heavy hidden screens cost CPU.
- Active widgets are SelfHitTestInvisible, so only their children take clicks - a full-screen click catcher needs its own visible border.
- No input mode or focus handling is done for you.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Enhanced Input (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.7)
- [Enhanced Input (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/WidgetManagerService/` (read-only; never copied into the project)

## Related skills

- `plugin-buffsystem-ui-widgets`
- `plugin-gamepadcoop-local-multiplayer`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when HUD screens and menus are organised and switched with WidgetManagerService. Do NOT use it for: CommonUI activatable stacks and gamepad focus (`ue-commonui-setup` if present, or the UMG specialist skills), HUD art and layout (`ue-umg-specialist` agent).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the layer table with Z-order and screen lists.
3. Register every screen class with its layer in the HUD.
4. Switch only via ActivateWidgetByClass with concrete classes.
5. Set input mode and focus in OnShow/OnHide.
6. Test each screen with keyboard, mouse and gamepad and record results.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER rely on the plugin for input mode or focus; set them in OnShow/OnHide.
- NEVER put two screens that must be visible together on the same layer.
- NEVER pass a parent class to ActivateWidgetByClass expecting a child to open.
- NEVER ship a product build with this `licencja_nieznana` plugin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the layer table, a screen-flow test log or capture covering every transition, and the gamepad-only navigation result.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Layer table matches Z-order
- [ ] All screens registered with layers
- [ ] Input mode and focus set per screen
- [ ] Back-stack handled where menus nest
- [ ] Gamepad-only pass completed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `WidgetManagerService` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64, Mac, Linux. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the subsystem lives in the game instance while widgets belong to the HUD of the current world; after level travel re-register or the subsystem holds stale pointers.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) WidgetManagerService tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Enhanced Input (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.7)
- [Enhanced Input (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
