---
name: ue-learning-agents-interactor
description: "MUST use when an official Learning Agents interactor is authored: observation/action schemas (Specify*/Make* on ULearningAgentsObservations/Actions), GatherObservations, PerformActions, compatibility hashes."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, ai-programmer, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Learning Agents plugin trees of the installed 5.7.4 and 5.8.4 engines, plus Epic's versioned documentation. No text was copied from unlicensed skill collections or third-party ML-Agents ports. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Engineer / gameplay (observations and actions schema). Official Epic Learning Agents only.

# Learning Agents interactor schema

The official plugin `LearningAgents` is Experimental and `EnabledByDefault` is false on both 5.7.4 and 5.8.4. Enabling it needs `technical-director` sign-off, a lock, and "May I write this to [path]?". On 5.8.4 the plugin depends on official `LearningCore` (also Experimental, `EnabledByDefault` false). `LearningCore` does not exist as a separate plugin on 5.7.4; the `Learning` and `LearningTraining` modules ship inside `LearningAgents` on that pin.

An interactor is `ULearningAgentsInteractor`. It is created with `MakeInteractor` or `SetupInteractor` against a `ULearningAgentsManager`. Subclasses implement `SpecifyAgentObservation` / `GatherAgentObservation` (and the array variants) plus `SpecifyAgentAction` / `PerformAgentAction`. The tick-style entry points `GatherObservations()` and `PerformActions()` run those for the managed agents.

Schema elements come from official helpers in `ULearningAgentsObservations` and `ULearningAgentsActions` (`SpecifyFloatObservation`, `SpecifyLocationObservation`, `SpecifyBoolObservation`, `SpecifyFloatAction`, and the other Specify*/Make* names in those headers). Confirm every name on the active pin's header; do not invent a Specify* function.

Vectors exposed for training and inference include `GetObservationVector` / `SetObservationVector` and `GetActionVector` / `SetActionVector`, which also carry a compatibility hash. A hash mismatch means the schema changed; do not silently reuse an old network.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `LearningAgents` (Experimental, `EnabledByDefault` false) | available | available (depends on `LearningCore`) |
| Plugin `LearningCore` | not present as a separate plugin | available (Experimental, `EnabledByDefault` false) |
| `ULearningAgentsInteractor`, `MakeInteractor`, `SetupInteractor`, `SpecifyAgentObservation`, `GatherAgentObservation`, `SpecifyAgentAction`, `PerformAgentAction`, `GatherObservations`, `PerformActions` | available | available |
| `GetObservationVector` / `SetObservationVector` and action equivalents with compatibility hash | available | available |
| `ULearningAgentsObservations`, `ULearningAgentsActions` Specify*/Make* helpers | available | available (confirm each name in this pin's header) |

## Proof

Run the shared headless path in `ue-learning-agents-training` or `ue-learning-agents-inference` on a graph/interactor that uses this schema. The log must show the observation and action vector sizes (`GetObservationVectorSize`, `GetActionVectorSize`) and either a training or inference line. FAIL if those sizes are zero when a schema was required, or if a compatibility hash is ignored. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an official Learning Agents interactor, observation schema, or action schema is authored or changed. Do NOT use it for: training loops and the Python trainer process (`ue-learning-agents-training`); policy inference (`ue-learning-agents-inference`); Behavior Trees / Mass AI (`ue-behavior-trees`, `ue-mass-ai`); a third-party ML-Agents port (`ue-learning-agents-vs-unrealmlagents`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the manager, the interactor class, the observation and action list, and the intended vector-size check.
3. Confirm official `LearningAgents` (and on 5.8.4 `LearningCore`) on this pin. Enable only after sign-off, a lock, and "May I write this to [path]?".
4. Implement or edit `ULearningAgentsInteractor` with `SpecifyAgentObservation` / `GatherAgentObservation` and `SpecifyAgentAction` / `PerformAgentAction`. Use only Specify*/Make* helpers present in this pin's `LearningAgentsObservations.h` / `LearningAgentsActions.h`.
5. Record `GetObservationVectorSize` and `GetActionVectorSize`. If a saved network exists, compare compatibility hashes; a mismatch is FAIL for reuse of that network.
6. Prove the schema with the headless training or inference log from the sibling skills, and produce every Definition-of-Done item in section 4.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER invent a Specify* / Make* helper that is not in this pin's header.
- NEVER enable the Experimental plugin without sign-off and a written "May I write".
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when required vector sizes are zero or a compatibility hash was ignored.

### 4. Definition of Done (evidence required)

- Required evidence: the interactor class, the Specify*/Make* names actually used (with the pin), the observation and action vector sizes, and a headless `CCGS_LA_TRAIN` or `CCGS_LA_INFER` log line from the sibling proof skills.
- FAIL if a named helper is missing on this pin, if required sizes are zero, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Official plugins on this pin were confirmed before enablement
- [ ] Every Specify*/Make* name was checked in the pin header
- [ ] Observation and action vector sizes were logged
- [ ] Compatibility hashes were compared when a saved network was reused
- [ ] Experimental enablement had sign-off and a written "May I write"
- [ ] 5.7.4 proof used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `ULearningAgentsInteractor` and observation/action helpers present inside official `LearningAgents`. `LearningCore` is not a separate plugin. Live headless generate of a project interactor was not run in this staging pass. |
| 5.8.4 | Same interactor API. Additional 5.8 normalization setting structs exist; do not require them on 5.7.4. Official `LearningCore` must be present. Live run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: do not add a `.uproject` dependency on `LearningCore`. `-nullrhi` can abort the editor before observations are gathered.
- 5.8.4: enabling `LearningAgents` without `LearningCore` will not load the `Learning` modules. New normalization settings are not a reason to change a 5.7 schema in place without a hash check.
- Both pins: `Specify*` builds the schema; `Make*` / `Gather*` fills a sample. Mixing those roles, or changing schema after a network was saved without checking the compatibility hash, invalidates training and inference.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 Learning Agents trees on 2026-11-17.
- `Engine/Plugins/Experimental/LearningAgents/Source/LearningAgents/Public/LearningAgentsInteractor.h`
- `LearningAgentsObservations.h`, `LearningAgentsActions.h`, `LearningAgentsManager.h`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.8
<!-- skill-contract:end -->
