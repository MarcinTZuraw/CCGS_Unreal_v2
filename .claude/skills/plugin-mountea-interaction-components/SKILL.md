---
name: plugin-mountea-interaction-components
description: "Use when world interaction uses Mountea Interaction (5.7 only): interactor trace or overlap components, interactable press/hold/mash/hover/automatic types, cooldowns, highlight, interaction widget interface and multiplayer authority."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, game-designer, ux-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin MounteaInteractionSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [MounteaInteractionSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, game-design]
  content_kinds: [blueprint]
  engine_574: "plugin installed (4.2.4.57); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["Mountea Interaction", "interactable", "interactor", "press hold mash", "trace", "overlap"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `MounteaInteractionSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF3c9565022124V10`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Mountea Interaction: interactor and interactable components (press, hold, mash, hover)

The plugin separates who interacts (interactor: trace or overlap) from what can be used (interactable: press, hold, mash, hover, automatic). Tuning ranges and showing clear prompts matters more than wiring.

## What the plugin contains (read-only analysis)

- Interactors: `UMounteaInteractorComponentTrace` (`EnableTracing`, `GetTraceRange`, `GetTraceInterval`, `GetTraceType`), `UMounteaInteractorComponentOverlap` (collision components); interactables: `...ComponentPress`, `...Hold`, `...Mash` (`SetKeystrokeTimeThreshold`, `GetMinMashAmountRequired`), `...Hover`, `...Automatic`.
- Interfaces `MounteaInteractorInterface` (`CanInteract`, `ActivateInteractor`), `MounteaInteractableInterface` (highlightable and collision components, ignored classes), `MounteaInteractionWidget` (`SetKeyText`, `SetProgress`, `ToggleVisibility`); `UMounteaInteractionSystemBFL::GetActiveInputType`.
- Modules `MounteaInteractionSystem` (Win64, Mac, Linux) plus two editor modules; depends on EnhancedInput and CommonUI. Upstream describes it as open source, but this copy has no licence file, so it stays `licencja_nieznana`. Installed for 5.7 only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Mountea Interaction System 4.2.4.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF3c9565022124V10/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: Mountea Interaction System is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- A 5.7 project needs doors, pickups or terminals with prompts.

## When not to use

pickup design (`ue-world-interaction-pickups`), 5.8 projects (plugin not installed).

## Workflow

1. Choose trace for first person and overlap for third person; set range and interval.
2. Pick the interactable type per object; avoid mash for accessibility unless optional.
3. Show prompts with the active input type's key and hold progress.
4. Run interaction on the server; clients request.
5. Test reachability and prompt clarity in a test map.

## Verify

- Test map log of each interactable and a prompt screenshot per input type.

## Gotchas found in the plugin

- Short trace intervals cost CPU on many actors.
- Mash interactions are hard for some players.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF3c9565022124V10/` (read-only; never copied into the project)

## Related skills

- `ue-world-interaction-pickups`
- `ue-ui-accessibility-hud`
- `ue-sec-server-rpc-validation`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Mountea Interaction components are used. Do NOT use it for: pickup design (`ue-world-interaction-pickups`), 5.8 projects (plugin not installed).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Choose trace for first person and overlap for third person.
3. Pick the interactable type per object.
4. Show prompts with the active input type's key and hold progress.
5. Run interaction on the server.
6. Test reachability and prompt clarity in a test map.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Mountea Interaction System is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER require mash input without an accessible alternative.
- NEVER trust client-side interaction results.
- NEVER use this plugin in a 5.8.4 project (not installed).
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: test log and screenshots on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Interactor type
- [ ] Interactable types
- [ ] Prompts
- [ ] Server authority
- [ ] Test map

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Mountea Interaction System 4.2.4.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF3c9565022124V10/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: Mountea Interaction System is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Mountea Interaction 4.2.4.57 installed.
- 5.8.4: not installed for 5.8.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) MounteaInteractionSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
