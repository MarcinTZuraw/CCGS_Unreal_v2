---
name: ue-learning-agents-vs-unrealmlagents
description: "MUST use when choosing between Epic's built-in Learning Agents plugin and a third-party Unreal port of Unity ML-Agents (UnrealMLAgents, Apache-2.0). Learning Agents is the default on 5.7.4 and 5.8.4; the port needs approval."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-director, producer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Learning Agents plugin trees of the installed 5.7.4 and 5.8.4 engines, plus Epic's versioned documentation. No text was copied from unlicensed skill collections or third-party ML-Agents ports. Facts not documented by Epic and identifiers not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Director (which ML agent stack to use). Short comparison only.

# Official Learning Agents vs a third-party ML-Agents port

On Unreal Engine 5.7.4 and 5.8.4 the default stack for new reinforcement or imitation learning work is Epic's official Experimental plugin `LearningAgents` (and on 5.8.4 its official dependency `LearningCore`). Both official plugins have `EnabledByDefault` false. Enabling them still needs sign-off, a lock, and "May I write this to [path]?".

A separately published Unreal port of Unity ML-Agents exists as third-party software under the Apache License 2.0. That port is not an Epic Engine plugin in the installed 5.7.4 or 5.8.4 trees checked for this skill. It is not the default. Use it only when a required feature is not available in official Learning Agents on the active pin, the licence has been accepted, and `technical-director` has signed off through `/architecture-decision`.

This skill does not describe that port's classes, sensors, trainers, or command lines. Those details, if needed after a decision to use the port, belong to that port's own public documentation and to any separately maintained skills named for that port. Do not copy those skills and do not invent internals here.

When the official plugin is chosen, implement with `ue-learning-agents-interactor`, `ue-learning-agents-training`, `ue-learning-agents-rewards-completions`, `ue-learning-agents-recording-imitation`, `ue-learning-agents-inference`, `ue-learning-agents-npc-bots`, and `ue-learning-agents-inference-perf`. Do not mix official `ULearningAgentsPolicy` networks with a third-party policy format unless a sourced conversion path exists.

## Identifiers checked (2026-11-17)

| Item | 5.7.4 | 5.8.4 |
|---|---|---|
| Official plugin `LearningAgents` (Experimental, `EnabledByDefault` false) | available under `Engine/Plugins/Experimental/LearningAgents` | available (depends on official `LearningCore`) |
| Official plugin `LearningCore` | not present as a separate plugin | available, Experimental, `EnabledByDefault` false |
| Third-party Unreal ML-Agents port shipped as an official Engine plugin in these trees | not found | not found |

## Proof

The decision is written: official Learning Agents, or the third-party port with a named missing official feature and sign-off. If official is chosen, the first training or inference proof from the sibling official skills is the evidence. If the port is chosen, do not claim an official `CCGS_LA_TRAIN` / `CCGS_LA_INFER` line unless the official plugin actually ran. On 5.7.4 NEVER pass `-nullrhi` on an official headless run.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a project must choose between official Epic Learning Agents and a third-party Unreal port of Unity ML-Agents, or when someone proposes adding that port beside the official plugin. Do NOT use it for: implementing official interactor/training/inference (use the sibling official skills); documenting third-party internals; Behavior Trees or Mass AI (`ue-behavior-trees`, `ue-mass-ai`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the gameplay need (train a policy, run inference, record demos), and any feature said to be missing from official Learning Agents.
3. Check whether official `LearningAgents` (and on 5.8.4 `LearningCore`) on this pin already covers the need, using the sibling official skills and the installed headers. If it does, choose official Learning Agents.
4. Only if a required feature is not present in the official plugin on this pin, consider the third-party port: confirm its Apache-2.0 licence acceptance and get `technical-director` sign-off through `/architecture-decision`. Do not invent or document that port's internals in this skill's output.
5. Write the decision. If official is selected, run or schedule the official headless proof (`CCGS_LA_TRAIN` or `CCGS_LA_INFER`). If the port is selected, say so and do not pretend the official plugin ran.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER treat the third-party port as the default on 5.7.4 or 5.8.4.
- NEVER invent internals, class names, or commands for the third-party port in this skill's work.
- NEVER mix official and third-party policy assets without a sourced conversion path and sign-off.
- NEVER pass `-nullrhi` on 5.7.4 official runs; use `-RenderOffScreen`.
- NEVER report PASS on an "official" proof when only the third-party port ran.

### 4. Definition of Done (evidence required)

- Required evidence: a written decision (official Learning Agents, or the port with the missing official feature and sign-off). If official is chosen, a `CCGS_LA_TRAIN` or `CCGS_LA_INFER` line from the sibling official skills, or an explicit NOT ASSESSED if that proof has not been run yet.
- FAIL if the port is adopted without naming a missing official feature and sign-off, or if an official log line is claimed for a port-only run.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Official Learning Agents on this pin was checked first
- [ ] The third-party port was not treated as default
- [ ] A port adoption names the missing official feature and has sign-off
- [ ] This skill's output does not invent port internals
- [ ] Official and third-party networks are not silently mixed
- [ ] Official 5.7.4 proofs, when run, used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official `LearningAgents` is present and is the default. A third-party ML-Agents port was not found as an official Engine plugin in this tree. |
| 5.8.4 | Official `LearningAgents` plus official `LearningCore` are present and are the default. A third-party ML-Agents port was not found as an official Engine plugin in this tree. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: expecting official `LearningCore` or 5.8-only flow matching as a reason to jump to a third-party port is wrong if the 5.7 official PPO/imitation path already covers the need.
- 5.8.4: official flow matching is still official; it is not a reason to adopt a third-party port.
- Both pins: skill names aimed at the third-party port are not official Learning Agents skills. Following them by default bypasses this decision.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Official plugin checks in the installed 5.7.4 and 5.8.4 Engine/Plugins trees on 2026-11-17.
- Official plugins: `Engine/Plugins/Experimental/LearningAgents` (both pins), `Engine/Plugins/Experimental/LearningCore` (5.8.4 only)
- Public fact only: a third-party Unreal port of Unity ML-Agents is distributed under Apache License 2.0; this skill does not document its internals.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LearningAgents?application_version=5.8
<!-- skill-contract:end -->
