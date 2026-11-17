---
name: unreal-ml-agents-blueprints-validation
description: "Validate UnrealMLAgents agent Blueprints: VectorObservationSize vs written observations (truncate/pad warnings), ray observation count, ActionSpec, BehaviorName vs trainer YAML, ray tags, DecisionStep. Use when training is about to start."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, qa-lead, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "adapted from the project owner's own UnrealMLAgents skill text; identifiers checked in UnrealMLAgents 1.0.0 source (Apache-2.0); generic compile and data validation live in ue-blueprints / ue-asset-pipeline; not ported to 5.7"
license: "wlasny_PP"
metadata:
  source_plugins: [UnrealMLAgents]
  plugin_licence: Apache-2.0
  skill_licence: wlasny_PP
  roles: [ai-programmer, qa]
  content_kinds: [blueprint, cpp, config]
  engine_574: "nie sprawdzone: not ported or installed for 5.7.4 (analysed from the 5.5 build)"
  engine_584: "nie sprawdzone: not ported to 5.8.4"
  trigger_keywords: ["UnrealMLAgents validation", "VectorObservationSize", "observations truncated", "BehaviorName", "ActionSpec", "pre-training check"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `UnrealMLAgents`, read-only analysis of `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`. The source plugin is Apache-2.0 (its LICENSE file is in the plugin folder). Any snippet derived from it keeps the Apache-2.0 notice and attribution; the rest of this skill is our own text.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# UnrealMLAgents: pre-training validation of agent Blueprints and their data (sizes, names, action spec, ray tags)

Most failed UnrealMLAgents runs fail before learning starts: an observation count that does not match `VectorObservationSize`, a behaviour name the trainer config does not know, a mixed action spec, or untagged actors in front of a ray sensor. This skill lists the plugin-specific checks and how to prove them from logs. The generic parts - compiling all Blueprints and running Data Validation headless - are in `ue5-blueprint-specialist` and `ue-asset-pipeline` and are referenced, not repeated. Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## What the plugin contains (read-only analysis)

- `Source/UnrealMLAgents/Private/Sensors/VectorSensor.cpp`: when the agent writes more values than `VectorObservationSize` it logs "More observations (N) made than vector observation size (M). The observations will be truncated."; fewer values log "... will be padded." (zeros) - training continues silently with wrong data.
- `Policies/BrainParameters.h`: `VectorObservationSize`, `NumStackedVectorObservations` (unused), `ActionSpec` (`NumContinuousActions` or `BranchSizes`, never both - rejected in `ActionSpec.h`), `VectorActionDescriptions`; `BehaviorParameters`: `BehaviorName` + `TeamId` sent as `Name?team=N`.
- `Sensors/RayPerceptionSensor.cpp`: observation size = (2 x `RaysPerDirection` + 1) x 2; hit actors must have a numeric first tag (empty `Tags` crashes, text becomes 0).
- `DecisionRequester.cpp`: `check(DecisionStep < DecisionPeriod)` asserts at start-up.
- Not in the plugin (from the original recipe): Academy Blueprint and Brain assets (the Academy is a C++ singleton; agent setup lives in `UBehaviorParameters` on the agent actor), "ML-Agents: Brain initialized" log line, `EnvironmentParameters` keys, C# `Heuristic()`/`reward()` signatures, image observation shapes. Keep attribution: any snippet derived from the plugin keeps the Apache-2.0 notice of both `LICENSE` (Stephane Capponi and contributors) and `LICENSE.unity` (Unity Technologies, ML-Agents); the README points to a `NOTICE.md` that is NOT present in the installed folder - fetch it from the upstream repository before redistributing.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | NOT installed for 5.7.4: the plugin exists only in the UE 5.5 Marketplace folder (`<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1`, `EngineVersion` 5.5.0, module `UnrealMLAgents` Runtime, `PlatformAllowList` Win64 only) and is absent from the 5.7 port status list, so nothing here was built, loaded or run on 5.7.4 - status "nie sprawdzone (nie przeniesiona na 5.7)". A port must also relink the prebuilt gRPC, protobuf, abseil and re2 static libraries under `Source/ThirdParty` with the 5.7.4 toolchain. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- An agent Blueprint was created or changed and a training run is about to start.
- A run trains but behaves as if blind or random.

## When not to use

Generic Blueprint compile and Data Validation commandlets (`ue5-blueprint-specialist`, `ue-asset-pipeline`), designing observations (`unreal-ml-agents-sensors-observations`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

## Workflow

1. Run the generic gates first (Blueprint compile and headless Data Validation from `ue5-blueprint-specialist`, automation runs from `ue-headless-tests`); stop on any error in agent Blueprints.
2. Build the size table per behaviour: values written in `CollectObservations` (count each Add*Observation by its float count: vector 3, quat 4, one-hot N), each ray sensor (rays x 2), and the total; compare with `VectorObservationSize` + sensor sizes.
3. Run one short headless session and search the log for "observations will be truncated" or "will be padded"; any hit is FAIL.
4. Check the action spec: only continuous or only discrete; branch sizes match the action table used by `OnActionReceived` and `Heuristic`.
5. Check names: `BehaviorName` exactly matches the `behaviors:` key in the trainer YAML (team suffix is added by the plugin); list mismatches.
6. Check the arena: every actor the rays can hit carries a numeric first tag; check `DecisionStep < DecisionPeriod` on every requester.
7. Optionally encode the checks as an own editor validator for `UAgent` owners (pattern from `ue-asset-pipeline`) so Data Validation reports them in CI.

## Prompt templates (adapted, identifiers verified)

| Role | Prompt focus | Output that can be checked |
|---|---|---|
| ai-programmer | "Do my observations match the configured size?" | size table + log search for "truncated"/"padded" (zero hits) |
| qa-lead | "Is this agent ready for a training run?" | checklist above with each item PASS and the log excerpts |
| tools-programmer | "Make CI catch it." | own editor validator for agent actors reporting size and name mismatches in the Data Validation run |

## Verify

- Headless log of a short session contains no "truncated"/"padded" warnings and no assertion on DecisionStep.
- Trainer log shows "Connected new brain: <BehaviorName>?team=N" for every behaviour; the size table total equals the observation_specs shapes read from behavior_specs in a short ueagents_envs script (shapes are not printed by the trainer itself).

## Gotchas found in the plugin

- Truncation and padding are warnings, not errors; CI that only checks exit codes misses them.
- A missing YAML key makes the trainer use defaults instead of failing.
- Text tags on hit actors all read as 0.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [UnrealMLAgents upstream repository (Apache-2.0)](https://github.com/AlanLaboratory/UnrealMLAgents)
- [Plugins in Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.7)
- [Plugins in Unreal Engine (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/plugins-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_5>/Engine/Plugins/Marketplace/UnrealMLe79131ce2cf7V1/` (read-only; never copied into the project)

## Related skills

- `ue5-blueprint-specialist`
- `ue-headless-tests`
- `ue-asset-pipeline`
- `unreal-ml-agents-sensors-observations`
- `unreal-ml-agents-commands-checkpoints`
- `ue-learning-agents-vs-unrealmlagents`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UnrealMLAgents agent Blueprints and their configuration are validated before a training run. Do NOT use it for: Generic Blueprint compile and Data Validation commandlets (`ue5-blueprint-specialist`, `ue-asset-pipeline`), designing observations (`unreal-ml-agents-sensors-observations`). Epic's built-in Learning Agents plugin is the official alternative for training and running policies in Unreal; the choice between it and this plugin is covered by `ue-learning-agents-vs-unrealmlagents` - do not re-decide it here.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Pass the generic compile and Data Validation gates for agent Blueprints.
3. Write the observation size table and compare it with the configured sizes.
4. Confirm no truncate/pad warnings in a short headless log.
5. Confirm the action spec and the BehaviorName/YAML match.
6. Confirm numeric ray tags and valid DecisionStep values in the arena.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER drop the Apache-2.0 notice or attribution from code derived from this plugin; record the derived file in `THIRD_PARTY_NOTICES.md`.
- NEVER start a training run while the log shows truncate or pad warnings.
- NEVER duplicate the generic compile/validation procedure here; follow `ue5-blueprint-specialist`.
- NEVER validate against Unity concepts (Academy Blueprint, Brain asset, EnvironmentParameters) that this plugin does not have.
- NEVER claim 5.7.4 or 5.8.4 validation before the plugin is ported and run there.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the generic gate logs, the observation size table, the short-session headless log without truncate/pad warnings, the BehaviorName vs YAML comparison, and the arena tag check.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Generic compile and validation gates passed
- [ ] Observation size table matches configuration
- [ ] No truncate/pad warnings in log
- [ ] BehaviorName matches YAML key
- [ ] Ray targets tagged numerically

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
