---
name: ue-learning-agents-npc-bots
description: "MUST use when an NPC or player-bot is driven by an official Learning Agents policy (manager, interactor, policy inference hooked to a pawn or AI controller). Complements ue-behavior-trees and ue-mass-ai."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, gameplay-programmer, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Learning Agents plugin trees of the installed 5.7.4 and 5.8.4 engines, plus Epic's versioned documentation. No text was copied from unlicensed skill collections or third-party ML-Agents ports. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** AI / gameplay (NPC and player-bot use of official Learning Agents).

# NPC and player-bot use

A pawn or bot is an agent object registered on `ULearningAgentsManager` (`AddAgent`, `RequestAddAgent`, `RemoveAgent`, `ResetAgent`, `HasAgent`, `GetAgent`, `GetAgentNum`, `SetMaxAgentNum`). Listeners such as the interactor and policy are added with `AddListener`. These APIs exist on both 5.7.4 and 5.8.4.

Each tick (or trained interval) the bot should: gather observations on the interactor, run `ULearningAgentsPolicy::RunInference`, then `PerformActions` so the decoded action moves the pawn. Training a new bot still belongs to `ue-learning-agents-training` or `ue-learning-agents-recording-imitation`. This skill is the hook-up and a runtime inference proof on the possessed pawn.

Official gym helpers (`ALearningAgentsGymBase`, `ALearningAgentsGymSimple`, `ALearningAgentsGymsManager`) exist on both pins as training-environment actors. They are optional. Use them only after confirming the header on this pin; they are not required to drive a single NPC.

Do not replace a Behavior Tree or Mass AI crowd with a Learning Agents policy unless that swap was approved. Use `ue-behavior-trees` / `ue-mass-ai` when those systems are the actual AI. A heuristic during recording can use `ULearningAgentsController::RunController`; that is not a deployed policy.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `ULearningAgentsManager` add/remove/reset/get agent | available | available |
| `ULearningAgentsPolicy::RunInference` plus interactor gather/perform | available | available |
| `ALearningAgentsGymBase`, `ALearningAgentsGymSimple`, `ALearningAgentsGymsManager` | available | available |
| `ULearningAgentsController::RunController` | available | available |

## Proof

Possess or register at least one pawn, run headless inference for a written minimum step count, and log `CCGS_LA_INFER` with `steps`. FAIL if the agent was never added to the manager, if inference did not run, or if `steps` is below the minimum. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an NPC or player-bot is driven by an official Learning Agents policy (manager registration, observe-infer-act loop on a pawn). Do NOT use it for: authoring the schema (`ue-learning-agents-interactor`); training the policy (`ue-learning-agents-training`); Behavior Trees, StateTree, or Mass crowds (`ue-behavior-trees`, `ue-mass-ai`); engine-neutral AI design (`disc-game-ai`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the pawn or bot class, the manager, the trained policy assets, how input is applied, and the minimum inference steps.
3. Confirm official plugins on this pin and that a trained policy already exists (or will be produced by the training/imitation skills first). Enable Experimental plugins only after sign-off, a lock, and "May I write this to [path]?".
4. Register the pawn with `ULearningAgentsManager::AddAgent` (or `RequestAddAgent`). Hook gather -> `RunInference` -> `PerformActions`. Do not pretend `RunController` is a trained policy.
5. Run the headless inference proof from `ue-learning-agents-inference` on that pawn. Log `CCGS_LA_INFER` with `steps`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER treat `ULearningAgentsController::RunController` as deployed policy inference.
- NEVER silently replace Behavior Tree or Mass AI with a policy without approval.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the pawn was not added to the manager or when `steps` is below the minimum.

### 4. Definition of Done (evidence required)

- Required evidence: the pawn/agent class, the manager add-agent call, the policy used, the headless command, and a `CCGS_LA_INFER` line with `steps` against the pre-written minimum.
- FAIL if the agent was not registered, if inference did not run, if `steps` is below the minimum, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] The pawn is registered on `ULearningAgentsManager`
- [ ] The tick path is gather -> `RunInference` -> `PerformActions`
- [ ] A trained policy asset is used, not only a heuristic controller
- [ ] BT/Mass replacements were approved when they apply
- [ ] Step minimum was written before the run
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Manager, policy inference, controller, and official gym actors present. Live pawn-inference run was not executed in this staging pass. |
| 5.8.4 | The same hook-up types are present. Live pawn-inference run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort possession or ticking so `AddAgent` appears to work but no steps are inferred.
- 5.8.4: a flow-matching model is not a `ULearningAgentsPolicy`. Hooking the wrong inference object will not drive the pawn.
- Both pins: `SetMaxAgentNum` caps registration; adding past the cap without raising it is not a policy bug. `RequestAddAgent` / `RequestRemoveAgent` are deferred; a proof that inspects `HasAgent` in the same frame may be too early.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 Learning Agents trees on 2026-11-17.
- `LearningAgentsManager.h`, `LearningAgentsPolicy.h`, `LearningAgentsController.h`
- Optional gym headers: `LearningAgentsGym.h`, `LearningAgentsGymSimple.h`, `LearningAgentsGymsManager.h`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.8
<!-- skill-contract:end -->
