---
name: unreal-ml-agents-policy-inference
description: "UnrealMLAgents without a trainer: inference is not implemented, InferenceOnly falls back to the heuristic, bDeterministicInference is unused; heuristic deployment and action mapping. Use when shipping or testing trained agents."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, gameplay-programmer, technical-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "adapted from the project owner's own UnrealMLAgents skill text; every identifier checked in UnrealMLAgents 1.0.0 source (Apache-2.0) and the upstream trainer; not ported to 5.7"
license: "wlasny_PP"
metadata:
  source_plugins: [UnrealMLAgents]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [ai-programmer, technical-director]
  content_kinds: [cpp, blueprint]
  engine_574: "nie sprawdzone: not ported or installed for 5.7.4 (analysed from the 5.5 build)"
  engine_584: "nie sprawdzone: not ported to 5.8.4"
  trigger_keywords: ["UnrealMLAgents", "inference", "trained model", "HeuristicOnly", "InferenceOnly", "deploy policy"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `UnrealMLAgents`, read-only analysis of `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# UnrealMLAgents: running a policy without the trainer (inference is NOT implemented)

The plugin README and source agree: inference is not implemented. There is no model asset, no ONNX loader and no inference policy class; `BehaviorType` InferenceOnly and Default-without-trainer both end in `UHeuristicPolicy`. A trained network therefore cannot be deployed through this plugin. What can be shipped is the heuristic, and what must be decided is which other runtime will run a trained model. Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## What the plugin contains (read-only analysis)

- `Source/UnrealMLAgents/Private/Policies/BehaviorParameters.cpp` `GeneratePolicy`: `HeuristicOnly` returns the heuristic policy; `Default` returns `URemotePolicy` only when `UAcademy::GetInstance()->IsCommunicatorOn()`, otherwise the heuristic; every other value (including `InferenceOnly`) returns the heuristic.
- `BehaviorParameters.h`: `bDeterministicInference` is declared but never read; `Policies/` contains only `HeuristicPolicy`, `RemotePolicy`, `IPolicy`.
- `Private/Academy.cpp`: when the trainer is missing it logs "Couldn't connect to trainer on port ... Will perform inference instead." - in practice this means heuristic control.
- Action mapping lives in the agent: `OnActionReceived` reads `GetContinuousActions` / `GetDiscreteActions`; `Heuristic(ActionsOut)` writes the same buffers, so one mapping serves trainer and heuristic.
- Keep attribution: any snippet derived from the plugin keeps the Apache-2.0 notice of both `LICENSE` (Stephane Capponi and contributors) and `LICENSE.unity` (Unity Technologies, ML-Agents); the README points to a `NOTICE.md` that is NOT present in the installed folder - fetch it from the upstream repository before redistributing.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | NOT installed for 5.7.4: the plugin exists only in the UE 5.5 Marketplace folder (`<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`, `EngineVersion` 5.5.0, module `UnrealMLAgents` Runtime, `PlatformAllowList` Win64 only) and is absent from the 5.7 port status list, so nothing here was built, loaded or run on 5.7.4 - status "nie sprawdzone (nie przeniesiona na 5.7)". A port must also relink the prebuilt gRPC, protobuf, abseil and re2 static libraries under `Source/ThirdParty` with the 5.7.4 toolchain. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A team asks to "run the trained model" in a build.
- Agents must keep working in a build where no trainer runs.

## When not to use

Training (`unreal-ml-agents-behavior-training`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## Workflow

1. State the fact first: this plugin cannot run a trained network; inference is listed as not implemented and no inference policy exists in the source.
2. For builds without a trainer, set `BehaviorType` to HeuristicOnly explicitly (do not rely on the silent fallback) and make `Heuristic` a deliberate scripted behaviour.
3. Keep action mapping in one place: post-process actions in `OnActionReceived` (clamp continuous values to -1..1, scale to speed or turn rate, map discrete indices to named moves) so heuristic and trainer actions go through the same code.
4. Blending with a heuristic: there is no built-in blend; implement it in `OnActionReceived` (for example weighted mix of the received action and a scripted action) only during training, and log the weight.
5. If a trained network must run in a shipped build, escalate a runtime decision to the technical director (another plugin or engine runtime); do not modify this plugin into an inference engine without a plan.
6. Verify from the terminal: run the game headless without a trainer and confirm in the log the fallback line and the heuristic behaviour (for example goal reached count).

## Prompt templates (adapted, identifiers verified)

| Role | Prompt focus | Output that can be checked |
|---|---|---|
| ai-programmer | "Map discrete outputs 0-4 to Idle/Forward/Back/Left/Right." | one switch in `OnActionReceived` using `GetDiscreteActions(Actions, 0)`; the same mapping drives `Heuristic` |
| ai-programmer | "Clamp continuous output to -1..1 and scale to 600 cm/s." | post-processing in `OnActionReceived`; log of min/max over 1000 steps |
| technical-director | "Run the trained model in the build." | written decision: not possible with this plugin; candidate runtimes listed; no claim of support |

Not in the plugin (from the original recipe): network type, network/model path and batch size settings (no model asset or loader), hybrid continuous+discrete actions (rejected by `FActionSpec`). Trainer `--inference` only runs the Python policy against a connected game; it does not embed a model in Unreal.

Trainer side (verified in the upstream repository, commit 6e09c8d of 2025-09-17, not in the installed plugin folder): Python packages `ueagents` and `ueagents_envs` 1.0.0, Python >=3.10.1 and <=3.10.12, `torch==2.4.1`, `grpcio==1.66.2`, `protobuf==3.20.3`, `onnx==1.15.0`; CLI `ue-agents-learn <config.yaml>` with `--run-id`, `--resume`, `--initialize-from`, `--force`, `--env`, `--base-port`, `--num-envs`, `--no-graphics` (adds `-nullrhi`), `--results-dir`, `--seed`, `--inference`, `--time-scale`, `--target-frame-rate`, `--capture-frame-rate`; the env launcher passes `-mlAgentPort <port>`. NOT installed on this PC (default Python 3.14; no ueagents/torch in `pip list`); nothing was installed.

## Verify

- Headless log without trainer shows the fallback line and the heuristic-driven agents completing the scripted task.
- No build configuration references a model asset from this plugin (none exists).

## Gotchas found in the plugin

- InferenceOnly looks like a working setting but silently uses the heuristic.
- `bDeterministicInference` does nothing.
- An empty `Heuristic` leaves agents idle in builds without a trainer.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [UnrealMLAgents upstream repository (Apache-2.0)](https://github.com/AlanLaboratory/UnrealMLAgents)
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1/` (read-only; never copied into the project)

## Related skills

- `unreal-ml-agents-behavior-training`
- `unreal-ml-agents-environment-setup`
- `ue-learning-agents-vs-unrealmlagents`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an UnrealMLAgents agent must run without the Python trainer, or someone asks to deploy a trained UnrealMLAgents model. Do NOT use it for: Training (`unreal-ml-agents-behavior-training`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Record that inference is unavailable in this plugin and which runtime, if any, was chosen instead.
3. Set HeuristicOnly explicitly for trainer-less builds.
4. Centralise action post-processing in OnActionReceived.
5. Implement and log any heuristic blend only in training runs.
6. Run headless without a trainer and archive the log with the fallback line and behaviour stats.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER claim this plugin runs a trained model; inference is not implemented.
- NEVER ship with BehaviorType Default and rely on the silent heuristic fallback; set HeuristicOnly explicitly.
- NEVER keep separate action mappings for heuristic and trainer paths.
- NEVER claim 5.7.4 or 5.8.4 behaviour before the plugin is ported and run there.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the decision note about inference runtime, the headless log without trainer showing the fallback line and heuristic task statistics, and the build configuration showing HeuristicOnly.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Inference unavailability stated in the design note
- [ ] HeuristicOnly set for trainer-less builds
- [ ] Single action post-processing path
- [ ] Heuristic blend only in training and logged
- [ ] Headless no-trainer run log archived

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
