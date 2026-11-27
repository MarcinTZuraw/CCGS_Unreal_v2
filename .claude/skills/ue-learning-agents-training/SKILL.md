---
name: ue-learning-agents-training
description: "MUST use when official Learning Agents PPO or imitation training is started headless: ULearningAgentsPPOTrainer BeginTraining/ProcessExperience, the Python trainer, ULearningSocketPPOTrainerServerCommandlet; logs episodes and reward."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, engine-programmer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Learning Agents plugin trees of the installed 5.7.4 and 5.8.4 engines, plus Epic's versioned documentation. No text was copied from unlicensed skill collections or third-party ML-Agents ports. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Engineer / tools (PPO training and the official Python trainer process).

# Official Learning Agents training

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Runtime PPO training uses `ULearningAgentsPPOTrainer` (`MakePPOTrainer`, `BeginTraining`, `EndTraining`, `ProcessExperience`, `IsTraining`, `HasTrainingFailed`, `GetEpisodeStepNum`). Those methods exist on both 5.7.4 and 5.8.4. Imitation from recordings is `ULearningAgentsImitationTrainer` (`BeginTraining` with a `ULearningAgentsRecording`, `IterateTraining`) and is covered in more detail by `ue-learning-agents-recording-imitation`.

The Python trainer is an external process launched by official communicator helpers (`FLearningAgentsCommunicator::MakeSharedMemoryTrainingProcess`, `MakeSocketCommunicator`) or by the editor commandlet `ULearningSocketPPOTrainerServerCommandlet` (`-run=LearningSocketPPOTrainerServerCommandlet`). The commandlet `Main` is compiled under `WITH_EDITOR` on both pins. Its parameter names, as parsed in official source, include `PythonExecutiblePath` (this spelling), `PythonContentPath`, `IntermediatePath`, `IpAddress`, `Port`, and `LogSettings` (`Normal` or `Silent`). On 5.8.4 only, the commandlet also reads `NneCpuPath`.

The Python module name is pin-specific:

- 5.7.4: the commandlet and the default `FLearningAgentsTrainerProcessSettings::TrainerFileName` use `learning_agents.train_ppo`. `GetPythonContentPath` returns `Engine/Plugins/Experimental/LearningAgents/Content/Python/`.
- 5.8.4: the PPO commandlet uses `learning_core.train_ppo`. `GetPythonContentPath` returns `Engine/Plugins/Experimental/LearningCore/Content/Python/`. The default `TrainerFileName` on `FLearningAgentsTrainerProcessSettings` is `learning_core.train_behavior_cloning` (imitation/behavior cloning), not the PPO module — do not assume the struct default is PPO on this pin.

`ULearningAgentsFlowMatchingTrainer` exists only on 5.8.4 and is forbidden on 5.7.4.

Editor-only actors (`ALearningAgentsImitationTrainerEditor`, and on 5.8.4 `ALearningAgentsTrainerEditorBase`) expose `SetupTraining` / `StartTraining` / `StopTraining` for the editor UI. Those are not the headless proof API; use `BeginTraining` / `ProcessExperience` or the commandlet.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `ULearningAgentsPPOTrainer` `BeginTraining`, `ProcessExperience`, `HasTrainingFailed` | available | available |
| `ULearningSocketPPOTrainerServerCommandlet` and params including `PythonExecutiblePath` | available (`WITH_EDITOR`) | available (`WITH_EDITOR`); also `NneCpuPath` |
| Python module `learning_agents.train_ppo` | available (commandlet default) | not used by the official PPO commandlet |
| Python module `learning_core.train_ppo` | not found in this plugin tree | available (PPO commandlet default) |
| `ULearningAgentsFlowMatchingTrainer` | not available | available (5.8-only) |

## Proof

Write a minimum episode count and a reward threshold before launch. On 5.7.4 use `-RenderOffScreen` and NEVER `-nullrhi`. Start the official trainer process (commandlet or communicator) with the pin-correct Python module, then run the Unreal side so `ProcessExperience` runs. Print:

`CCGS_LA_TRAIN pin=<5.7.4|5.8.4> episodes=<int> reward=<float> time_ms=<int> failed=<0|1>`

FAIL if `failed=1`, if `HasTrainingFailed()` is true, if `episodes` is below the written minimum, if a reward threshold was set and `reward` is below it, or if the log line is missing.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Learning Agents PPO training is configured or started, when the Python trainer process or `ULearningSocketPPOTrainerServerCommandlet` is launched, or when a headless `CCGS_LA_TRAIN` proof is required. Do NOT use it for: schema authoring (`ue-learning-agents-interactor`); reward formula details (`ue-learning-agents-rewards-completions`); deploying a finished policy (`ue-learning-agents-inference`); a third-party trainer (`ue-learning-agents-vs-unrealmlagents`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the map, the PPO trainer, the communicator mode (shared memory or socket), the episode minimum, the reward threshold, and whether the commandlet may run.
3. Confirm official plugins on this pin (`LearningAgents`; on 5.8.4 also `LearningCore`). Enable only after sign-off, a lock, and "May I write this to [path]?".
4. Select the pin-correct Python module and content path (`learning_agents.train_ppo` + LearningAgents Content/Python on 5.7.4; `learning_core.train_ppo` + LearningCore Content/Python on 5.8.4). Do not copy the 5.8 `TrainerFileName` default onto a PPO run without checking it.
5. Write the episode minimum and reward threshold down, then launch the trainer process and the Unreal experience loop (`BeginTraining`, `ProcessExperience`) via `UnrealEditor-Cmd` with `-unattended -nosplash -stdout -UTF8Output -RenderOffScreen`. On 5.7.4 NEVER add `-nullrhi`. If using the commandlet, pass official parameter names including `PythonExecutiblePath` as spelled in source. On 5.8.4, `NneCpuPath` may be passed; it is not available as a commandlet param on 5.7.4.
6. Capture `CCGS_LA_TRAIN` and produce every Definition-of-Done item in section 4.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call `ULearningAgentsFlowMatchingTrainer` on 5.7.4.
- NEVER use `learning_core.train_ppo` as the 5.7.4 commandlet default, or `learning_agents.train_ppo` as the 5.8.4 commandlet default, without a sourced override.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when `HasTrainingFailed` is true, when episodes or reward miss the written thresholds, or when the log line is missing.

### 4. Definition of Done (evidence required)

- Required evidence: the exact `UnrealEditor-Cmd` and/or commandlet line, exit codes, the pin-correct Python module name, the pre-written thresholds, and the `CCGS_LA_TRAIN` line with `episodes`, `reward`, `time_ms`, and `failed`.
- FAIL if the process exits non-zero (unless a documented non-zero is itself the fail signal), if `failed=1`, if episodes or reward miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Pin-correct Python module and Content/Python path were used
- [ ] Episode minimum and reward threshold were written before launch
- [ ] Runtime API was `BeginTraining` / `ProcessExperience`, not only the editor StartTraining button
- [ ] Commandlet parameter `PythonExecutiblePath` kept the official spelling
- [ ] `NneCpuPath` was not passed on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen` and not `-nullrhi`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PPO trainer, socket commandlet (`learning_agents.train_ppo`), and LearningAgents Content/Python path present. Commandlet is `WITH_EDITOR`. Live training run was not executed in this staging pass. |
| 5.8.4 | Same runtime trainer API. Commandlet uses `learning_core.train_ppo`, LearningCore Content/Python, and optional `NneCpuPath`. Flow-matching trainer is 5.8-only and is not the default PPO path. Live training run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: pointing PythonContentPath at LearningCore will fail; that plugin is not there. `-nullrhi` can abort before the trainer starts. The official param is `PythonExecutiblePath`, not a guessed "Executable" spelling.
- 5.8.4: `FLearningAgentsTrainerProcessSettings::TrainerFileName` defaults to `learning_core.train_behavior_cloning`. A PPO run must use `learning_core.train_ppo` (as the PPO commandlet does) unless a sourced override is written down. `NneCpuPath` is not a 5.7 parameter.
- Both pins: the commandlet only runs the trainer *server* (`WITH_EDITOR`). It is not a complete game loop. `ProcessExperience` still has to run on the Unreal side. Editor `StartTraining` on the imitation editor actor is not a substitute for this headless proof.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 Learning Agents / LearningCore trees on 2026-11-17.
- `LearningAgentsPPOTrainer.h`, `LearningAgentsCommunicator.h`, `LearningAgentsTrainer.h`
- `LearningTraining/Private/LearningPPOTrainer.cpp` (`ULearningSocketPPOTrainerServerCommandlet::Main`)
- `LearningTraining/Private/LearningTrainer.cpp` (`GetPythonContentPath`)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.8
<!-- skill-contract:end -->
