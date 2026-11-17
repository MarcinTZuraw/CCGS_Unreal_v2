---
name: plugin-buffsystem-buff-table-design
description: "BuffSystem DataTable design (FS_Buff_Information: stack, trigger, removal, BuffType/Priority replacement). Use when a buff/debuff row is added or tuned, or when two effects replace or stack unexpectedly."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, game-designer, gameplay-programmer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin BuffSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [BuffSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [systems-designer, game-designer, qa]
  content_kinds: [datatable, blueprint, texture, widget]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["buff", "debuff", "status effect", "stack", "BuffSystem", "FS_Buff_Information"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `BuffSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/BuffSystem`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# BuffSystem: designing buff and debuff rows (stacking, triggers, removal, priority)

BuffSystem drives every effect from one DataTable whose row struct is `FS_Buff_Information`. A producer sees in it a ready vocabulary for status-effect design: six stack modes, four trigger modes, three removal rules and a priority-based replacement inside a numeric `BuffType` group. This skill turns that vocabulary into a design procedure with a written effect sheet, so balance and QA can check each row against intent.

## What the plugin contains (read-only analysis)

- Row struct `FS_Buff_Information : FTableRowBase` in `Source/BuffSystem/Public/AC_BuffSystem.h`: `Name`, `Icon` (UTexture2D), `FeedbackType` (Positive/Negative), `BuffType` (int32 group), `Priority` (uint8), `StackConfig`, `RemoveRule`, `Duration`, `TriggerConfig`, `bForceDelete`, `EffectActorClass`, `BuffWidgetClass`.
- `E_Buff_StackType`: none, TimeRefresh, TimeExtension, EffectStack, TimeExtension_EffectStack, TimeRefresh_EffectStack; `FS_Buff_StackConfig.MaxStackNumber` (0 = unlimited) and `CalculateRule` (AddOne or Custom via `ABuffActorBase::CalculateStack`).
- `E_Buff_TriggerType`: Once, Periodic (`TriggerConfig.PediodicTime` - the field name is misspelt in the plugin), Delayed (`DelayedTime`), Conditional (`CheckCustomCondition`).
- `E_Buff_RemoveRule`: ByDuration, ByStack (one stack is removed per expired `Duration`, the timer restarts), Perpetual.
- Replacement logic in `Private/AC_BuffSystem.cpp` `CR_ActivateBuff`: inside the same `BuffType` a lower incoming `Priority` is ignored, an equal priority with the same name stacks, an equal priority with another name or a higher priority replaces the old effect (`E_Buff_RemoveType::Replaced`).
- Example content (names only, not copied): `Content/Example/DT_ExampleBuff`, folders `1_HealthRecovery`, `2_EnergyRecovery`, `4_EnergyReduce`, `5_HealthStack`, `6_SpawnBullet`, `7_LaunchNuclearBomb`, 9 icon textures, 8 `W_` widgets.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `BuffSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list in `BuffSystem.uplugin`: Win64 only. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A new buff, debuff, aura, DoT/HoT or temporary power-up is designed for a prototype that uses BuffSystem.
- Two effects interact unexpectedly (one disappears, one never stacks) and the row data must be audited.

## When not to use

GAS-based effects (`ue-gas-setup`), or C++ changes to the component (`plugin-buffsystem-component-integration`).

## Workflow

1. Write an effect sheet per buff: intent, feedback (Positive/Negative), group (`BuffType` number), priority, stacking, trigger, removal, duration, max stacks, icon, effect actor, widget.
2. Allocate `BuffType` numbers in one shared table (for example 10 = movement speed, 20 = healing over time) so replacement only happens inside a real group; the plugin compares integers, not names.
3. Map each intent to one `E_Buff_StackType`: refresh timer only (TimeRefresh), add time (TimeExtension), add power (EffectStack) or the two combined modes; set `MaxStackNumber` explicitly (0 means no cap).
4. Pick the trigger: Once for instant effects, Periodic with `PediodicTime` for ticks, Delayed with `DelayedTime` for fuses, Conditional only when the effect actor overrides `CheckCustomCondition`.
5. Pick the removal: ByDuration, ByStack (each `Duration` expiry removes one stack and restarts the timer) or Perpetual; mark `bForceDelete` only for rows that scripted cleanse may remove by name.
6. Use the row name equal to `Name`: activation looks the row up with `FindRow(FName(BuffName))`, so a mismatch silently returns an empty row.
7. Hand the sheet to QA as a test table: one line per pair of rows that share a `BuffType`, with the expected result (ignored, stacked, replaced).

## Verify

- Enable the component `bDebug` flag, activate each pair from the interaction table and compare the logged events with the expected column.
- For ByStack rows wait N x `Duration` and confirm the stack count falls by one per period.

## Gotchas found in the plugin

- `MaxStackNumber = 0` means unlimited stacking, not "no stacking"; use StackType `none` to forbid stacks.
- `GetBuffStackNumber` returns 1 (a `return true`) when the buff is not found, so a missing row looks like one stack.
- Durations are counted on the owning local player controller only (see the integration skill): rows on AI pawns never expire with the stock component.
- The trigger field is spelt `PediodicTime` in the struct; search for that exact name.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Data Driven Gameplay Elements (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.7)
- [Data Driven Gameplay Elements (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/BuffSystem/` (read-only; never copied into the project)

## Related skills

- `plugin-buffsystem-component-integration`
- `plugin-buffsystem-ui-widgets`
- `ue-cpp-data-assets-tables`
- `balance-check`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a buff/debuff row of the BuffSystem plugin DataTable is created, tuned or audited. Do NOT use it for: GAS-based effects (`ue-gas-setup`), or C++ changes to the component (`plugin-buffsystem-component-integration`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the effect sheet (intent, FeedbackType, BuffType, Priority, StackType, MaxStackNumber, TriggerType with its time, RemoveRule, Duration, bForceDelete) for every row touched.
3. Check the shared `BuffType` allocation table so replacement happens only inside intended groups.
4. Verify every row name equals its `Name` field (lookup is `FindRow(FName(BuffName))`).
5. Derive the pairwise interaction table for rows sharing a `BuffType` (ignored / stacked / replaced) from the priority rules in `CR_ActivateBuff`.
6. Run each interaction in the example map or a test map and record the observed `BuffCreated`, `BuffStackNumberChanged` and `BuffRemoved` events.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER reuse a `BuffType` number for unrelated effects: equal-or-higher priority in the same group replaces the running effect.
- NEVER set `MaxStackNumber` to 0 for a stacking row unless unlimited stacks are an approved design decision written in the sheet.
- NEVER rename a DataTable row without renaming `Name` and every caller string at the same time.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the effect sheet file, the pairwise interaction table, and a PIE log (bDebug on) or capture per interaction showing the expected created/stacked/replaced/removed events on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every row has an effect sheet line with intent and numbers
- [ ] BuffType groups are allocated in one shared table
- [ ] Row names equal the Name field
- [ ] Stack caps are explicit; unlimited stacks are approved in writing
- [ ] Interaction table rows were all observed in PIE with the debug log

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `BuffSystem` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list in `BuffSystem.uplugin`: Win64 only. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the row struct field names are fixed by the plugin (`PediodicTime`, `BuffType` as int32); a renamed field breaks every existing DataTable row.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) BuffSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Data Driven Gameplay Elements (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.7)
- [Data Driven Gameplay Elements (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-driven-gameplay-elements-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
