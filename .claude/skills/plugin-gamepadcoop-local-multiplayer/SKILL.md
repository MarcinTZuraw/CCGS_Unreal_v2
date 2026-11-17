---
name: plugin-gamepadcoop-local-multiplayer
description: "Manage local co-op gamepads with GamepadCoOp: UGamepadCoOpManager device list, OnGamepadConnected/Disconnected/UserChanged, RemapGamepadToUser via the internal device mapper, user ids from controller ids. Use when gamepads join or swap players."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, ux-designer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin GamepadCoOp (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [GamepadCoOp]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [gameplay-programmer, qa]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["local co-op", "split screen", "gamepad assignment", "FPlatformUserId", "FInputDeviceId", "UGamepadCoOpManager"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `GamepadCoOp`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/GamepadCoOp`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# GamepadCoOp: assigning gamepads to local players (connect, disconnect, remap)

Local co-op breaks in boring ways: a pad reconnects as a new player, keyboard and first pad fight over player one, nobody can swap controllers. GamepadCoOp tracks devices per platform user in a game-instance subsystem and can move a device to another user through the platform input-device mapper. The rest - creating local players and the join screen - is still game code.

## What the plugin contains (read-only analysis)

- `Source/GamepadCoOp/Public/Commons/GamepadCoOpManager.h` (`UGamepadCoOpManager : UGameInstanceSubsystem`): `Get`, `GetGamepad`, `CoOpPlatformUserId(LocalPlayerControllerId)` (= `FPlatformUserId::CreateFromInternalId`), `GetAllGamepadsForUser`, `GetAllGamepads`, `GetPrimaryGamepadForUser` (first match, INDEX_NONE if none), `GetHardwareDeviceIdentifier`, `RemapGamepadToUser`; events `OnGamepadConnected`, `OnGamepadDisconnected`, `OnGamepadUserChanged`.
- `Public/Structs/FGamepadCoOp.h`: `InputDeviceId`, `PlatformUserId`, `ConnectedState`.
- `Private/Commons/GamepadCoOpManager.cpp`: `RemapGamepadToUser` updates its map and calls `IPlatformInputDeviceMapper::Get().Internal_ChangeInputDeviceUserMapping(Device, New, Old)` - an engine API marked internal.
- `Private/GamepadCoOp.cpp`: the module registers itself as an `IInputDeviceModule` modular feature at startup and does not unregister at shutdown. Allow list: Win64 only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `GamepadCoOp` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64 only. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- Two to four local players use gamepads (split screen or shared screen).
- Controllers disconnect, reconnect or must be swapped between players.

## When not to use

Online multiplayer, Enhanced Input mapping design (`enhanced-input` topics), menu layering (`plugin-widgetmanager-layered-hud`).

## Workflow

1. Write the assignment policy: who is player 1 (keyboard+mouse or first pad), what happens on disconnect (pause and prompt), how a player joins (press Start on an unassigned pad).
2. Check the engine side first: Maps & Modes "Skip Assigning Gamepad to Player 1" (`bOffsetPlayerGamepadIds`) decides whether pad 0 belongs to player 1 or 2; record the value.
3. Create local players in game code (`CreateLocalPlayer`) on join, then map their controller id to a platform user with `CoOpPlatformUserId` and assign the pad with `RemapGamepadToUser`.
4. Bind `OnGamepadDisconnected` to pause and show a reconnect prompt for that player; bind `OnGamepadConnected` to offer the pad to the waiting player.
5. Offer an in-game "swap controller" action that calls `RemapGamepadToUser` and confirm with `OnGamepadUserChanged`.
6. Test the matrix with real pads: 1-4 pads, unplug/replug each, swap two pads, keyboard plus pads.

## Verify

- Hardware test sheet: every unplug/replug returns the pad to the same player.
- Swap test: OnGamepadUserChanged fires with old and new user and input moves accordingly.

## Gotchas found in the plugin

- `Internal_` engine API may change between engine versions; re-test after every engine update.
- The module never unregisters its modular feature (hot reload or plugin unload can leave a dangling registration).
- Win64 only: consoles and Linux are not supported.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Enhanced Input (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.7)
- [Enhanced Input (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/GamepadCoOp/` (read-only; never copied into the project)

## Related skills

- `plugin-widgetmanager-layered-hud`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when gamepads are assigned, reconnected or swapped between local players with GamepadCoOp. Do NOT use it for: Online multiplayer, Enhanced Input mapping design (`enhanced-input` topics), menu layering (`plugin-widgetmanager-layered-hud`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the assignment and disconnect policy.
3. Record the engine gamepad-offset setting.
4. Create local players on join and map pads with RemapGamepadToUser.
5. Handle disconnect and reconnect with pause and prompt.
6. Run the 1-4 pad hardware matrix and record results.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER assume the plugin creates local players; game code must.
- NEVER ship without a disconnect prompt for every local player.
- NEVER rely on `Internal_ChangeInputDeviceUserMapping` behaviour on 5.7.4 or 5.8.4 without a hardware test on that pin.
- NEVER ship a product build with this `licencja_nieznana` plugin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the assignment policy, the engine setting value, and the hardware test sheet (1-4 pads, unplug/replug, swap) with the log lines of the three events.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Assignment and disconnect policy written
- [ ] Engine gamepad-offset setting recorded
- [ ] Local players created by game code
- [ ] Disconnect prompt per player
- [ ] Hardware matrix passed

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `GamepadCoOp` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64 only. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `Internal_ChangeInputDeviceUserMapping` is internal engine API; confirm it still exists with the same signature in the active tree before building.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) GamepadCoOp tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Enhanced Input (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.7)
- [Enhanced Input (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
