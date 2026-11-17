---
name: unreal-ml-agents-heuristic-actionmasking
description: "UnrealMLAgents heuristics and masks: Heuristic with SetDiscreteAction/SetContinuousAction, WriteDiscreteActionMask with SetActionEnabled (C++ only). Use when invalid actions must be blocked or a scripted policy is needed."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, gameplay-programmer, qa-tester]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "adapted from the project owner's own UnrealMLAgents skill text; identifiers checked in UnrealMLAgents 1.0.0 source (Apache-2.0); not ported to 5.7"
license: "wlasny_PP"
metadata:
  source_plugins: [UnrealMLAgents]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [ai-programmer, qa]
  content_kinds: [cpp, blueprint]
  engine_574: "nie sprawdzone: not ported or installed for 5.7.4 (analysed from the 5.5 build)"
  engine_584: "nie sprawdzone: not ported to 5.8.4"
  trigger_keywords: ["Heuristic", "action mask", "WriteDiscreteActionMask", "SetActionEnabled", "FActionBuffers", "UnrealMLAgents"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `UnrealMLAgents`, read-only analysis of `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# UnrealMLAgents: heuristics and discrete action masking (Heuristic, WriteDiscreteActionMask, SetActionEnabled)

The heuristic and the mask are the two places where designer knowledge enters an UnrealMLAgents agent. The heuristic is a full scripted policy used when no trainer is connected (or with HeuristicOnly); the mask removes discrete choices before the trainer samples. The original recipe was written for Unity C# (`float[] Heuristic()`, Python wrappers around `env.step`); this skill maps it to the Unreal API. Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## What the plugin contains (read-only analysis)

- `Source/UnrealMLAgents/Public/UnrealMLAgents/Agent.h`: `Heuristic(const FActionBuffers& ActionsOut)` (BlueprintNativeEvent, empty by default), helpers `SetDiscreteAction(Actions, Index, Value)` and `SetContinuousAction(Actions, Index, Value)` (by-ref), `GetDiscreteActions`, `GetContinuousActions`; `WriteDiscreteActionMask(const TScriptInterface<IDiscreteActionMask>&)` (BlueprintNativeEvent, empty by default).
- `Actuators/IDiscreteActionMask.h`: `SetActionEnabled(int32 Branch, int32 ActionIndex, bool bIsEnabled)` is a plain C++ pure virtual, not a UFUNCTION - masks can only be written in C++ (a Blueprint override receives the interface but cannot call it).
- `Actuators/ActionSpec.h`: masks apply only to discrete branches (`BranchSizes`); continuous actions cannot be masked, only clamped in own code.
- `Policies/HeuristicPolicy`: used for HeuristicOnly, for InferenceOnly and for Default without trainer. There is no built-in policy/heuristic blend. Keep attribution: any snippet derived from the plugin keeps the Apache-2.0 notice of both `LICENSE` (Stephane Capponi and contributors) and `LICENSE.unity` (Unity Technologies, ML-Agents); the README points to a `NOTICE.md` that is NOT present in the installed folder - fetch it from the upstream repository before redistributing.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | NOT installed for 5.7.4: the plugin exists only in the UE 5.5 Marketplace folder (`<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`, `EngineVersion` 5.5.0, module `UnrealMLAgents` Runtime, `PlatformAllowList` Win64 only) and is absent from the 5.7 port status list, so nothing here was built, loaded or run on 5.7.4 - status "nie sprawdzone (nie przeniesiona na 5.7)". A port must also relink the prebuilt gRPC, protobuf, abseil and re2 static libraries under `Source/ThirdParty` with the 5.7.4 toolchain. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- An agent must never pick an impossible move (into a wall, while stunned).
- A scripted baseline or a no-trainer behaviour is needed.

## When not to use

Reward shaping (`unreal-ml-agents-reward-design`), deployment questions (`unreal-ml-agents-policy-inference`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## Workflow

1. Write the action table: branch, index, meaning, and the condition that makes each index invalid.
2. Implement the mask in a C++ subclass of `UAgent` overriding `WriteDiscreteActionMask_Implementation`: call `SetActionEnabled(Branch, Index, false)` for every invalid index each decision; never disable all indices of a branch.
3. Implement `Heuristic` with the same table: write values through `SetDiscreteAction` / `SetContinuousAction`; read input or a simple rule (for example forward if the centre ray distance > 200 cm, else turn).
4. Continuous "masking": clamp in `OnActionReceived` (for example to -1..1) and log clamped counts; document that this is post-processing, not a mask.
5. Blend (if wanted for early training): there is no API; implement a weighted mix in `OnActionReceived` behind a config flag, log the weight, and remove it before evaluating the learned policy.
6. Verify headless: run N episodes with HeuristicOnly and log every chosen action with its validity; then a trainer run and the same log.

## Prompt templates (adapted, identifiers verified)

| Role | Prompt focus | Output that can be checked |
|---|---|---|
| ai-programmer | "Never move into a wall (4 moves, branch 0)." | C++ `WriteDiscreteActionMask_Implementation` with `SetActionEnabled(0, i, false)` when the ray in direction i < 100 cm; log of masked indices |
| ai-programmer | "Scripted fallback: forward if clear, else turn left." | `Heuristic` using the centre ray distance and `SetDiscreteAction` |
| qa-tester | "Prove the mask works." | 1000-decision headless log with zero invalid moves |

## Verify

- Headless log over 1000 decisions shows zero invalid actions with the mask on.
- With HeuristicOnly the agent completes the scripted task in the test arena.

## Gotchas found in the plugin

- A Blueprint override of WriteDiscreteActionMask cannot set masks (C++-only call).
- Disabling every index of a branch leaves the trainer nothing to sample.
- The `Heuristic` parameter is declared const while the helpers take a reference - check in the editor that the Blueprint graph compiles before relying on it.
- An empty Heuristic leaves agents idle without a trainer.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [UnrealMLAgents upstream repository (Apache-2.0)](https://github.com/AlanLaboratory/UnrealMLAgents)
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1/` (read-only; never copied into the project)

## Related skills

- `unreal-ml-agents-policy-inference`
- `unreal-ml-agents-behavior-training`
- `ue-learning-agents-vs-unrealmlagents`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when heuristics or discrete action masks are written for an UnrealMLAgents agent. Do NOT use it for: Reward shaping (`unreal-ml-agents-reward-design`), deployment questions (`unreal-ml-agents-policy-inference`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Write the action table with invalid conditions.
3. Implement the mask in C++ and keep at least one enabled index per branch.
4. Implement the heuristic from the same table.
5. Clamp continuous actions in own code and log the clamp count.
6. Log action validity over a headless run with heuristic and with the trainer.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER port Unity C# signatures (`float[] Heuristic()`, `ActionMask` objects); use the Unreal API listed here.
- NEVER disable all actions of a discrete branch.
- NEVER call clamping of continuous actions a mask in reports.
- NEVER claim 5.7.4 or 5.8.4 behaviour before the plugin is ported and run there.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the action table, the C++ mask code location, and headless logs (heuristic and trainer runs) listing chosen actions with validity and the invalid count.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Action table written
- [ ] Mask implemented in C++
- [ ] At least one action enabled per branch
- [ ] Heuristic shares the action table
- [ ] Invalid-action count logged as zero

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
