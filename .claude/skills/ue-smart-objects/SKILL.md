---
name: ue-smart-objects
description: "Smart Objects on 5.7.4/5.8.4: plugin setup, Definition slots and tags, SmartObject component, persistent collections, find/claim/use/release through USmartObjectSubsystem, Gameplay Behaviors. MUST use when AI or players use level objects."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, gameplay-programmer, level-designer, game-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-16) written from Epic's versioned documentation and identifier checks in the installed 5.7.4 and 5.8.4 trees; the topic comes from the CCGS UE 5.7/5.8 feature-coverage gap list; no third-party text or code was used. Facts Epic does not document are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Smart Objects

Smart Objects are level objects that AI agents and players use through a reservation system; they hold the data for an interaction but no execution logic. The SmartObject subsystem (created automatically when the plugin is active) tracks all registered objects in a spatially partitioned database queried by area and Gameplay Tags. A SmartObject component on an actor points to a Smart Object Definition data asset (slots with relative transforms, activity tags, user tag filters, default and per-slot Behavior Definitions such as Gameplay Behavior or Mass Entity behaviors). SmartObject Persistent Collections keep objects in the simulation while their actors stream out. Runtime flow: find (`FindSmartObjects` with an `FSmartObjectRequest`/filter), claim a slot (`MarkSlotAsClaimed` returns an `FSmartObjectClaimHandle`), use the behavior, then release (`Release` / `MarkSlotAsFree`).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Documented (Smart Objects Overview, Quick Start; text identical to 5.8). Plugin `Plugins/Runtime/SmartObjects`; `USmartObjectSubsystem`, `USmartObjectComponent`, `USmartObjectDefinition`, `FSmartObjectClaimHandle`, `ASmartObjectPersistentCollection`, `UGameplayBehaviorSmartObjectBehaviorDefinition` present; `FindSmartObjects`, `MarkSlotAsClaimed`, `MarkSlotAsFree`, `Release` declared in `SmartObjectSubsystem.h`. |
| UE 5.8.4 | Documented (same text). Same identifiers and the same subsystem function declarations in 5.8.4. |

The Overview page names the claim step `ClaimSmartObject`; the installed headers of both pins declare `MarkSlotAsClaimed` instead. Use the header name and cite `Engine/Plugins/Runtime/SmartObjects/Source/SmartObjectsModule/Public/SmartObjectSubsystem.h`.

## When to use

- NPCs sit, work, queue or interact with props found at runtime.
- Designers want to add interactions by placing actors with data, not by writing AI code per prop.
- Mass entities or Behavior Tree agents need a shared reservation system.

## When not to use

Player-only interaction prompts (`ue5-cpp-programmer`); Behavior Tree or State Tree logic itself (`npc-ai-engineer`, `ue-cpp-state-trees`); Mass crowd AI (`ue-mass-ai`).

## Workflow

1. Enable the Smart Objects plugin (and AI Behaviors plus Gameplay Behavior Smart Objects for Gameplay Behaviors, as in the Quick Start); record the plugins in the `.uproject` diff.
2. Create a Smart Object Definition per object type: slots with transforms, activity tags, user tag filter and default Behavior Definition.
3. Implement the behavior (for example a Gameplay Behavior Blueprint plus Gameplay Behavior Config) that ends itself on completion and interruption.
4. Add the SmartObject component to the actor and assign the definition; add objects that must survive streaming to a SmartObject Persistent Collection.
5. In the agent, query with `FindSmartObjects` using a request filter (area plus tags) on an interval, not every tick.
6. Claim with `MarkSlotAsClaimed`, check the claim handle is valid, move to the slot, run the behavior, then release the slot on every exit path.
7. Debug claims with the Gameplay Debugger and Visual Logger (`ue-debugging-techniques`).
8. Test with more agents than slots to prove contention handling.

## Verify

- PIE test log with N agents and fewer slots: every claim is released, no slot stays claimed after agents leave, on the active pin.
- The `.uproject` lists the enabled plugins.

## Gotchas

- `GameplayBehaviorSmartObjects` is flagged experimental in its .uplugin on both pins and `SmartObjects` is not enabled by default: record both in the plugin sign-off.
- Actors with a SmartObject component spawned at runtime are not kept when unloaded unless in a persistent collection (Epic).
- A behavior that never ends keeps the slot occupied forever; end on both completed and interrupted (Quick Start).
- Invalid claim handles must be handled: another agent may have claimed the slot first.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

## References

- [Smart Objects Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---overview?application_version=5.8)
- [Smart Objects Overview (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---overview?application_version=5.7)
- [Smart Objects Quick Start (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---quick-start?application_version=5.8)
- [Smart Objects Quick Start (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---quick-start?application_version=5.7)
- Engine source (both pins): `Engine/Plugins/Runtime/SmartObjects/Source/SmartObjectsModule/Public/SmartObjectSubsystem.h`.

## Related skills

- `ue-debugging-techniques`
- `npc-ai-engineer`
- `ue-cpp-gameplay-tags-messaging`
- `ue-subsystems`

## Execution pack: modules, Blueprint, data, Python, engine tests, genres (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Modules (`Build.cs`) | `SmartObjectsModule`, `SmartObjectsEditorModule`, `SmartObjectsTestSuite` | same | `Engine/Plugins/Runtime/SmartObjects/Source/*/*.Build.cs` |
| Definition data (`USmartObjectDefinition`) | `Slots`, `DefaultBehaviorDefinitions`, `UserTagFilter`, `Preconditions`, `ActivityTags`, `Parameters` (EditDefaultsOnly); `ActivityTagsMergingPolicy`, `UserTagsFilteringPolicy` (EditAnywhere); `ObjectTagFilter`, `PreviewClass_DEPRECATED`, `PropertyBindings_DEPRECATED` deprecated | same | `SmartObjectsModule/Public/SmartObjectDefinition.h` |
| Component data (`USmartObjectComponent`) | `DefinitionRef` (EditAnywhere); `DefinitionAsset_DEPRECATED` | same | `SmartObjectComponent.h` |
| Blueprint on `USmartObjectSubsystem` | `FindSmartObject`, `FindSmartObjects_BP`, `GetAllSlots`, `GetSlotState`, `GetSlotLocation`, `GetSlotTransform`, `GetBehaviorDefinition`, `SetSlotEnabled`, `Release`, tag add and remove on instances and slots | same | `SmartObjectSubsystem.h` |
| Blueprint on `USmartObjectBlueprintFunctionLibrary` | `AddSmartObject`, `RemoveSmartObject`, `SetSmartObjectEnabled`, `MarkSmartObjectSlotAsClaimed`, `MarkSmartObjectSlotAsOccupied`, `MarkSmartObjectSlotAsFree`, `FindSmartObjectsInActor`, `FindSmartObjectsInComponent`, `FindSmartObjectsInList`, `FindSmartObjectsInTargetingRequest`, blackboard claim-handle helpers | same plus `GetNumSlotEntrances`, `GetSlotEntranceTransform`, `GetSlotEntranceOffsetAndRotation`, `GetSlotDefinitionDataByType` | `SmartObjectBlueprintFunctionLibrary.h` |
| Engine automation tests | 19 `System.AI.SmartObjects.*` (find, claim, use, release, tag filter and merge policies, slot custom data) | same 19 | `SmartObjectsTestSuite` |

Python audit (read-only). This needs `PythonScriptPlugin`, which is on the `engine_plugins` allowlist for both pins (`Q-ARCHITECTURE-002`) but must be enabled in the project `.uproject`; without it the step is "not applicable" and the same values are read in the editor. Run through `python tools/ue_run.py python --script <file>`; confirm every property name with `dir()` on the pin.

```python
import unreal
pin = unreal.SystemLibrary.get_engine_version()
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for a in reg.get_assets_by_class(unreal.TopLevelAssetPath("/Script/SmartObjectsModule", "SmartObjectDefinition")):
    d = a.get_asset()
    unreal.log("CCGS_SO_AUDIT pin={} def={} slots={} behaviors={} activity_tags={}".format(
        pin, a.package_name, len(d.get_editor_property("slots")),
        len(d.get_editor_property("default_behavior_definitions")), d.get_editor_property("activity_tags")))
```

FAIL when a definition has `slots=0`, or when a slot has no behavior definition and the definition has none either.

Engine tests on the pin: `python tools/ue_run.py test --filter System.AI.SmartObjects` (19 on both pins). The project test is a PIE or Functional Test run where an agent finds, claims, uses and releases a slot of each definition the design names, with the result logged.

Genre profiles (from `.claude/docs/genres/genres.json`, systems that list this skill):

| Genre | System |
|---|---|
| `rpg` | NPCs with schedules |
| `action_adventure` | Puzzles and interactables |
| `sim_management` | Simulated agents with needs |

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when AI agents or players find, claim and use level objects through Smart Objects. Do NOT use it for: Player-only interaction prompts (`ue5-cpp-programmer`); Behavior Tree or State Tree logic itself (`npc-ai-engineer`, `ue-cpp-state-trees`); Mass ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Enable the Smart Objects plugin (and AI Behaviors plus Gameplay Behavior Smart Objects for Gameplay Behaviors, as in the Quick Start); record the ...
3. Create a Smart Object Definition per object type: slots with transforms, activity tags, user tag filter and default Behavior Definition.
4. Implement the behavior (for example a Gameplay Behavior Blueprint plus Gameplay Behavior Config) that ends itself on completion and interruption.
5. Add the SmartObject component to the actor and assign the definition; add objects that must survive streaming to a SmartObject Persistent Collection.
6. In the agent, query with `FindSmartObjects` using a request filter (area plus tags) on an interval, not every tick.
7. Claim with `MarkSlotAsClaimed`, check the claim handle is valid, move to the slot, run the behavior, then release the slot on every exit path.
8. Debug claims with the Gameplay Debugger and Visual Logger (`ue-debugging-techniques`).
9. Test with more agents than slots to prove contention handling.
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER claim a slot without releasing it on every exit path; NEVER call ClaimSmartObject (not in the installed headers).
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: a PIE contention log (more agents than slots) showing every claim released and the `.uproject` plugin diff.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Queries run on an interval with tag filters
- [ ] Claim handles are checked for validity
- [ ] Behaviors end on completion and interruption
- [ ] PIE test log with N agents and fewer slots: every claim is released, no slot stays claimed after agents leave, on the active pin.
- [ ] The `.uproject` lists the enabled plugins.
- [ ] `GameplayBehaviorSmartObjects` is flagged experimental in its .uplugin on both pins and `SmartObjects` is not enabled by default: record both in the ...
- [ ] Engine tests `System.AI.SmartObjects` were run on the active pin (19 expected)
- [ ] The Python audit or editor shows every Smart Object definition with at least one slot and a behavior definition

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Documented (Smart Objects Overview, Quick Start; text identical to 5.8). Plugin `Plugins/Runtime/SmartObjects`; `USmartObjectSubsystem`, `USmartObjectComponent`, `USmartObjectDefinition`, `FSmartObjectClaimHandle`, `ASmartObjectPersistentCollection`, `UGameplayBehaviorSmartObjectBehaviorDefinition` present; `FindSmartObjects`, `MarkSlotAsClaimed`, `MarkSlotAsFree`, `Release` declared in `SmartObjectSubsystem.h`. |
| 5.8.4 | Documented (same text). Same identifiers and the same subsystem function declarations in 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- 5.7.4: `GetNumSlotEntrances`, `GetSlotEntranceTransform`, `GetSlotEntranceOffsetAndRotation` and `GetSlotDefinitionDataByType` on the Blueprint library do not exist.
- Both pins: writing new data into `ObjectTagFilter`, `PreviewClass_DEPRECATED` or `DefinitionAsset_DEPRECATED`; use `Preconditions`, `PreviewData` and `DefinitionRef`.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written only from the Epic pages below and identifier checks in the installed 5.7.4 and 5.8.4 trees; no third-party text or code.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---overview?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---overview?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---quick-start?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---quick-start?application_version=5.7
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Runtime/SmartObjects/Source/SmartObjectsModule/Public/SmartObjectDefinition.h`, `SmartObjectComponent.h`, `SmartObjectSubsystem.h`, `SmartObjectBlueprintFunctionLibrary.h`, `Source/SmartObjectsTestSuite`; repository `.claude/docs/genres/genres.json`.
<!-- skill-contract:end -->
