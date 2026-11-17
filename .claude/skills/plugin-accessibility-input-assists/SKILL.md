---
name: plugin-accessibility-input-assists
description: "Input assists with AccessibilityToolkit content: BPC_3DAimAssist target modes, BPC_CoyoteComponent jump grace, modular ping wheel (world and sound pings), Enhanced Input. Use when aim assist, jump grace or pings are added."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [accessibility-specialist, gameplay-programmer, game-designer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin AccessibilityToolkit (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [AccessibilityToolkit]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [accessibility, gameplay-programmer, game-designer]
  content_kinds: [blueprint, input, widget]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["aim assist", "coyote time", "ping wheel", "input assists", "BPC_3DAimAssist", "communication wheel"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `AccessibilityToolkit`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/AccessibilityToolkit`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# AccessibilityToolkit (input): aim assist, coyote time and a ping/communication wheel

The input part offers three assists that lower motor and communication barriers: 3D aim assist with selectable target modes, coyote time that lets a jump register shortly after leaving a ledge, and a radial ping wheel for placing world markers or sound pings without voice chat. These change game feel and fairness, so each needs tunable numbers and an off switch. The plugin is Blueprint content plus an empty C++ module (only `FAccessibilityToolkitModule`); this analysis is based on asset names, folders and sizes - Blueprint graphs (binary `.uasset`) and the bundled vendor PDF were not opened or copied.

## What the plugin contains (read-only analysis)

- `Content/ToolKit/Input/AimAssist/`: `BPC_3DAimAssist` (large component), `E_AimAssist3DTargetMode`, example actor and widget.
- `Input/CoyoteTime/BPC_CoyoteComponent`.
- `Audio/ModularPingWheel/` (communication, stored under Audio): `WBP_PingWheel`, `WBP_PingWheelFull`, `WBPC_PingObject`, wheel material `M_WheelSection` + instance, `WorldLocationPing/BP_PingPoint`, `WBPC_PingObject_PlacePing`, `WBP_PingPoint`, `AudioPing/WBPC_SoundPing`.
- Example map contains Enhanced Input actions (`IA_*`) and mapping contexts plus mannequin characters. Licence doubt: the example map ships Epic mannequin assets (`Manny_*`, `Quinn_*`, `SKM_`, `ABP_`) and OpenDyslexic fonts; mannequins fall under Epic's content terms and OpenDyslexic under the SIL Open Font License - neither is covered by the plugin's own (unknown) licence. Use own or separately licensed assets in P.P.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `AccessibilityToolkit` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64 only. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- Aim assist, jump forgiveness or non-verbal communication are added or tuned.
- Accessibility review asks for motor and communication options.

## When not to use

Visual options (`plugin-accessibility-visual-options`), captions (`plugin-accessibility-audio-captions`), recoil tuning (`plugin-flexiblerecoil-*` if present).

## Workflow

1. Write the assist sheet: aim assist strength, radius, target modes and when it is allowed (single-player only or all modes); coyote time in milliseconds (typically 80-150 ms); ping types and limits.
2. Aim assist: implement as a component on the player pawn with strength and radius exposed to settings; disable it automatically in modes where fairness rules forbid it.
3. Coyote time: record the time the character left the ground and accept jump input within the window; log the window used per jump in test builds.
4. Ping wheel: bind to an Enhanced Input action, support hold-to-open and toggle-to-open variants for motor accessibility, and cap pings per player per second.
5. Expose every assist in the settings object with an off switch and defaults chosen by the designer.
6. Measure: a short timed course and an aim test with assists off and on; record completion times and hit rates.

## Verify

- Measurement sheet: course time and hit rate with assists off/on, numbers within the sheet's target change.
- Coyote log shows accepted late jumps within the configured window only.

## Gotchas found in the plugin

- Aim assist in competitive multiplayer is a fairness decision, not only an accessibility one.
- Coyote time measured in frames changes with frame rate; use milliseconds.
- Hold-only radial menus exclude players who cannot hold a button.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Enhanced Input (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.7)
- [Enhanced Input (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/AccessibilityToolkit/` (read-only; never copied into the project)

## Related skills

- `plugin-accessibility-visual-options`
- `plugin-accessibility-audio-captions`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when aim assist, coyote time or a ping/communication wheel are planned or built with AccessibilityToolkit content. Do NOT use it for: Visual options (`plugin-accessibility-visual-options`), captions (`plugin-accessibility-audio-captions`), recoil tuning (`plugin-flexiblerecoil-*` if present).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the assist sheet with numbers and allowed modes.
3. Implement aim assist as a settings-driven component with automatic disable where forbidden.
4. Implement and log coyote time in milliseconds.
5. Bind the ping wheel to Enhanced Input with hold and toggle variants and a rate cap.
6. Measure course time and hit rate with assists off and on.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER enable aim assist in competitive modes without a written fairness decision.
- NEVER implement timing assists in frames instead of time.
- NEVER ship a hold-only ping wheel without a toggle alternative.
- NEVER ship a product build with this `licencja_nieznana` plugin.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the assist sheet, the off/on measurement sheet, coyote logs, and the settings screen showing every assist with an off switch.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Assist sheet with numbers
- [ ] Fairness decision for multiplayer
- [ ] Time-based coyote window
- [ ] Toggle alternative for the wheel
- [ ] Off/on measurements recorded

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `AccessibilityToolkit` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64 only. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Enhanced Input assets from 5.5 must be re-saved on 5.7.4; check mapping contexts are applied after load.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) AccessibilityToolkit tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Enhanced Input (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.7)
- [Enhanced Input (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
