---
name: ue-learning-agents-rewards-completions
description: "MUST use when official Learning Agents rewards or completions are designed or gathered (GatherAgentReward/GatherAgentCompletion on ULearningAgentsTrainingEnvironment, ULearningAgentsRewards, ELearningAgentsCompletion)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, game-designer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Learning Agents plugin trees of the installed 5.7.4 and 5.8.4 engines, plus Epic's versioned documentation. No text was copied from unlicensed skill collections or third-party ML-Agents ports. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer (reward and completion design for official Learning Agents).

# Rewards and episode completions

Rewards and completions are gathered by `ULearningAgentsTrainingEnvironment` (`SetupTrainingEnvironment`, `GatherAgentReward` / `GatherAgentRewards`, `GatherAgentCompletion` / `GatherAgentCompletions`, `GatherRewards`, `GatherCompletions`, `ResetAgentEpisode` / `ResetAgentEpisodes`). After a gather you can read `HasReward`, `GetReward`, `HasCompletion`, `GetCompletion`, and `GetEpisodeTime`. These exist on both 5.7.4 and 5.8.4.

The completion enum `ELearningAgentsCompletion` has three values on both pins: `Running` (episode still going), `Truncation` (episode ended in progress; the critic estimates remaining return), and `Termination` (episode ended and future reward is expected to be zero). Helpers on `ULearningAgentsCompletions` include `IsCompletionRunning`, `IsCompletionCompleted`, `IsCompletionTruncation`, `IsCompletionTermination`, `CompletionOr` / `CompletionAnd` / `CompletionNot`, `MakeCompletion`, and location helpers such as `MakeCompletionOnLocationDifferenceBelowThreshold` and `MakeCompletionOnLocationOutsideBounds`. Confirm each helper in this pin's header.

Reward helpers live on `ULearningAgentsRewards`, including `MakeReward` and `MakeRewardFromVelocityAlongSpline`. Do not invent additional MakeReward* names; if a helper is not in the header, report NOT SOURCEABLE.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `ULearningAgentsTrainingEnvironment` gather/reset/get reward and completion API | available | available |
| `ELearningAgentsCompletion` (`Running`, `Truncation`, `Termination`) | available | available |
| `ULearningAgentsRewards::MakeReward`, `MakeRewardFromVelocityAlongSpline` | available | available |
| `ULearningAgentsCompletions` logic and location helpers listed above | available | available |

## Proof

Train or run a short headless session via `ue-learning-agents-training` after the reward and completion functions are in place. The `CCGS_LA_TRAIN` line must include `reward` and `episodes`. FAIL if the written reward threshold is missed, if required completions never fire when a termination case was set up to occur, or if `GetReward` was never gathered. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Learning Agents rewards or episode completions are designed, implemented, or checked. Do NOT use it for: launching the Python trainer (`ue-learning-agents-training`); observation/action schema (`ue-learning-agents-interactor`); a third-party reward-design skill (`ue-learning-agents-vs-unrealmlagents`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the training environment class, the intended reward terms, the completion conditions, and the reward threshold for the proof.
3. Implement gathers on `ULearningAgentsTrainingEnvironment`. Use only `ULearningAgentsRewards` / `ULearningAgentsCompletions` helpers present on this pin. Map end-of-episode cases to `Termination` vs `Truncation` explicitly.
4. Write the reward threshold (and any required completion that must occur in the proof) before launch.
5. Run the headless training proof from `ue-learning-agents-training`. Confirm `GatherRewards` / `GatherCompletions` ran and that `CCGS_LA_TRAIN` includes `reward` and `episodes`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent a `MakeReward*` or completion helper that is not in this pin's header.
- NEVER treat `Truncation` and `Termination` as interchangeable.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the reward threshold is missed or when required gathers did not run.

### 4. Definition of Done (evidence required)

- Required evidence: the environment class, the reward and completion helpers used, the pre-written reward threshold, and a `CCGS_LA_TRAIN` line with `reward` and `episodes`.
- FAIL if the threshold is missed, if gathers did not run, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Reward terms are implemented on `ULearningAgentsTrainingEnvironment`, not ad-hoc beside it
- [ ] Each episode end is `Termination` or `Truncation` on purpose
- [ ] Helpers were confirmed in this pin's headers
- [ ] Reward threshold was written before the run
- [ ] `CCGS_LA_TRAIN` includes a gathered `reward`
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Training environment, reward helpers, completion enum and helpers present. Live training with these gathers was not run in this staging pass. |
| 5.8.4 | The same official types and helpers are present. Live training with these gathers was not run in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort before any reward is gathered, which looks like a zero-reward policy failure.
- 5.8.4: do not import a 5.9 or unofficial completion mode. The three enum values are the same as 5.7.4. 5.9 features are not available on the pinned engines.
- Both pins: `GetReward` is valid only after a successful gather (`HasReward`). Calling it on an agent that was reset mid-loop without a new gather is not a measurement. `MakeRewardFromVelocityAlongSpline` needs a real `USplineComponent`; a missing spline is not a zero reward, it is a setup error.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 Learning Agents trees on 2026-11-17.
- `LearningAgentsTrainingEnvironment.h`, `LearningAgentsRewards.h`, `LearningAgentsCompletions.h`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.8
<!-- skill-contract:end -->
