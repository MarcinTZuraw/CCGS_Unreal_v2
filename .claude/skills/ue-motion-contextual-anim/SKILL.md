---
name: ue-motion-contextual-anim
description: "MUST use when two or more actors play a synced interaction (takedown, finisher, door breach, vault, NPC-NPC exchange) through ContextualAnimation scene assets, UContextualAnimSceneActorComponent and warp points, with a CCGS_MOTION CAS line."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, unreal-specialist, ue-replication-specialist, technical-artist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-28) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees under `Engine/Plugins/Experimental/Animation/ContextualAnimation`. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Synced multi-actor animation (C++, Blueprint, data, replication). Builds on `ue-motion-warping` and `ue-ik-rig-setup`.

# Contextual Animation scenes

The official plugin `Engine/Plugins/Experimental/Animation/ContextualAnimation/ContextualAnimation.uplugin` is Experimental on both pins (`IsExperimentalVersion` true, `VersionName` 0.1). Modules: `ContextualAnimation` (Runtime) and `ContextualAnimationEditor` (Editor). Plugin dependencies: `MotionWarping` and `IKRig`, both on the allowlist. A Shipping build needs the EXP risk acceptance from `docs/WYMAGANIA-CCGS-UE-AAA.md`.

## Building blocks (both pins unless marked)

| Piece | What it holds | Header |
|---|---|---|
| `UContextualAnimSceneAsset` | roles (`Roles`), sections with anim sets (`AnimSets`, `RandomWeight`), tracks per role (animation, `SectionIdx`, `AnimSetIdx`), `WarpPointDefinitions`, `bSyncAnimations`, preview actors per role | `ContextualAnimSceneAsset.h` |
| `UContextualAnimSceneActorComponent` | joins an actor to a running scene; plays the role's montage, applies warp targets, replicates the bindings | `ContextualAnimSceneActorComponent.h` |
| Selection criteria | `UContextualAnimSelectionCriterion_TriggerArea`, `_Cone`, `_Distance`, `_Blueprint` decide which anim set fits the querier | `ContextualAnimSelectionCriterion.h` |
| Bindings | `FContextualAnimSceneBindings` built by `UContextualAnimUtilities::BP_CreateContextualAnimSceneBindings` or `...ForTwoActors` | `ContextualAnimUtilities.h`, `ContextualAnimTypes.h` |
| Notify states | `AnimNotifyState_IKWindow`, `AnimNotifyState_EarlyOutContextualAnimWindow` | same names `.h` |
| Actor interface | `IContextualAnimActorInterface::GetMesh` | `ContextualAnimActorInterface.h` |
| Per-actor animation override | `IContextualAnimOverrideInterface::GetCASAnimationDataOverride`, `BP_AddContextualAnimationOverrideProvider` | **5.8.4 only** (`ContextualAnimOverrideInterface.h`) |

## C++ path

Build.cs: `"ContextualAnimation"`, plus `"MotionWarping"` when the code sets warp targets itself.

1. Every participant has a `UContextualAnimSceneActorComponent` and a `UMotionWarpingComponent` (warping comes from `ue-motion-warping`).
2. Build bindings on the authority: `UContextualAnimUtilities::BP_CreateContextualAnimSceneBindingsForTwoActors` (or the N-actor variant with `FContextualAnimSceneBindingContext` per actor, `BP_SceneBindingContext_MakeFromActor`). If bindings cannot be created, the selection criteria rejected the pair; do not force a set.
3. Start: `StartContextualAnimScene(Bindings)` (overload with `ExternalWarpTargets`). Late join: `LateJoinContextualAnimScene(Actor, Role)`. Branch: `TransitionContextualAnimScene(SectionName)` or `TransitionContextualAnimSceneToSpecificSet`. Exit: `EarlyOutContextualAnimScene(bStopEveryone)`.
4. Events: `OnJoinedSceneDelegate`, `OnLeftSceneDelegate`, `OnPlayMontageNotifyBeginDelegate`, `OnMontageBlendingOutDelegate`; 5.8.4 adds `FContextualAnimOnMontageReachedEndDelegate`.
5. IK during the interaction: `GetIKTargets`, `GetIKTargetByGoalName`, fed into the IK Rig of the role (`ue-ik-rig-setup`).

## Replication

The component replicates `Bindings`, `LateJoinData`, `TransitionData` and single-actor transitions (`ReplicatedUsing = OnRep_...`). The header says the data is replicated from the initiator and then set on the other members. Start, late join and transitions therefore run on the server for the initiator; simulated proxies follow through `OnRep_Bindings`. Never start the scene independently on each client. Review with `ue-replication-specialist`.

## Blueprint path

Same calls are `BlueprintCallable` on the component. Use the `BP_SceneBindings_*` helpers from `UContextualAnimUtilities` to read roles, sections and alignment transforms (`BP_SceneBindings_GetAlignmentTransformForRoleRelativeToOtherRole`) and to compute warp points (`BP_SceneBindings_CalculateWarpPoints`, `BP_SceneBindings_AddOrUpdateWarpTargetsForBindings`). On 5.8.4 per-section variants exist (`..._CalculateWarpPointsForSectionAtIndex`, `..._AddOrUpdateWarpTargetsForSectionAtIndex`). Gameplay rules (who may start, cooldowns, damage) stay in the game's ability or interaction code, for example a GAS ability (`ue-gas-ability-tasks`).

## Data

- One scene asset per interaction family, made in the editor through `ContextualAnimFactory`; roles and section names come from the game design document.
- Montages per role, authored together in the DCC on one shared timeline and imported with `ue-motion-import-anim`. Never retime two roles independently after export: the scene relies on `bSyncAnimations`.
- Selection criteria values (distance, cone angle, trigger area) live in the scene asset; tune them with `systems-designer`.

## Python (editor only)

Only when the project has `PythonScriptPlugin` enabled (allowlisted for both pins, `Q-ARCHITECTURE-002`); run through `python tools/ue_run.py python --script <file>`. Audit: list `unreal.ContextualAnimSceneAsset` assets and report, per asset, the roles and whether every role has an animation in every anim set. A role without animation is a FAIL before any runtime test. If Python is not enabled, record the step as "not applicable".

## Proof

A functional test starts a two-actor scene on a listen or dedicated server host and prints for each participant:

`CCGS_MOTION CAS pin=<5.7.4|5.8.4> scene=<asset> role=<role> joined=<0|1> warp=<0|1> net=<authority|proxy>`

FAIL if any participant has `joined=0`, if a role that has a warp point reports `warp=0`, or if the proxy line is missing on a networked run. 5.7.4 hosts use `-RenderOffScreen`. The plugin ships no automation tests of its own (none found in either tree), so the project test is the only runtime evidence.

## Genre profiles

- `tpp_action`, `fighting`, `stealth`: takedowns, grabs, finishers, throws. Server-authoritative start; IK window for hands on the victim.
- `survival_horror`: grabs and escapes with `TransitionContextualAnimScene` branches for success and failure.
- `action_adventure`, `platformer`, `metroidvania`: environment interactions (ledge help, door breach, lever) with a static-mesh preview role.
- `narrative_adventure`, `rpg`: NPC-NPC or player-NPC exchanges (handshake, hand-over) driven by dialogue events.
- `sports`: tackle and pass contacts; check selection criteria against speed in the binding context (`BP_SceneBindingContext_GetVelocity`).

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when two or more actors (or an actor and a prop) must play a synchronised interaction through `UContextualAnimSceneAsset`, `UContextualAnimSceneActorComponent` and scene bindings, and the result must print `CCGS_MOTION CAS`. Do NOT use it for: a single-actor warp to a target (`ue-motion-warping`); locomotion selection (`ue-motion-matching`, `ue-motion-chooser`); cutscenes without gameplay control (`ue-cine-gameplay-cutscenes`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the interaction list, the roles and sections per interaction, the montages per role, the selection rules and the network model from the game design document.
3. Confirm `ContextualAnimation`, `MotionWarping` and `IKRig` are in `project.yaml` `engine_plugins` for the pin and that the EXP risk acceptance is recorded.
4. Build the scene asset (roles, sections, anim sets, warp point definitions, selection criteria) and add `UContextualAnimSceneActorComponent` plus `UMotionWarpingComponent` to every participant class. Lock and ask before writing source or assets.
5. Create bindings and start the scene on the authority only; handle `TransitionContextualAnimScene` branches and `EarlyOutContextualAnimScene` exits; bind `OnJoinedSceneDelegate` and `OnLeftSceneDelegate` for gameplay state.
6. Run the two-actor functional test on a networked host and capture one `CCGS_MOTION CAS` line per participant, including the proxy.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use `IContextualAnimOverrideInterface`, `BP_AddContextualAnimationOverrideProvider`, `BP_GetIKTargetTransformForBindingAtTime` or the `...ForSectionAtIndex` helpers on 5.7.4; they exist only in the 5.8.4 tree.
- NEVER call `StartContextualAnimScene` on each client separately; the bindings replicate from the initiator on the authority.
- NEVER force an anim set when bindings could not be created; a failed selection criterion is a gameplay result, not an error to hide.
- NEVER ship the Experimental `ContextualAnimation` plugin without the recorded EXP risk acceptance.

### 4. Definition of Done (evidence required)

- Required evidence: the pin, the scene asset path, the participant classes with both components, the functional test command with exit code, and one `CCGS_MOTION CAS` line per participant (authority and proxy).
- FAIL if a participant reports `joined=0`, if a warped role reports `warp=0`, if the proxy line is missing on a networked run, or if a 5.8-only call is used on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Roles and section names match the game design document, none invented
- [ ] Every participant has the scene component and a motion warping component
- [ ] Scene starts on the authority; proxies join through replicated bindings
- [ ] Selection criteria reject bad approach angles instead of snapping actors
- [ ] Early-out window and interruption path tested (`EarlyOutContextualAnimScene`)
- [ ] IK window keeps hands on the partner during contact frames
- [ ] `CCGS_MOTION CAS` printed for authority and proxy

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Experimental plugin 0.1: scene asset, scene actor component (start, late join, transition, early out, IK targets), four selection criteria, `UContextualAnimUtilities` bindings and warp helpers, replicated bindings. No plugin automation tests. A live project run was not executed in this staging pass. |
| 5.8.4 | Everything from 5.7.4 plus `IContextualAnimOverrideInterface`, `BP_AddContextualAnimationOverrideProvider`, `BP_GetIKTargetTransformForBindingAtTime`, per-section warp helpers, `FContextualAnimOnMontageReachedEndDelegate`, `IContextualAnimActorInterface::RefreshEditorPreview`. No plugin automation tests. A live project run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: no override interface; per-character montage variants must be separate anim sets in the scene asset, not runtime swaps.
- 5.8.4: an override provider changes the montage per binding; the proof must log the montage actually played, otherwise a provider bug looks like a pass.
- Both pins: a participant without `UMotionWarpingComponent` still plays its montage but slides out of alignment; check `warp=1`.
- Both pins: the plugin is Experimental (0.1); keep the scene logic behind project interfaces so a later engine change stays local.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-28.
- `Engine/Plugins/Experimental/Animation/ContextualAnimation/ContextualAnimation.uplugin`; `Source/ContextualAnimation/Public/ContextualAnimSceneActorComponent.h`, `ContextualAnimSceneAsset.h`, `ContextualAnimSelectionCriterion.h`, `ContextualAnimUtilities.h`, `ContextualAnimActorInterface.h`; 5.8.4 `ContextualAnimOverrideInterface.h`.
- `docs/WYMAGANIA-CCGS-UE-AAA.md` (plugin allowlist and EXP risk rule).
<!-- skill-contract:end -->
