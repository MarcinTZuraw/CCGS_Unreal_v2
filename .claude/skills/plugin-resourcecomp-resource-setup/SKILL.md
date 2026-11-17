---
name: plugin-resourcecomp-resource-setup
description: "Set up and tune UResourceComponentBase resources (health, stamina, mana): regen amount/rate/delay, exhaustion delay, authority-only calls, lookup by ResourceName. Use when a pawn needs a regenerating resource built on this plugin."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, systems-designer, game-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin ResourceCompPlugin (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [ResourceCompPlugin]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [gameplay-programmer, systems-designer]
  content_kinds: [cpp, blueprint]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["health component", "stamina", "mana", "regen", "UResourceComponentBase", "ResourceName"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `ResourceCompPlugin`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/ResourceCompPlugin`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# ResourceCompPlugin: health, stamina and other regenerating resources (UResourceComponentBase)

ResourceCompPlugin gives one replicated actor component that any number of resources can derive from. Each resource has a name, a max, a three-number regen model and a set of Blueprint events. For a designer it is a compact stamina/health model; for a programmer the useful details are that every mutating call is `BlueprintAuthorityOnly` and that the function library finds resources by `FName`.

## What the plugin contains (read-only analysis)

- `Source/ResourceCompPlugin/Public/Components/ResourceComponentBase.h`: editable `ResourceName` (default "Default"), `MaxAmount` 100, `bRegenBeginsEmpty`, `RegenAmount` 5 per tick, `RegenRate` 5 ticks/s, `RegenDelay` 1 s, `AdditionalExhaustedDelay`, `bRegenAfterDepletion`; replicated `CurrentAmount` and `TimeAtLastDrain`.
- Blueprint calls `Add Resource`, `Drain Resource`, `Add/Drain Resource by Percent` (`EResourcePercentType` Current or Maximum), `Set Regen Amount/Rate/Delay`, `Set Can Be Drained`; all mutators are `BlueprintAuthorityOnly`.
- Events: `OnCurrentAmountChange`, `OnDrain`, `OnAdd`, `OnFill`, `OnEmpty`, `OnRegenStart`, `OnRegenEnd`, `OnRegenTick`.
- `Source/ResourceCompPlugin/Public/ResourceFunctionLibrary.h`: `GetResourceFromActor(actor, resourceName)`, `GetAllResourcesFromActor`, `Add/DrainResourceToActor(s)` and percent variants.
- `Private/Components/ResourceComponentBase.cpp`: `SetIsReplicatedByDefault(true)`; `CurrentAmount` is initialised only on authority in `BeginPlay`; regen uses a timer (`RegenTimer`).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `ResourceCompPlugin` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64 and Mac. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A character needs stamina that refills after a pause, or health with regen, in a prototype on this plugin.
- Designers tune regen feel (delay before refill, refill speed, punishment after full depletion).

## When not to use

Damage rules (`plugin-resourcecomp-damage-modifiers`), the health bar (`plugin-resourcecomp-health-widgets-net`) or GAS attributes (`ue-gas-setup`).

## Workflow

1. Add one component per resource and give each a unique `ResourceName` (for example Health, Stamina); never leave two on "Default".
2. Express the regen model in units designers understand: refill per second = `RegenAmount` x `RegenRate`; time to full = `MaxAmount` / that value; write both into the tuning sheet.
3. Use `RegenDelay` for the pause after any drain and `AdditionalExhaustedDelay` for the extra pause after hitting 0; enable `bRegenAfterDepletion` for renewable resources such as stamina, keep it off for health.
4. Call mutators only on the server (they are authority-only); from client input, send an own Server RPC that then calls `Drain Resource`.
5. Find resources with `GetResourceFromActor(Actor, "Stamina")` instead of hard references, so new resources do not change callers.
6. Bind UI and audio to events (`OnRegenStart` for a breath sound, `OnEmpty` for an exhausted state), not to Tick polling.

## Verify

- PIE with `stat unit` hidden UI: drain stamina to 0, start a stopwatch and compare refill start and full time with the sheet (tolerance one regen tick).
- Listen server + client: drain on the client via the own Server RPC and confirm `CurrentAmount` replicates.

## Gotchas found in the plugin

- Two components left on the default `ResourceName` make `GetResourceFromActor` return whichever is found first.
- Mutators called on a client do nothing (authority only) and fail silently in Blueprint.
- `GetCurrentPercent` divides by `K2_GetMaxAmount()`; a max of 0 yields NaN.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/ResourceCompPlugin/` (read-only; never copied into the project)

## Related skills

- `plugin-resourcecomp-damage-modifiers`
- `plugin-resourcecomp-health-widgets-net`
- `ue5-cpp-programmer`
- `balance-check`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a health, stamina, mana or similar regenerating resource is added or tuned with ResourceCompPlugin. Do NOT use it for: Damage rules (`plugin-resourcecomp-damage-modifiers`), the health bar (`plugin-resourcecomp-health-widgets-net`) or GAS attributes (`ue-gas-setup`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the tuning sheet per resource: ResourceName, MaxAmount, RegenAmount x RegenRate (per second), RegenDelay, AdditionalExhaustedDelay, bRegenAfterDepletion, bRegenBeginsEmpty.
3. Give every component a unique `ResourceName` and confirm `GetResourceFromActor` returns the expected one.
4. Route every client-originated change through an own Server RPC before calling the authority-only mutators.
5. Bind feedback (UI, audio, animation) to the eight events instead of polling.
6. Measure time-to-full and time-to-empty in PIE against the sheet.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER call the resource mutators from client-only code paths; they are authority-only and silently ignored.
- NEVER leave two resource components on one actor with the same `ResourceName`.
- NEVER set `MaxAmount` to 0 (percent queries divide by it).
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the tuning sheet, a PIE stopwatch log or capture showing measured time-to-full and time-to-empty on 5.7.4, and a listen-server log proving the replicated value after a client-initiated drain.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Each resource has a unique ResourceName
- [ ] Per-second refill and time-to-full are written next to the raw numbers
- [ ] Client input reaches the server before any mutator
- [ ] Feedback is event-driven
- [ ] Measured timings match the sheet within one regen tick

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `ResourceCompPlugin` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Platform allow list: Win64 and Mac. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the K2 wrappers are `BlueprintNativeEvent`; overriding them in a Blueprint child replaces the native behaviour unless the parent call is kept.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) ResourceCompPlugin tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Networking Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.7)
- [Networking Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
