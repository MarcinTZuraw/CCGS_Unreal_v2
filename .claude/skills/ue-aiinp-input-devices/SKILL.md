---
name: ue-aiinp-input-devices
description: "MUST use when Windows input-device plugins (XInputDevice, WinDualShock) are identified and proven with a CCGS_AIINP INPDEV line, quoting public types only. Complements Enhanced Input; not mapping-context authoring."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay / tools (official XInputDevice and WinDualShock plugins). Complements `ue-enhanced-input` (Input Actions and Mapping Contexts) and `ue-aiinp-input-debug` (debug modular feature).

# Official Windows input-device plugins

Two official Windows device plugins are present on both pins. Marketplace device plugins are out of scope.

`XInputDevice` (`Engine/Plugins/Runtime/Windows/XInputDevice/XInputDevice.uplugin`): `EnabledByDefault: true`, not Beta, not Experimental. Public module type: `FXInputDeviceModule` declared in `XInputDeviceModule.h` as `class FXInputDeviceModule final : public IInputDeviceModule`. `XInputInterface : public IInputDevice` lives under **Private** (`XInputInterface.h`). Do not require that Private header as a public API.

`WinDualShock` (`Engine/Plugins/Runtime/Windows/WinDualShock/WinDualShock.uplugin`): `EnabledByDefault: false`, not Beta, not Experimental (opt-in production plugin, not absent). Public settings types in `WinDualShockSettings.h`:

- `UDualShockExternalEndpointSettings : public UAudioEndpointSettingsBase`
- `UDualShockSoundfieldEndpointSettings : public USoundfieldEndpointSettingsBase`
- `UDualShockSpatializationSettings : public USoundfieldEncodingSettingsBase`

Those public classes are **audio endpoint / soundfield settings**, not a gamepad UCLASS. Device implementation headers under Private (`WinDualShock.h`, `WinDualShockControllers.h`) must not be required as the public API. Do not invent `UWinDualShockDevice` or `UXInputComponent`.

This skill does not author Enhanced Input mapping contexts, modifiers, or user remapping.

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP INPDEV pin=<5.7.4|5.8.4> xinput=FXInputDeviceModule dualshock=<on|off> private_headers=0`

FAIL if the line is missing, if a Private implementation header was required, if `UWinDualShockDevice` / `UXInputComponent` was invented, if `WinDualShock` was called absent, or if `private_headers` is not 0.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, identify official plugins XInputDevice (EnabledByDefault true, public FXInputDeviceModule : IInputDeviceModule) and WinDualShock (EnabledByDefault false, public UDualShockExternalEndpointSettings and sibling soundfield settings). Do not require Private XInputInterface.h or WinDualShock.h. Do not invent UXInputComponent. Emit CCGS_AIINP INPDEV with private_headers=0 and FAIL if a Private header is required.`
2. `Leave Input Action / Mapping Context authoring to ue-enhanced-input. Leave IInputDebuggingInterface to ue-aiinp-input-debug.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Windows input-device plugins must be identified and emit `CCGS_AIINP INPDEV`. Do NOT use it for: Enhanced Input mapping (`ue-enhanced-input`), or Input Debugging (`ue-aiinp-input-debug`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether XInput, DualShock, or both must be enabled, and whether audio endpoint settings are in scope.
3. Confirm on this pin the public types (`FXInputDeviceModule`, DualShock settings UCLASSes) and that device implementation headers are Private. Treat `WinDualShock` as opt-in, not absent.
4. After a lock and "May I write this to [paths]?", enable only approved plugins. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP INPDEV`. FAIL if a Private header was required or a device UCLASS was invented.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER require Private headers (`XInputInterface.h`, `WinDualShock.h`) as the public API.
- NEVER invent `UWinDualShockDevice` or `UXInputComponent`.
- NEVER describe `WinDualShock` as absent; it is present and `EnabledByDefault: false`.
- NEVER use this skill as an Enhanced Input mapping-context proof.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin descriptors, the public types cited, and a `CCGS_AIINP INPDEV pin=... xinput=FXInputDeviceModule dualshock=<on|off> private_headers=0` line.
- FAIL if the line is missing, a Private header was required, a device UCLASS was invented, `WinDualShock` was called absent, or `private_headers` is not 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `XInputDevice` public type is `FXInputDeviceModule` : `IInputDeviceModule`
- [ ] DualShock public types are the audio endpoint settings classes
- [ ] Private device headers were not required
- [ ] `WinDualShock` treated as opt-in, not absent

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Both plugins are present with the public types above. `XInputDevice` is enabled by default; `WinDualShock` is not. A live pad was not exercised in this staging pass. |
| 5.8.4 | The same plugins and public types are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: public DualShock UClasses are audio endpoint settings, not a gamepad actor/component type.
- 5.7.4 and 5.8.4: `XInputInterface` is Private; quote `FXInputDeviceModule` instead.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Plugins/Runtime/Windows/XInputDevice/XInputDevice.uplugin`
- `Engine/Plugins/Runtime/Windows/XInputDevice/Source/XInputDevice/Public/XInputDeviceModule.h`
- `Engine/Plugins/Runtime/Windows/WinDualShock/WinDualShock.uplugin`
- `Engine/Plugins/Runtime/Windows/WinDualShock/Source/WinDualShock/Public/WinDualShockSettings.h`
<!-- skill-contract:end -->
