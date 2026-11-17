---
name: unreal-ml-agents-environment-setup
description: "Set up an UnrealMLAgents training environment: UAcademy singleton ticking once per frame, -mlAgentPort (default 5004), reset/quit commands, episode end and the unwired MaxStep. Use when a level is prepared for UnrealMLAgents RL training."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, gameplay-programmer, tools-programmer, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "adapted from the project owner's own UnrealMLAgents skill text; every identifier checked in UnrealMLAgents 1.0.0 source (Apache-2.0) and the upstream trainer; not ported to 5.7"
license: "wlasny_PP"
metadata:
  source_plugins: [UnrealMLAgents]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [ai-programmer, tools-programmer]
  content_kinds: [cpp, blueprint, config, python]
  engine_574: "nie sprawdzone: not ported or installed for 5.7.4 (analysed from the 5.5 build)"
  engine_584: "nie sprawdzone: not ported to 5.8.4"
  trigger_keywords: ["UnrealMLAgents", "UAcademy", "mlAgentPort", "episode reset", "MaxStep", "training environment"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `UnrealMLAgents`, read-only analysis of `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# UnrealMLAgents: environment setup (UAcademy singleton, port, reset, episode length, step rate)

UnrealMLAgents ports the Unity ML-Agents runtime to Unreal C++. The environment side is small: one `UAcademy` object that steps every agent once per engine tick and talks gRPC to an external Python trainer. Several Unity features that people expect (environment parameters, time-scale control, observation normalisation) are not in this source and must not be assumed. Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## What the plugin contains (read-only analysis)

- `Source/UnrealMLAgents/Public/UnrealMLAgents/Academy.h`: `UAcademy : UObject, FTickableGameObject`, singleton via `GetInstance()` (created lazily, `AddToRoot`), counters `StepCount`, `EpisodeCount`, `TotalStepCount`, delegates `OnAgentPreStep`, `OnAgentIncrementStep`, `OnAgentSendState`, `OnDecideAction`, `OnAgentAct`, `OnAgentForceReset`, `OnEnvironmentReset`, `OnDestroyAction`; `Port = 5004`, command-line flag `mlAgentPort=`.
- `Private/Academy.cpp`: `Tick` calls `EnvironmentStep()` every engine frame (no fixed step, no time-scale or capture-frame-rate control); the first step forces `ForcedFullReset()`; trainer RESET calls `ForcedFullReset`, QUIT calls `FGenericPlatformMisc::RequestExit(false)`; the trainer seed goes to `FMath::SRandInit`; failure to connect logs "Couldn't connect to trainer on port ... Will perform inference instead." and continues without a communicator; disposal on `FCoreDelegates::OnExit` and, in editor, `EndPIE`.
- `Private/Agent.cpp`: episode ends through `EndEpisode()` (DoneCalled) or `EpisodeInterrupted()` (reported as max-step); automatic timeout only if `UAgent::MaxStep > 0`, but `UAgent::MaxStep` is a plain `UPROPERTY()` that nothing in the source assigns - `UBehaviorParameters::MaxStep` (editable) is NOT copied to it.
- Not present in this source: environment parameters / side channels (no curriculum values sent from the trainer), time scaling, observation normalisation, condition-based reset helpers - these are trainer-side or own code.
- Communication: gRPC client to `localhost:<port>` (`Private/Communicator/RpcCommunicator.cpp`), protocol objects under `Source/UnrealMLAgents/Grpc/ueagents_envs/communicator_objects` (commands STEP, RESET, QUIT). Keep attribution: any snippet derived from the plugin keeps the Apache-2.0 notice of both `LICENSE` (Stephane Capponi and contributors) and `LICENSE.unity` (Unity Technologies, ML-Agents); the README points to a `NOTICE.md` that is NOT present in the installed folder - fetch it from the upstream repository before redistributing.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | NOT installed for 5.7.4: the plugin exists only in the UE 5.5 Marketplace folder (`<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`, `EngineVersion` 5.5.0, module `UnrealMLAgents` Runtime, `PlatformAllowList` Win64 only) and is absent from the 5.7 port status list, so nothing here was built, loaded or run on 5.7.4 - status "nie sprawdzone (nie przeniesiona na 5.7)". A port must also relink the prebuilt gRPC, protobuf, abseil and re2 static libraries under `Source/ThirdParty` with the 5.7.4 toolchain. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A level is turned into a training arena for UnrealMLAgents agents.
- Several parallel training instances must run on different ports.

## When not to use

Designing rewards and curricula (`unreal-ml-agents-behavior-training`), sensors (`unreal-ml-agents-sensors-observations`), running a trained model (`unreal-ml-agents-policy-inference`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## Workflow

1. Confirm the plugin is actually ported and enabled for the active pin; on 5.7.4 it is not installed (see the pin table), so the first task is a port, not a level.
2. Decide the step rate: because the Academy steps once per rendered frame, lock it for training with a fixed frame rate (`t.MaxFPS` or a fixed-timestep setting of the project) and log the value; never compare runs made at different frame rates.
3. Give each training instance its own port with `-mlAgentPort=<n>` on the command line and record which trainer listens on which port.
4. Implement episode length yourself: count steps in the agent and call `EpisodeInterrupted()` at your limit (or set `UAgent::MaxStep` from a C++ subclass); setting `MaxStep` on Behavior Parameters alone has no effect in this source.
5. Implement reset in `OnEpisodeBegin` (agent) and bind `OnEnvironmentReset` for arena-wide resets (respawn targets, randomise layout using `FMath::SRand` so the trainer seed applies).
6. Treat curriculum values, time scale and normalisation as unavailable from the trainer: put arena difficulty into own config read at reset, and normalise observations in your own code.
7. Run headless from the terminal and keep the log: the Academy port line, the absence of the "Couldn't connect" fallback line, and episode counts.

## Prompt templates (adapted, identifiers verified)

| Role | Prompt focus | Output that can be checked |
|---|---|---|
| ai-programmer | "Reset the arena when the agent falls below Z -500 or after 500 steps." | `EpisodeInterrupted()` at own step counter 500; `EndEpisode()` on fall; log line per reset with reason |
| tools-programmer | "Run 4 training instances in parallel." | `ue-agents-learn cfg.yaml --run-id=<id> --env=<packaged exe> --num-envs=4 --base-port=5005 --no-graphics`; each instance log shows its `mlAgentPort` |
| qa-lead | "Prove that the timeout fires." | headless log: EpisodeCount increments every 500 steps with no trainer-side errors |

Not in the plugin (from the original recipe): Academy subclass overrides (the Academy is a fixed singleton; extend through its delegates), `EnvironmentParameters` / side channels (upstream NOTICE: SideChannel not ported), Academy-level `maxStep` (only `UAgent::MaxStep`, unwired), time scale (trainer `--time-scale` / `--capture-frame-rate` travel over the unported engine-config side channel, so the Unreal side ignores them), observation normalisation wrapper (trainer setting `network_settings.normalize` in the YAML is trainer-side and works; the plugin does nothing).

Trainer side (verified in the upstream repository, commit 6e09c8d of 2025-09-17, not in the installed plugin folder): Python packages `ueagents` and `ueagents_envs` 1.0.0, Python >=3.10.1 and <=3.10.12, `torch==2.4.1`, `grpcio==1.66.2`, `protobuf==3.20.3`, `onnx==1.15.0`; CLI `ue-agents-learn <config.yaml>` with `--run-id`, `--resume`, `--initialize-from`, `--force`, `--env`, `--base-port`, `--num-envs`, `--no-graphics` (adds `-nullrhi`), `--results-dir`, `--seed`, `--inference`, `--time-scale`, `--target-frame-rate`, `--capture-frame-rate`; the env launcher passes `-mlAgentPort <port>`. NOT installed on this PC (default Python 3.14; no ueagents/torch in `pip list`); nothing was installed.

## Verify

- Log contains "Using custom mlAgentPort: <n>" (or the default 5004 line) and no "Couldn't connect to trainer" line while the trainer runs.
- EpisodeCount rises at the expected rate for your step limit and frame rate.

## Gotchas found in the plugin

- `UBehaviorParameters::MaxStep` is never copied into `UAgent::MaxStep`; episodes never time out unless you end them.
- Without a trainer the Academy silently falls back to heuristic control and the game still runs - a missing trainer looks like a working level.
- Step rate depends on frame rate; a slower GPU means fewer decisions per second of game time.
- The Academy is rooted and disposed on PIE end; leaking it across PIE sessions is avoided only through that delegate.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [UnrealMLAgents upstream repository (Apache-2.0)](https://github.com/AlanLaboratory/UnrealMLAgents)
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1/` (read-only; never copied into the project)

## Related skills

- `ue-automation-tests`
- `ue-behavior-trees`
- `ue-learning-agents-vs-unrealmlagents`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a level or project is prepared for reinforcement-learning training with the UnrealMLAgents plugin. Do NOT use it for: Designing rewards and curricula (`unreal-ml-agents-behavior-training`), sensors (`unreal-ml-agents-sensors-observations`), running a trained model (`unreal-ml-agents-policy-inference`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Record pin, port status of the plugin, and the project frame-rate setting used for training.
3. Assign one `-mlAgentPort` per instance and pair it with a trainer process.
4. Implement own episode limit via `EpisodeInterrupted()` or a C++ `MaxStep` assignment.
5. Implement agent and arena reset with seeded randomness.
6. Keep difficulty and normalisation in own code, documented next to the trainer config.
7. Launch headless and archive the log with the port and connection lines.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER assume Unity ML-Agents features (environment parameters, time scale, normalisation) exist in this plugin; the source has none of them.
- NEVER treat a run without the trainer connection line as a training run; it is heuristic play.
- NEVER redistribute plugin-derived code without both licence notices (`LICENSE`, `LICENSE.unity`).
- NEVER claim the plugin works on 5.7.4 or 5.8.4 before it is ported and run there.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the headless launch command with `-mlAgentPort`, the Unreal log showing the Academy port line without the connect-failure line, the trainer console log for the same run, and the measured frame rate used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin ported and enabled on the active pin
- [ ] Fixed frame rate recorded for training
- [ ] One port per instance documented
- [ ] Own episode limit implemented and observed in the log
- [ ] No reliance on missing Unity features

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
