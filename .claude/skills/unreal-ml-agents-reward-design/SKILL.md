---
name: unreal-ml-agents-reward-design
description: "Design UnrealMLAgents rewards with SetReward/AddReward/EndEpisode: sparse success signal, capped dense shaping, step penalties, scaling, per-component logs, shortcut checks. Use when rewards are designed or a run learns the wrong thing."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [game-designer, ai-programmer, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "adapted from the project owner's own UnrealMLAgents skill text; identifiers checked in UnrealMLAgents 1.0.0 source (Apache-2.0); not ported to 5.7"
license: "wlasny_PP"
metadata:
  source_plugins: [UnrealMLAgents]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [game-designer, ai-programmer]
  content_kinds: [cpp, blueprint, config]
  engine_574: "nie sprawdzone: not ported or installed for 5.7.4 (analysed from the 5.5 build)"
  engine_584: "nie sprawdzone: not ported to 5.8.4"
  trigger_keywords: ["reward shaping", "SetReward", "AddReward", "sparse reward", "dense reward", "UnrealMLAgents"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `UnrealMLAgents`, read-only analysis of `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# UnrealMLAgents: reward design (SetReward/AddReward, sparse vs dense, scaling, shortcut checks)

Rewards are plain calls on the agent: `AddReward` accumulates during a step, `SetReward` overwrites, and `EndEpisode` closes the episode. Everything else in reward design (shaping, weights, normalisation) is own code and own discipline. The original recipe referred to a `reward()` function, `EnvironmentParameters` reward weights and a `BrainParameters.vectorReward` array; none of these exists here. Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## What the plugin contains (read-only analysis)

- `Source/UnrealMLAgents/Public/UnrealMLAgents/Agent.h`: `SetReward(float)`, `AddReward(float)`, `EndEpisode()`, `EpisodeInterrupted()`; reward travels in `FAgentInfo` to the trainer each decision (`SendInfo`).
- `Policies/BrainParameters.h`: `VectorObservationSize`, `NumStackedVectorObservations`, `ActionSpec`, `VectorActionDescriptions` - no reward fields.
- No side channel: reward weights cannot come from the trainer YAML at runtime; keep them in own config (DataAsset or ini).
- Trainer side: reward signal settings (`reward_signals: extrinsic: gamma, strength`) are trainer YAML keys and apply on the Python side only. Keep attribution: any snippet derived from the plugin keeps the Apache-2.0 notice of both `LICENSE` (Stephane Capponi and contributors) and `LICENSE.unity` (Unity Technologies, ML-Agents); the README points to a `NOTICE.md` that is NOT present in the installed folder - fetch it from the upstream repository before redistributing.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | NOT installed for 5.7.4: the plugin exists only in the UE 5.5 Marketplace folder (`<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`, `EngineVersion` 5.5.0, module `UnrealMLAgents` Runtime, `PlatformAllowList` Win64 only) and is absent from the 5.7 port status list, so nothing here was built, loaded or run on 5.7.4 - status "nie sprawdzone (nie przeniesiona na 5.7)". A port must also relink the prebuilt gRPC, protobuf, abseil and re2 static libraries under `Source/ThirdParty` with the 5.7.4 toolchain. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- Rewards for an UnrealMLAgents behaviour are designed or changed.
- A run converges on an unwanted shortcut.

## When not to use

Training commands (`unreal-ml-agents-commands-checkpoints`), masks (`unreal-ml-agents-heuristic-actionmasking`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## Workflow

1. Start sparse: +1 with `SetReward(1)` then `EndEpisode()` on success, -1 on failure; train a baseline and record its learning curve.
2. Add dense shaping only if the baseline stalls: progress reward = k x distance gained toward the goal per decision, with the total shaping per episode capped below the terminal reward.
3. Add a small step penalty (about -1/episode limit per decision) to discourage dithering; check it cannot outweigh success.
4. Keep rewards per decision roughly within -1..1; scale in own code (there is no reward normaliser in the plugin).
5. Log every component separately per episode (terminal, progress, penalty) to a CSV or the log; compare curves with and without shaping.
6. Shortcut check: watch 20 evaluation episodes (or their logs) for loops that farm progress reward, wall-hugging or suicide-to-reset; fix the formula, not the symptoms.

## Prompt templates (adapted, identifiers verified)

| Role | Prompt focus | Output that can be checked |
|---|---|---|
| game-designer | "Reward getting closer to the goal without farming." | `AddReward(0.01 x cm gained / 100)` capped at 0.5 per episode; component CSV |
| ai-programmer | "Success-only signal." | `SetReward(1)` + `EndEpisode()` on goal; baseline curve archived |
| systems-designer | "Velocity control reward." | penalty proportional to speed error, scaled to -0.1..0 per decision; logged |

## Verify

- Per-episode reward CSV shows the terminal component dominating successful episodes.
- Shaped run reaches the success-rate target in fewer steps than the sparse baseline, from trainer logs.

## Gotchas found in the plugin

- `SetReward` after `AddReward` in the same step discards the accumulated value.
- Uncapped progress rewards create back-and-forth farming loops.
- Changing rewards mid-run invalidates comparison with earlier checkpoints.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [UnrealMLAgents upstream repository (Apache-2.0)](https://github.com/AlanLaboratory/UnrealMLAgents)
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1/` (read-only; never copied into the project)

## Related skills

- `unreal-ml-agents-behavior-training`
- `balance-check`
- `ue-learning-agents-vs-unrealmlagents`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when rewards for an UnrealMLAgents behaviour are designed, tuned or debugged. Do NOT use it for: Training commands (`unreal-ml-agents-commands-checkpoints`), masks (`unreal-ml-agents-heuristic-actionmasking`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Train a sparse baseline and keep its curve.
3. Add capped dense shaping only when the baseline stalls.
4. Keep per-decision rewards near -1..1 with own scaling.
5. Log reward components separately per episode.
6. Run a shortcut review over 20 episodes and record findings.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER reference `reward()`, `EnvironmentParameters` reward weights or `vectorReward`; they do not exist in this plugin.
- NEVER let shaping per episode exceed the terminal reward.
- NEVER judge a reward change without the per-component log and the trainer curve.
- NEVER claim 5.7.4 or 5.8.4 results before the plugin is ported and run there.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the reward formula with caps, per-episode component logs, trainer curves for baseline and shaped runs, and the shortcut-review notes.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Sparse baseline trained
- [ ] Shaping capped below terminal reward
- [ ] Per-decision rewards scaled
- [ ] Components logged separately
- [ ] Shortcut review recorded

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
