---
name: plugin-buffsystem-ui-widgets
description: "How the BuffSystem plugin feeds a buff bar: UW_BuffWidgetBoxBase binds to UAC_BuffSystem delegates and creates one UW_BuffWidgetBase per effect. Use when a status-icon bar, enemy debuff row or tooltip is built or debugged on top of this plugin."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, ue-umg-specialist, ux-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin BuffSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [BuffSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [ui-programmer, ux-designer]
  content_kinds: [widget, blueprint, texture]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["buff bar", "status icons", "UW_BuffWidgetBase", "UW_BuffWidgetBoxBase", "debuff HUD"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `BuffSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/BuffSystem`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# BuffSystem: buff bar and status icon widgets (UW_BuffWidgetBase / UW_BuffWidgetBoxBase)

The plugin ships two widget base classes. The box finds the buff component on a target pawn, listens to its four delegates and creates one icon widget per effect using the row's `BuffWidgetClass`. A UX lead needs to know what data each icon receives and the one-sided binding of duration events, because an enemy health bar built the obvious way will never show remaining time.

## What the plugin contains (read-only analysis)

- `Source/BuffSystem/Public/W_BuffWidgetBoxBase.h`: `TargetPlayerRef` (APawn), native events `GetRootRef()` (return the panel that holds icons) and `SetBuffWidgetSlot(UPanelSlot*)` (style each new slot); handlers `Bind_OnBuffCreated`, `Bind_OnBuffRemoved`, `Bind_OnBuffStackNumberChanged`, `Bind_OnBuffDurationChanged`.
- `Private/W_BuffWidgetBoxBase.cpp`: when `TargetPlayerRef` is empty it uses `GetOwningPlayerPawn()`; the duration delegate is bound only when the target is the owning player's own pawn.
- `Source/BuffSystem/Public/W_BuffWidgetBase.h`: `InitData(FS_Buff_Information)`, `OnDurationChanged(float)`, `OnStackNumberChanged(int32)`; fields `BuffBaseInfo`, `StackNumber`.
- Example widgets (names only): `W_ExampleMain`, `W_OtherHP` in `Content/Example`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `BuffSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A HUD buff bar, party-member status row or enemy nameplate debuff row is built with this plugin.
- Icons appear but timers or stack numbers do not update.

## When not to use

Generic HUD layering (`plugin-widgetmanager-layered-hud`) or CommonUI menus (`ue-umg-commonui`).

## Workflow

1. Create a Widget Blueprint derived from `UW_BuffWidgetBoxBase`; implement `GetRootRef` to return a Horizontal/Wrap Box and `SetBuffWidgetSlot` to set padding and alignment.
2. Create icon widgets from `UW_BuffWidgetBase`; draw `BuffBaseInfo.Icon`, tint by `FeedbackType`, and show `StackNumber` only when above 1.
3. Set the row's `BuffWidgetClass` in the DataTable; rows without it create no icon.
4. For another pawn (enemy, party member) set `TargetPlayerRef` before construction ends; expect no duration events for that pawn and design the icon without a countdown or add an own replicated value.
5. Keep the countdown readable: round to one decimal under 10 s, whole seconds above; test at 1080p and 4K with UI scale.
6. Check removal: `Bind_OnBuffRemoved` receives `E_Buff_RemoveType` (EndOfTime, Replaced, ForceDelete) - use it for different exit animations.

## Verify

- Screenshot or video of the bar during the three-effect test, at two resolutions.
- Widget Reflector check that removed icons are gone (no hidden leftover widgets).

## Gotchas found in the plugin

- Duration events are bound only for the owning player's pawn; enemy/party bars get no countdown.
- A row without `BuffWidgetClass` silently creates no icon.
- The box looks the component up once at construction; a respawned pawn needs the box rebuilt or `TargetPlayerRef` reset.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/BuffSystem/` (read-only; never copied into the project)

## Related skills

- `plugin-buffsystem-component-integration`
- `plugin-buffsystem-buff-table-design`
- `ue-umg-commonui`
- `ux-review`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a buff bar, status-icon row or buff tooltip is built or debugged on top of the BuffSystem plugin widgets. Do NOT use it for: Generic HUD layering (`plugin-widgetmanager-layered-hud`) or CommonUI menus (`ue-umg-commonui`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. List the bars to build (own HUD, party, enemy) and the data each must show (icon, stacks, countdown, tooltip).
3. Derive the box from `UW_BuffWidgetBoxBase`, implement `GetRootRef` and `SetBuffWidgetSlot`, and the icon from `UW_BuffWidgetBase` with `InitData`, `OnDurationChanged`, `OnStackNumberChanged`.
4. Assign `BuffWidgetClass` in every DataTable row that must show an icon.
5. For non-owned pawns set `TargetPlayerRef` and document that countdown events are not bound there.
6. Capture the bar in PIE with at least three effects, one stacked, one expiring and one replaced.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER poll the component every frame from the widget; use the four delegates.
- NEVER show a countdown on non-owned pawns without an own replicated duration source.
- NEVER ship the plugin's example widgets or icons; draw our own icons (`wlasny_PP`).
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: captures (screenshots or video) of each bar at two resolutions during the three-effect test on 5.7.4, and a Widget Reflector capture after removal.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Icons tint by FeedbackType and show stacks only above 1
- [ ] Countdown format is readable at 1080p and 4K
- [ ] Exit animation differs per E_Buff_RemoveType
- [ ] Respawn rebinds the box to the new pawn
- [ ] Enemy/party bars do not promise a countdown they cannot get

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `BuffSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 only. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `UW_BuffWidgetBoxBase` binds in its construction path; a pawn possessed later than widget creation is missed.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) BuffSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
