---
name: ue-learning-agents-inference-perf
description: "MUST use when official Learning Agents inference time or per-step budgets are set or checked (wall-clock around ULearningAgentsPolicy::RunInference, step count, multi-agent cost). Complements ue-frame-budget-gates."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [performance-analyst, ai-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Learning Agents plugin trees of the installed 5.7.4 and 5.8.4 engines, plus Epic's versioned documentation. No text was copied from unlicensed skill collections or third-party ML-Agents ports. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Performance (inference budgets for official Learning Agents policies).

# Inference performance budgets

Budgets for this skill are written numbers: a minimum inference `steps` count (so the sample is long enough) and a maximum `time_ms` (wall-clock around the inference calls, or average milliseconds per step if that is the written budget). Count steps from the same path as `ue-learning-agents-inference` (`ULearningAgentsPolicy::RunInference`, or the encode/evaluate/decode sequence). If more than one agent is registered on `ULearningAgentsManager`, write down the agent count (`GetAgentNum`) because cost scales with it.

There is no official Learning Agents CSV profiler switch or a dedicated inference-budget commandlet in the installed 5.7.4 / 5.8.4 trees. Do not invent one. Use wall-clock in the headless script and the `CCGS_LA_INFER` line. Broader frame or Insights captures belong to `ue-frame-budget-gates` / `ue-insights-headless-capture` and may be added as extra evidence, not as a substitute for the step/time line.

`NNERuntimeBasicCpu` is the official Learning Agents dependency. Switching to another official NNE runtime (`NNERuntimeORT`, `NNERuntimeRDG`) changes the budget and needs a sourced project check plus sign-off. On 5.8.4 only, a flow-matching `RunInference` is a different model; do not compare its `time_ms` to a `ULearningAgentsPolicy` budget without saying so. Flow matching is forbidden on 5.7.4.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `ULearningAgentsPolicy::RunInference` as the timed call | available | available |
| `ULearningAgentsManager::GetAgentNum` | available | available |
| Official LA-specific inference budget commandlet or CSV switch | not found | not found |
| `ULearningAgentsFlowMatching::RunInference` | not available | available (5.8-only; separate budget) |

## Proof

Run headless inference via `ue-learning-agents-inference`. The `CCGS_LA_INFER` line must include `steps` and `time_ms`. FAIL if `steps` is below the written minimum, if `time_ms` (or the written per-step budget derived from it) exceeds the threshold, or if the log line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Learning Agents inference time, per-step cost, or agent-count budgets are defined or checked. Do NOT use it for: engine-wide frame budgets or Insights captures (`ue-frame-budget-gates`, `ue-insights-headless-capture`); writing the inference hook itself (`ue-learning-agents-inference`); training throughput (`ue-learning-agents-training`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the policy, the agent count, the minimum `steps`, the maximum `time_ms` or per-step budget, and the NNE runtime in use.
3. Write those budgets down before any timed run. Name the clock (wall-clock around `RunInference` calls).
4. Run the headless proof from `ue-learning-agents-inference` with `-RenderOffScreen` (never `-nullrhi` on 5.7.4). Record `steps`, `time_ms`, and `GetAgentNum`.
5. Compare every captured number to its pre-written budget. Do not mix a flow-matching 5.8 run into a policy budget.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent a Learning Agents inference commandlet or `-csvexit`-style switch to fill this budget.
- NEVER compare 5.8 flow-matching times to a `ULearningAgentsPolicy` budget without labeling them as different.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when `steps` is below the minimum, when `time_ms` exceeds the budget, or when the log line is missing.

### 4. Definition of Done (evidence required)

- Required evidence: the pre-written step minimum and time budget, agent count, the headless command and exit code 0, and the `CCGS_LA_INFER` line with `steps` and `time_ms`.
- FAIL if `steps` is below the minimum, if `time_ms` exceeds the budget, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Step and time budgets were written before the timed run
- [ ] The clock is wall-clock around official `RunInference` (or encode/evaluate/decode)
- [ ] Agent count was recorded
- [ ] The NNE runtime in use was named
- [ ] Flow-matching 5.8 runs were not mixed into a policy budget
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Policy inference and manager agent count are present. No official LA inference-budget commandlet was found. Live timed run was not executed in this staging pass. |
| 5.8.4 | Same measurement path. Flow-matching inference exists and must be budgeted separately. Live timed run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can make `time_ms` look tiny because inference never ran. That is a failed host, not a fast policy.
- 5.8.4: including encoder/policy/decoder plus a denoiser (flow matching) in one number without saying so makes the budget incomparable.
- Both pins: first-call NNE setup can dominate a short run. A budget based on fewer warmup-free steps than the written minimum is not comparable. Measuring `EvaluatePolicy` alone is not the same as measuring `RunInference`.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 Learning Agents trees on 2026-11-17.
- `LearningAgentsPolicy.h`, `LearningAgentsManager.h`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.8
<!-- skill-contract:end -->
