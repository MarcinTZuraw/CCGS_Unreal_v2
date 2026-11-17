---
name: plugin-logicdriver-state-machines
description: "Use when gameplay logic is modelled with Logic Driver Lite: state machine blueprints (USMInstance), states, conduits and transitions, USMStateMachineComponent Initialize/Start/Stop, reference machines, and when StateTree is the better fit."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, game-designer, ue-blueprint-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin SMSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [SMSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [programming, game-design]
  content_kinds: [blueprint]
  engine_574: "plugin installed (1.7.3); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (1.7.4); workflow NOT ASSESSED until run"
  trigger_keywords: ["Logic Driver", "SMSystem", "state machine blueprint", "USMInstance", "transition", "conduit"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `SMSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LogicDri5258cf19a89eV13`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Logic Driver Lite: state machine blueprints for gameplay logic

Logic Driver gives designers visual state machines for quests, AI phases or UI flows. It overlaps with StateTree, so pick one per system and keep logic in states, not in transitions.

## What the plugin contains (read-only analysis)

- `USMStateMachineComponent`: `Initialize`, `Start`, `Stop`, `Restart`, `Shutdown`, `IsStateMachineActive`, `GetInstance`; `USMInstance`: `EvaluateTransitions`, `GetAllActiveStateInstances`, `ClearStateHistory`.
- `USMStateInstance`, `USMConduitInstance`, `USMTransitionInstance` (`DoesTransitionPass`, `EvaluateFromManuallyBoundEvent`), `USMStateMachineInstance`; `USMUtils::CreateStateMachineInstanceFromTemplate`.
- Modules `SMSystem` (runtime) and `SMSystemEditor`; depends on GameplayTagsEditor. Settings class `USMRuntimeSettings`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Logic Driver Lite (SMSystem) 1.7.3 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LogicDri5258cf19a89eV13/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | Logic Driver Lite (SMSystem) 1.7.4 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/LogicDri3d9d6486f8d8V14/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A quest, boss phase or flow needs a visual state machine.

## When not to use

StateTree (`ue-cpp-state-trees`), networking (`plugin-logicdriver-networking-tests`).

## Workflow

1. Choose Logic Driver or StateTree per system and record why.
2. Create a state machine blueprint per behaviour; keep states small, transitions as conditions only.
3. Start machines from the component after the owner is ready; stop them on end play.
4. Prefer event-driven transitions over per-tick evaluation.
5. Reuse sub-machines by reference instead of copying.

## Verify

- Decision note and a PIE run log of entered states.

## Gotchas found in the plugin

- Per-tick transition evaluation on many actors is costly.
- Uninitialised components do nothing silently.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LogicDri5258cf19a89eV13/` (read-only; never copied into the project)

## Related skills

- `ue-cpp-state-trees`
- `plugin-logicdriver-networking-tests`
- `ue-bp-communication-patterns`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Logic Driver state machines are used. Do NOT use it for: StateTree (`ue-cpp-state-trees`), networking (`plugin-logicdriver-networking-tests`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Choose Logic Driver or StateTree per system and record why.
3. Create a state machine blueprint per behaviour.
4. Start machines from the component after the owner is ready.
5. Prefer event-driven transitions over per-tick evaluation.
6. Reuse sub-machines by reference instead of copying.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Logic Driver Lite (SMSystem) is installed for both pins (1.7.3 on 5.7.4, 1.7.4 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER put side effects in transition conditions.
- NEVER run two state machine systems for one behaviour.
- NEVER start machines before their context is valid.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: decision note and state log on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] System choice
- [ ] Small states
- [ ] Lifecycle
- [ ] Event transitions
- [ ] Sub-machine reuse

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Logic Driver Lite (SMSystem) 1.7.3 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/LogicDri5258cf19a89eV13/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | Logic Driver Lite (SMSystem) 1.7.4 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/LogicDri3d9d6486f8d8V14/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Logic Driver Lite 1.7.3.
- 5.8.4: Logic Driver Lite 1.7.4; same headers.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) SMSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
