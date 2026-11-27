---
name: ue-learning-agents-recording-imitation
description: "MUST use when demonstrations are recorded with official Learning Agents (ULearningAgentsRecorder, ULearningAgentsRecording) and used for imitation training (ULearningAgentsImitationTrainer). Complements ue-learning-agents-training."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, gameplay-programmer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Learning Agents plugin trees of the installed 5.7.4 and 5.8.4 engines, plus Epic's versioned documentation. No text was copied from unlicensed skill collections or third-party ML-Agents ports. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Engineer / tools (recording demonstrations and official imitation training).

# Recording demonstrations and imitation training

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Record with `ULearningAgentsRecorder`: `MakeRecorder` / `SetupRecorder` against a manager and interactor, then `BeginRecording`, `AddExperience` each step, and `EndRecording` (or `EndRecordingAndDiscard`). `IsRecording` and `GetRecordingAsset` exist on both pins. The asset type is `ULearningAgentsRecording`, which can report `GetRecordNum`, `GetRecordStepNum`, and per-step observation/action vectors with compatibility hashes.

Imitation uses `ULearningAgentsImitationTrainer` (`MakeImitationTrainer`, `BeginTraining` with the `ULearningAgentsRecording`, `IterateTraining`, `EndTraining`, `IsTraining`, `HasTrainingFailed`). Those methods exist on both 5.7.4 and 5.8.4.

On 5.8.4, `FLearningAgentsTrainerProcessSettings::TrainerFileName` defaults to `learning_core.train_behavior_cloning`. On 5.7.4 that property defaults to `learning_agents.train_ppo`, which is the PPO module — an imitation run on 5.7.4 must set a sourced imitation module name rather than trusting that default. If the imitation Python module name cannot be confirmed in this pin's headers or Content/Python folder, stop with NOT SOURCEABLE; do not guess a filename.

`ULearningAgentsFlowMatchingTrainer` also trains from a `ULearningAgentsRecording` but exists only on 5.8.4. It is forbidden on 5.7.4 and is not the default imitation path unless explicitly requested and sourced.

Editor actors (`ALearningAgentsImitationTrainerEditor`, and on 5.8.4 the base `ALearningAgentsTrainerEditorBase`) provide UI `StartTraining` / `StopTraining`. The headless proof uses the runtime trainer API above, not the editor button.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `ULearningAgentsRecorder` `BeginRecording`, `AddExperience`, `EndRecording` | available | available |
| `ULearningAgentsRecording` `GetRecordNum`, `GetRecordStepNum` | available | available |
| `ULearningAgentsImitationTrainer` `BeginTraining`, `IterateTraining` | available | available |
| `ULearningAgentsFlowMatchingTrainer` | not available | available (5.8-only) |

## Proof

Record at least the written minimum number of steps, then run imitation (`IterateTraining`) headless. Log:

`CCGS_LA_TRAIN pin=<pin> episodes=<int> reward=<float> time_ms=<int> failed=<0|1>`

and also log `records=` / `steps=` from `GetRecordNum` / `GetRecordStepNum` (or include them in the same line). FAIL if recorded steps are below the minimum, if `HasTrainingFailed` is true, or if the log line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Learning Agents recordings are captured from a player or expert, or when `ULearningAgentsImitationTrainer` (or, on 5.8.4 only, an explicitly requested flow-matching trainer) is trained from those recordings. Do NOT use it for: PPO from scratch (`ue-learning-agents-training`); inference of an already trained policy (`ue-learning-agents-inference`); a third-party demo format (`ue-learning-agents-vs-unrealmlagents`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the interactor, the recorder, the recording asset path, the minimum recorded steps, and the imitation settings.
3. Set up `ULearningAgentsRecorder`, `BeginRecording`, call `AddExperience` each captured step, and `EndRecording`. Count steps with `GetRecordNum` / `GetRecordStepNum`.
4. Confirm the imitation Python module on this pin. On 5.7.4 do not leave `TrainerFileName` at the PPO default. On 5.8.4, `learning_core.train_behavior_cloning` may be used only if that file exists under the official LearningCore Content/Python path. If it cannot be confirmed, stop with NOT SOURCEABLE.
5. Run `ULearningAgentsImitationTrainer::BeginTraining` and `IterateTraining` headless (`UnrealEditor-Cmd`, `-RenderOffScreen`, never `-nullrhi` on 5.7.4). Do not use Flow Matching on 5.7.4.
6. Capture the `CCGS_LA_TRAIN` line plus recorded step counts, and produce every Definition-of-Done item in section 4.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER run `ULearningAgentsFlowMatchingTrainer` on 5.7.4.
- NEVER start 5.7.4 imitation with the default `learning_agents.train_ppo` TrainerFileName.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when recorded steps are below the minimum, when training failed, or when the log line is missing.

### 4. Definition of Done (evidence required)

- Required evidence: the recorder commands, `GetRecordNum` / `GetRecordStepNum`, the imitation trainer class, the Python module actually used, and a `CCGS_LA_TRAIN` line with `failed=0` plus the pre-written step minimum.
- FAIL if recorded steps are below the minimum, if `HasTrainingFailed` is true, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Recording started and stopped through `BeginRecording` / `EndRecording`
- [ ] `AddExperience` ran once per captured step
- [ ] Step counts came from `ULearningAgentsRecording`, not a guess
- [ ] The imitation Python module was confirmed on this pin
- [ ] Flow Matching was not used on 5.7.4
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Recorder, recording asset, and imitation trainer present. TrainerFileName default is PPO, not imitation. Live record-and-imitate run was not executed in this staging pass. |
| 5.8.4 | Same recorder/imitation API, plus optional 5.8-only flow-matching trainer. Default TrainerFileName is `learning_core.train_behavior_cloning`. Live run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: leaving the process-settings default points imitation at `learning_agents.train_ppo`. Editor `StartTraining` on `ALearningAgentsImitationTrainerEditor` is not the headless proof. `-nullrhi` can abort a recording session.
- 5.8.4: Flow Matching is a different trainer and a different inference type (`ULearningAgentsFlowMatching`). Do not load a flow-matching network into `ULearningAgentsPolicy::RunInference` without a sourced check.
- Both pins: `EndRecordingAndDiscard` drops the session; do not treat it as a save. Compatibility hashes on stored observation/action vectors must still match the current interactor schema.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 Learning Agents trees on 2026-11-17.
- `LearningAgentsRecorder.h`, `LearningAgentsRecording.h`, `LearningAgentsImitationTrainer.h`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.8
<!-- skill-contract:end -->
