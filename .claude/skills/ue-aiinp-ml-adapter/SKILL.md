---
name: ue-aiinp-ml-adapter
description: "MUST use when the official Experimental MLAdapter plugin must be identified or a manager/agent proved with a CCGS_AIINP MLADAPTER line. UMLAdapterManager is a UObject (Get/IsReady), not a subsystem. Distinct from Learning Agents."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Neural Network Engine runtimes and NNE Denoiser, MLAdapter, the Gameplay Targeting System, Gameplay Tasks, Significance Manager, Input Debugging, official Windows input-device plugins, Animation Budget Allocator, Animation Sharing, Instanced Actors, and Common Conversation named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`). Identifiers were re-checked on 2026-11-27.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** AI / tooling (official Experimental MLAdapter plugin). Complements `ue-learning-agents-training` / `ue-learning-agents-inference` (Learning Agents, a different official stack) and `ue-aiinp-nne-runtime` (NNE inference).

# MLAdapter manager and agents (Experimental)

Plugin `MLAdapter` (`Engine/Plugins/AI/MLAdapter/MLAdapter.uplugin`) is present on both pins: `IsExperimentalVersion: true`, `EnabledByDefault: false`. It is Experimental (present-but-limited). Enable it only after sign-off. Do not describe it as absent and do not treat it as a production default.

Owning types (both pins):

- `UMLAdapterManager` is declared in `Managers/MLAdapterManager.h` as `class UMLAdapterManager : public UObject, public FTickableGameObject, public FSelfRegisteringExec`. It is **not** a world, game-instance or engine subsystem. Access is `UMLAdapterManager::Get()` (returns a reference) and `UMLAdapterManager::IsReady()`.
- `UMLAdapterAgent` is declared in `Agents/MLAdapterAgent.h` as `class UMLAdapterAgent : public UObject`.
- `UMLAdapterAgent_Inference` subclasses `UMLAdapterAgent`.

Librarian helpers on the manager: `RegisterSensorClass`, `RegisterActuatorClass`, `RegisterAgentClass`. Do not invent a `UWorldSubsystem` wrapper.

This is not Learning Agents (`ULearningAgents*` / trainers) and not NNE (`UNNEModelData`).

On 5.7.4 use `-RenderOffScreen` if an editor host is launched, never `-nullrhi`.

Proof line:

`CCGS_AIINP MLADAPTER pin=<5.7.4|5.8.4> experimental=1 manager=UMLAdapterManager ready=<0|1>`

FAIL if the line is missing, if the manager was quoted as a subsystem, if the plugin was called absent or treated as a production default, if Learning Agents types were used as this proof, or if `experimental` is not 1.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, identify official plugin MLAdapter as Experimental (EnabledByDefault false) and access UMLAdapterManager via Get() / IsReady() (it is a UObject, not a subsystem). Register agent/sensor/actuator classes only after sign-off. Do not use Learning Agents types as this proof. Emit CCGS_AIINP MLADAPTER with experimental=1 and FAIL if the manager is called a subsystem.`
2. `Leave Learning Agents trainers and inference to ue-learning-agents-*. Leave UNNEModelData / GetRuntime to ue-aiinp-nne-runtime.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when the official Experimental MLAdapter plugin must be identified or a manager/agent proved with `CCGS_AIINP MLADAPTER`. Do NOT use it for: Learning Agents (`ue-learning-agents-*`), or NNE inference (`ue-aiinp-nne-runtime`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether the plugin may be enabled (sign-off required) and which agent or sensor classes are in scope.
3. Confirm on this pin that `MLAdapter` is Experimental and off by default, that `UMLAdapterManager` is a `UObject` accessed via `Get()` / `IsReady()`, and that this is not Learning Agents.
4. After a lock and "May I write this to [paths]?", enable the plugin only with sign-off. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_AIINP MLADAPTER`. FAIL if the manager was called a subsystem or `experimental` is not 1.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_AIINP` line is missing or when a written FAIL threshold is crossed.
- NEVER quote `UMLAdapterManager` as a World/GameInstance/Engine subsystem; it is a `UObject` with `Get()` / `IsReady()`.
- NEVER treat MLAdapter as a production default; it is Experimental and `EnabledByDefault: false`.
- NEVER use Learning Agents or NNE types as this proof.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin flag (Experimental), the manager access path, and a `CCGS_AIINP MLADAPTER pin=... experimental=1 manager=UMLAdapterManager ready=<0|1>` line.
- FAIL if the line is missing, the manager was called a subsystem, the plugin was treated as production or absent, Learning Agents types were used, or `experimental` is not 1.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin marked Experimental, not absent
- [ ] Manager owner is `UMLAdapterManager` : `UObject`
- [ ] Access used `Get()` / `IsReady()`, not a subsystem `Get()`
- [ ] Learning Agents types were not used as this proof

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `MLAdapter` is present and Experimental, off by default. `UMLAdapterManager`, `UMLAdapterAgent` and `UMLAdapterAgent_Inference` are present. A live session was not started in this staging pass. |
| 5.8.4 | The same plugin status and types are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: `UMLAdapterManager` is not a subsystem; do not copy the `ULocalPlayerSubsystem` / `UWorldSubsystem` access pattern here.
- 5.7.4 and 5.8.4: this plugin is Experimental on both pins; a 5.8 upgrade does not make it production.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17, re-checked 2026-11-27.
- `Engine/Plugins/AI/MLAdapter/MLAdapter.uplugin`
- `Engine/Plugins/AI/MLAdapter/Source/MLAdapter/Public/Managers/MLAdapterManager.h`
- `Engine/Plugins/AI/MLAdapter/Source/MLAdapter/Public/Agents/MLAdapterAgent.h`
<!-- skill-contract:end -->
