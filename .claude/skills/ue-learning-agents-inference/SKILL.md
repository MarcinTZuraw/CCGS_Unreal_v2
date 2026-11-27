---
name: ue-learning-agents-inference
description: "MUST use when a trained official Learning Agents policy is loaded and run at inference (ULearningAgentsPolicy::RunInference, encoder/policy/decoder network assets, NNERuntimeBasicCpu); logs step count, FAIL below a minimum."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, engine-programmer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Learning Agents plugin trees of the installed 5.7.4 and 5.8.4 engines, plus Epic's versioned documentation. No text was copied from unlicensed skill collections or third-party ML-Agents ports. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Engineer / gameplay (deploying a trained policy). Official NNE path only.

# Policy inference and NNE deploy

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

A trained policy is `ULearningAgentsPolicy`. After `MakePolicy` / `SetupPolicy` (manager + interactor + network assets), inference is `EncodeObservations`, `EvaluatePolicy`, `DecodeAndSampleActions`, or the combined `RunInference` (optional `ActionNoiseScale`, default 1.0). Network assets are `ULearningAgentsNeuralNetwork`; the policy exposes `GetEncoderNetworkAsset`, `GetPolicyNetworkAsset`, and `GetDecoderNetworkAsset`. Load/save helpers on the network object include `LoadNetworkFromSnapshot`, `SaveNetworkToSnapshot`, `LoadNetworkFromAsset`, `SaveNetworkToAsset`, and `ResetNetwork`. All of these exist on both 5.7.4 and 5.8.4.

The official Learning Agents plugin depends on `NNERuntimeBasicCpu` (Experimental, `EnabledByDefault` false on both pins). The engine NNE module lives at `Engine/Source/Runtime/NNE`. Other NNE runtimes exist (`NNERuntimeORT` is Beta and not enabled by default; `NNERuntimeRDG` is Experimental and not enabled by default) but are not Learning Agents plugin dependencies. Do not require them unless a sourced check on this pin says the project actually uses that runtime. On 5.8.4, training-process settings can override an NNE CPU content path (`GetNneCpuContentPath`, command-line `NneCpuPath` / `LearningAgentsNneCpuPath`); those overrides are not present as official commandlet parameters on 5.7.4.

`ULearningAgentsFlowMatching` (`RunInference`, `GetDenoiserNetworkAsset`) exists only on 5.8.4 and is forbidden on 5.7.4. Do not load a flow-matching network into `ULearningAgentsPolicy` without a sourced check.

A controller (`ULearningAgentsController`, `RunController`) can supply actions without a trained policy (for heuristics or recording). That is not inference proof.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `ULearningAgentsPolicy::RunInference`, `EncodeObservations`, `EvaluatePolicy`, `DecodeAndSampleActions` | available | available |
| `ULearningAgentsNeuralNetwork` load/save snapshot and asset | available | available |
| Plugin `NNERuntimeBasicCpu` (Experimental, `EnabledByDefault` false) | available (Learning Agents dependency) | available (dependency) |
| `ULearningAgentsFlowMatching`, `GetDenoiserNetworkAsset` | not available | available (5.8-only) |
| Command-line `NneCpuPath` / `LearningAgentsNneCpuPath` | not found as official commandlet params | available on the 5.8 training/commandlet path |

## Proof

Load the trained networks, call `RunInference` (or the encode/evaluate/decode sequence) for a written minimum number of steps on `UnrealEditor-Cmd` with `-RenderOffScreen` (never `-nullrhi` on 5.7.4). Print:

`CCGS_LA_INFER pin=<5.7.4|5.8.4> steps=<int> time_ms=<int>`

FAIL if `steps` is below the minimum, if inference did not run, or if the log line is missing.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a trained official Learning Agents policy is loaded, packaged, or run at inference, including NNE runtime selection for that policy. Do NOT use it for: starting PPO training (`ue-learning-agents-training`); measuring inference time budgets (`ue-learning-agents-inference-perf`); Behavior Tree NPC setup without a policy (`ue-behavior-trees`); a third-party policy format (`ue-learning-agents-vs-unrealmlagents`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the policy, the network assets or snapshot files, the interactor, the NNE runtime actually required, and the minimum inference step count.
3. Confirm official `LearningAgents` (and on 5.8.4 `LearningCore`) and `NNERuntimeBasicCpu` on this pin. Enable Experimental plugins only after sign-off, a lock, and "May I write this to [path]?".
4. Load encoder/policy/decoder assets through `ULearningAgentsNeuralNetwork` into `ULearningAgentsPolicy`. Confirm the interactor compatibility hash still matches. Do not use `ULearningAgentsFlowMatching` on 5.7.4.
5. Write the minimum `steps` threshold, then run `RunInference` (or encode/evaluate/decode) headless on `UnrealEditor-Cmd` with `-RenderOffScreen`. On 5.7.4 NEVER pass `-nullrhi`.
6. Capture `CCGS_LA_INFER` and produce every Definition-of-Done item in section 4.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER run `ULearningAgentsFlowMatching` on 5.7.4.
- NEVER require `NNERuntimeORT` or `NNERuntimeRDG` unless a sourced project check shows they are in use.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when `steps` is below the minimum or the log line is missing.

### 4. Definition of Done (evidence required)

- Required evidence: the policy and network assets, the runtime used (`NNERuntimeBasicCpu` unless another official runtime is sourced), the pre-written step minimum, the headless command and exit code 0, and the `CCGS_LA_INFER` line with `steps` and `time_ms`.
- FAIL if inference did not run, if `steps` is below the minimum, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Networks were loaded through official `ULearningAgentsNeuralNetwork` APIs
- [ ] Interactor compatibility hash still matches the trained schema
- [ ] `RunInference` (or encode/evaluate/decode) is what was measured
- [ ] `NNERuntimeBasicCpu` was present; extra NNE runtimes were not silently required
- [ ] Step minimum was written before the run
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Policy `RunInference`, neural-network load/save, and `NNERuntimeBasicCpu` dependency are present. Flow matching is absent. Live inference run was not executed in this staging pass. |
| 5.8.4 | Same policy inference API, plus 5.8-only `ULearningAgentsFlowMatching` and optional `NneCpuPath`. Live inference run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort before any inference step is counted. There is no official commandlet `NneCpuPath` on this pin.
- 5.8.4: `GetDenoiserNetworkAsset` belongs to flow matching, not `ULearningAgentsPolicy`. Do not pass `NneCpuPath` as if it existed on 5.7.4.
- Both pins: `DecodeAndSampleActions` with a non-zero `ActionNoiseScale` is not a deterministic deploy. For shipping inference, write down the noise scale actually used (often 0). `ULearningAgentsController::RunController` is not policy inference.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 Learning Agents and NNE runtime plugin trees on 2026-11-17.
- `LearningAgentsPolicy.h`, `LearningAgentsNeuralNetwork.h`
- Official plugin dependency `NNERuntimeBasicCpu`; engine module `Engine/Source/Runtime/NNE`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/neural-network-engine-overview-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/neural-network-engine-overview-in-unreal-engine?application_version=5.8
<!-- skill-contract:end -->
