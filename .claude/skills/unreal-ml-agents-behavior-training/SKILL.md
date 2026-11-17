---
name: unreal-ml-agents-behavior-training
description: "Train an UnrealMLAgents behaviour: AddReward/SetReward/EndEpisode, DecisionRequester period, action spec (continuous or discrete), reward shaping, own curriculum, external ueagents trainer. Use when a behaviour (e.g. maze navigation) is trained."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, game-designer, systems-designer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "adapted from the project owner's own UnrealMLAgents skill text; every identifier checked in UnrealMLAgents 1.0.0 source (Apache-2.0) and the upstream trainer; not ported to 5.7"
license: "wlasny_PP"
metadata:
  source_plugins: [UnrealMLAgents]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [ai-programmer, game-designer]
  content_kinds: [cpp, blueprint, python, config]
  engine_574: "nie sprawdzone: not ported or installed for 5.7.4 (analysed from the 5.5 build)"
  engine_584: "nie sprawdzone: not ported to 5.8.4"
  trigger_keywords: ["UnrealMLAgents", "reward shaping", "curriculum", "maze navigation", "AddReward", "ueagents trainer"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `UnrealMLAgents`, read-only analysis of `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# UnrealMLAgents: training a behaviour (rewards, episode design, curriculum done by hand, trainer side)

Training happens in an external Python trainer (the plugin authors' `ueagents` / `ueagents_envs` packages, reworked from Unity's `mlagents`) that drives the game over gRPC. The Unreal side defines the agent, its rewards, when it decides and when an episode ends. Curriculum learning has no built-in channel here, so lessons are switched by own code. Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## What the plugin contains (read-only analysis)

- `Source/UnrealMLAgents/Public/UnrealMLAgents/Agent.h` (`UAgent : UActorComponent`): `SetReward`, `AddReward`, `EndEpisode`, `EpisodeInterrupted`, `RequestDecision`, `RequestAction`, events `Initialize`, `CollectObservations`, `OnActionReceived`, `OnEpisodeBegin`, `Heuristic`, `WriteDiscreteActionMask`; helpers `GetDiscreteActions`, `GetContinuousActions`.
- `DecisionRequester.h`: `DecisionPeriod`, `DecisionStep` (checked `< DecisionPeriod`), `bTakeActionsBetweenDecisions`; decision when `AcademyStepCount %% DecisionPeriod == DecisionStep`.
- `Actuators/ActionSpec.h`: `NumContinuousActions`, `BranchSizes`; mixing continuous and discrete actions is rejected ("Action spaces with both continuous and discrete actions are not supported").
- `Policies/BehaviorParameters.h`: `BehaviorName` (sent as `Name?team=<TeamId>`), `TeamId`, `BehaviorType` (`Default` uses the trainer when connected), `BrainParameters`.
- Trainer side: Python packages are not shipped in the plugin folder (only C++ and protocol headers); the README states Python 3.10.11. On this PC the default Python is 3.14 and no `ueagents`/`mlagents`/`torch` package is installed (checked with `pip list`, 2026-11-17) - nothing was installed. Keep attribution: any snippet derived from the plugin keeps the Apache-2.0 notice of both `LICENSE` (Stephane Capponi and contributors) and `LICENSE.unity` (Unity Technologies, ML-Agents); the README points to a `NOTICE.md` that is NOT present in the installed folder - fetch it from the upstream repository before redistributing.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | NOT installed for 5.7.4: the plugin exists only in the UE 5.5 Marketplace folder (`<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`, `EngineVersion` 5.5.0, module `UnrealMLAgents` Runtime, `PlatformAllowList` Win64 only) and is absent from the 5.7 port status list, so nothing here was built, loaded or run on 5.7.4 - status "nie sprawdzone (nie przeniesiona na 5.7)". A port must also relink the prebuilt gRPC, protobuf, abseil and re2 static libraries under `Source/ThirdParty` with the 5.7.4 toolchain. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A behaviour (for example navigating a maze to a goal) is trained with UnrealMLAgents.
- Reward or curriculum design is reviewed after a stalled training run.

## When not to use

Arena plumbing (`unreal-ml-agents-environment-setup`), sensor layout (`unreal-ml-agents-sensors-observations`), running without a trainer (`unreal-ml-agents-policy-inference`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## Workflow

1. Write the task contract: success condition, failure conditions, episode limit in steps, and the target metric (for example success rate over 100 episodes).
2. Choose the action space: all continuous (`NumContinuousActions`) or all discrete (`BranchSizes`), never both; for a maze, one discrete branch of 4-5 moves is usual; use `WriteDiscreteActionMask` to forbid moves into walls.
3. Reward shaping: a terminal +1 with `SetReward` and `EndEpisode()` on success; small per-step penalty (about -1/episode limit) with `AddReward`; optional progress reward proportional to distance gained, capped so the sum stays below the terminal reward; log each component separately.
4. Decisions: add `UDecisionRequester`, set `DecisionPeriod` (for example 5) and keep `bTakeActionsBetweenDecisions` on for smooth movement; remember the period counts frames.
5. Curriculum by hand: keep lessons (maze size, obstacle count) in own config; advance when the logged success rate passes a threshold, by reading a value at `OnEpisodeBegin` - the plugin has no environment-parameter channel.
6. Write a `Heuristic` that drives the agent from input so the arena can be tested without a trainer.
7. Prepare the trainer per the upstream docs in a separate Python 3.10 environment (not on the shared system Python), then run headless: trainer first, then the game with `-mlAgentPort`; keep both logs.

## Prompt templates (adapted, identifiers verified)

| Role | Prompt focus | Output that can be checked |
|---|---|---|
| ai-programmer | "Train an agent to reach the goal in a 10x10 maze." | discrete branch [5], action mask for walls, terminal +1, step penalty -1/500; trainer log mean reward trend over 200k steps |
| game-designer | "Curriculum: 5x5, then 10x10 maze when success > 80%." | own lesson value read at `OnEpisodeBegin`, switch logged with the success rate; NOT the trainer `environment_parameters` YAML block (no side channel in Unreal) |
| qa-lead | "Is the behaviour learned?" | success rate over the last 100 episodes vs the contract, from the trainer summaries |

Not in the plugin (from the original recipe): `BrainType` (here `UBehaviorParameters::BehaviorType`), `SideChannel`, a `RewardFunction` object (rewards are `SetReward`/`AddReward` calls), Unity "Brain configuration files" (the trainer uses a YAML config with `behaviors:` keyed by `BehaviorName`).

Trainer side (verified in the upstream repository, commit 6e09c8d of 2025-09-17, not in the installed plugin folder): Python packages `ueagents` and `ueagents_envs` 1.0.0, Python >=3.10.1 and <=3.10.12, `torch==2.4.1`, `grpcio==1.66.2`, `protobuf==3.20.3`, `onnx==1.15.0`; CLI `ue-agents-learn <config.yaml>` with `--run-id`, `--resume`, `--initialize-from`, `--force`, `--env`, `--base-port`, `--num-envs`, `--no-graphics` (adds `-nullrhi`), `--results-dir`, `--seed`, `--inference`, `--time-scale`, `--target-frame-rate`, `--capture-frame-rate`; the env launcher passes `-mlAgentPort <port>`. NOT installed on this PC (default Python 3.14; no ueagents/torch in `pip list`); nothing was installed.

## Verify

- Trainer log shows mean reward and episode length rising over steps; Unreal log shows the connection on the chosen port.
- Success rate over the last 100 episodes meets the contract value.

## Gotchas found in the plugin

- Per-step penalties larger than the terminal reward teach the agent to end episodes early.
- Without your own episode limit (MaxStep is not wired) a stuck agent never resets.
- Mixed continuous and discrete actions are rejected at spec creation.
- Frame-rate changes alter decisions per second and break comparisons between runs.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [UnrealMLAgents upstream repository (Apache-2.0)](https://github.com/AlanLaboratory/UnrealMLAgents)
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1/` (read-only; never copied into the project)

## Related skills

- `unreal-ml-agents-environment-setup`
- `unreal-ml-agents-sensors-observations`
- `balance-check`
- `ue-learning-agents-vs-unrealmlagents`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a behaviour is trained, or its rewards and curriculum are designed, with the UnrealMLAgents plugin. Do NOT use it for: Arena plumbing (`unreal-ml-agents-environment-setup`), sensor layout (`unreal-ml-agents-sensors-observations`), running without a trainer (`unreal-ml-agents-policy-inference`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the task contract with success metric and episode limit.
3. Fix the action space to all-continuous or all-discrete and add action masks where useful.
4. Implement and separately log reward components with the terminal reward dominant.
5. Configure the decision period and test the heuristic without a trainer.
6. Implement own curriculum switching driven by the logged success rate.
7. Run trainer plus headless game and archive both logs with reward and step statistics.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER install the Python trainer into the shared system Python; use a separate environment and only with approval.
- NEVER report training progress without the trainer log for the same run.
- NEVER mix continuous and discrete actions in one behaviour.
- NEVER claim 5.7.4 or 5.8.4 results before the plugin is ported and run there.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the task contract, the trainer console log with reward and step statistics, the Unreal headless log with the port line, and the success rate over the last 100 episodes compared with the contract.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Task contract with success metric written
- [ ] Action space all-continuous or all-discrete
- [ ] Reward components logged separately
- [ ] Own episode limit and curriculum switch implemented
- [ ] Trainer and Unreal logs archived for the run

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | NOT installed for 5.7.4: the plugin exists only in the UE 5.5 Marketplace folder (`<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`, `EngineVersion` 5.5.0, module `UnrealMLAgents` Runtime, `PlatformAllowList` Win64 only) and is absent from the 5.7 port status list, so nothing here was built, loaded or run on 5.7.4 - status "nie sprawdzone (nie przeniesiona na 5.7)". A port must also relink the prebuilt gRPC, protobuf, abseil and re2 static libraries under `Source/ThirdParty` with the 5.7.4 toolchain. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the analysed snapshot is the 5.5.0 build; before any 5.7.4 use the plugin must be ported (API fixes plus third-party library relink) and every step re-run.
- 5.8.4: nothing is built for 5.8.4; port and re-run every step there; UE 5.8 also needs Windows SDK 10.0.22621 or newer.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) UnrealMLAgents tagged `Apache-2.0`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [UnrealMLAgents upstream repository (Apache-2.0)](https://github.com/AlanLaboratory/UnrealMLAgents)
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
