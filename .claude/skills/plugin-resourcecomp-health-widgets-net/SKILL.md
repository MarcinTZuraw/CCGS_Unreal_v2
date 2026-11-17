---
name: plugin-resourcecomp-health-widgets-net
description: "UHealthResourceWithUI on-screen and overhead health bars: visibility modes, widget component settings, possession changes and the Server/Multicast/Client RPCs behind them. Use when health bars or nameplates are built or fail in multiplayer."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, network-programmer, ux-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin ResourceCompPlugin (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [ResourceCompPlugin]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [ui-programmer, network-programmer, ux-designer]
  content_kinds: [widget, cpp, material]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["health bar", "overhead widget", "nameplate", "UHealthResourceWithUI", "world space widget"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `ResourceCompPlugin`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/ResourceCompPlugin`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# ResourceCompPlugin: on-screen and overhead health bars with UHealthResourceWithUI

`UHealthResourceWithUI` extends the health resource with two widgets: an on-screen bar for the owning player and an overhead world/screen-space bar for others. It tracks possession changes and uses RPCs to sync visibility settings. UX and network leads need the visibility matrix and the possession hooks to avoid bars that show on the wrong player.

## What the plugin contains (read-only analysis)

- `Source/ResourceCompPlugin/Public/Components/Health/HealthResourceWithUI.h`: `EOverheadWidgetVisibility` = Overhead Disabled, Show Only On Possessed Player, Show Only On Others (default), Show On All; `bEnableOnscreen`, `OnScreenWidgetClass`, `OverheadWidgetClass`, `ZOrder`, `OverheadWidgetMaterial`, `bUseWorldSpace`, `DrawSize` (126x16), `bDrawAtDesiredSize`, `WidgetOffset` (z = 100).
- RPCs: `ChangeWidgetSettingsOnServer` (Server, Reliable), `UpdateOverheadWidgetVisibilityFromServer` (NetMulticast, Reliable), `UpdateOnscreenWidgetVisibilityFromServer` (Client, Reliable); hooks `OnOwnerControllerChanged`, `OnControllerPossessChange`.
- Plugin content (names only): `Content/UI/WBP_DemoWidgetBase`, `WBP_Screen_Widget`, `WBP_World_Widget`, `Content/Materials/M_OverheadWidgetMaterial`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `ResourceCompPlugin` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 and Mac. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- Player and enemy health bars are added in a prototype on this plugin.
- Bars appear on the wrong player after possession, respawn or seamless travel.

## When not to use

The resource model itself (`plugin-resourcecomp-resource-setup`) or a full HUD framework (`plugin-widgetmanager-layered-hud`, `ue-umg-commonui`).

## Workflow

1. Pick the visibility mode per pawn type from the four values and write the matrix (self / ally / enemy x on-screen / overhead).
2. Create our own bar widgets that read `GetCurrentPercent` on `OnCurrentAmountChange`; do not reuse the plugin WBPs in shipped content.
3. World space vs screen space: `bUseWorldSpace` true gives depth-tested bars with a material (`OverheadWidgetMaterial`); false gives constant-size bars; choose per readability test.
4. Set `DrawSize` and `WidgetOffset` per character height; test at 5 m and 30 m distances.
5. Change settings at runtime only through the server path (`ChangeWidgetSettings` -> Server RPC); clients must not toggle overhead visibility locally if allies must agree.
6. Test possession changes: unpossess/repossess and respawn; the hooks `OnControllerPossessChange` and `OnOwnerControllerChanged` must move the on-screen bar to the new controller.

## Verify

- Three-player PIE captures per client view showing which bars are visible.
- `stat slate` or Widget Reflector count of overhead widgets with 20 pawns, to confirm no duplicate widgets after respawn.

## Gotchas found in the plugin

- Default mode is Show Only On Others: the owning player never sees an overhead bar unless changed.
- Visibility updates use Reliable RPCs; changing settings every frame floods the channel.
- A widget component per pawn costs draw calls; many AI pawns may need an own pooled nameplate system.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/ResourceCompPlugin/` (read-only; never copied into the project)

## Related skills

- `plugin-resourcecomp-resource-setup`
- `ue-umg-commonui`
- `ue-replication-audit`
- `ux-review`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when player or enemy health bars/nameplates are built with UHealthResourceWithUI or misbehave after possession, respawn or in multiplayer. Do NOT use it for: The resource model itself (`plugin-resourcecomp-resource-setup`) or a full HUD framework (`plugin-widgetmanager-layered-hud`, `ue-umg-commonui`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the visibility matrix (self/ally/enemy x on-screen/overhead) and map each cell to `bEnableOnscreen` and `EOverheadWidgetVisibility`.
3. Implement own bar widgets bound to `OnCurrentAmountChange` and set `OnScreenWidgetClass`/`OverheadWidgetClass`.
4. Choose world vs screen space and size/offset per character, with readability captures at 5 m and 30 m.
5. Run listen server + 2 clients: possession change, respawn and runtime settings change through the server.
6. Record that each client sees exactly the cells of the matrix.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER toggle overhead visibility client-side when other players must see the same state.
- NEVER ship the plugin demo widgets or material; build our own (`wlasny_PP`).
- NEVER skip the respawn/possession test; the bar follows controller events.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the visibility matrix, per-client captures from a 5.7.4 listen-server run with 2 clients (possession change and respawn included), and a widget-count capture with 20 pawns.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Matrix covers self, ally and enemy
- [ ] Bars are readable at 5 m and 30 m
- [ ] Respawn does not duplicate widgets
- [ ] Runtime settings changes go through the server
- [ ] Own widgets replace the demo WBPs

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `ResourceCompPlugin` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Win64 and Mac. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Widget components in world space use the widget material; with Substrate enabled check the material compiles (see `ue-substrate`).
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) ResourceCompPlugin tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
