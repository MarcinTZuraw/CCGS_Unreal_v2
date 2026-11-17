---
name: ue-mass-statetree-smartobjects
description: "MUST use when official Mass agents are driven by StateTree (UMassStateTreeTrait, UMassStateTreeProcessor, FMassStateTreeTaskBase) or claim/use Smart Objects (UMassSmartObjectUserTrait, FMassClaimSmartObjectTask, FMassUseSmartObjectTask)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ai-programmer, gameplay-programmer, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official Mass / ZoneGraph / Smart Objects / StateTree plugin and engine-module trees of the installed 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** AI Programmer (Mass StateTree and Smart Objects). Complements `ue-mass-ai` and `ue-cpp-state-trees`.

# Mass StateTree and Smart Objects

On both pins Mass StateTree types include `UMassStateTreeTrait`, `UMassStateTreeProcessor`, `UMassStateTreeSubsystem`, `UMassStateTreeSchema`, `UMassStateTreeActivationProcessor`, `FMassStateTreeInstanceFragment`, `FMassStateTreeSharedFragment`, `FMassStateTreeExecutionContext`, and `FMassStateTreeTaskBase`. The official fragment name is `FMassStateTreeInstanceFragment`, not `FMassStateTreeFragment`.

Mass Smart Object types on both pins include `UMassSmartObjectUserTrait`, `FMassSmartObjectUserFragment`, `FMassClaimSmartObjectTask`, `FMassFindSmartObjectTask`, `FMassUseSmartObjectTask`, `UMassSmartObjectCandidatesFinderProcessor`, `UMassSmartObjectTimedBehaviorProcessor`, and `USmartObjectMassBehaviorDefinition`. World-side types are `USmartObjectSubsystem` and `USmartObjectComponent`. There is no official `UMassSmartObjectSubsystem`, `UMassSmartObjectProcessor`, or `ASmartObject` class name in these trees.

Plugins: `StateTree` and `SmartObjects` have `EnabledByDefault` false on both pins and are not marked Experimental. `GameplayStateTree` is also `EnabledByDefault` false. `GameplayBehaviorSmartObjects` is Experimental and has no `EnabledByDefault` field (treat as not default). Enable Experimental plugins only after sign-off, a lock, and "May I write this to [path]?".

Authoring a non-Mass StateTree asset or schema belongs to `ue-cpp-state-trees`. This skill covers the Mass trait, Mass schema, Mass processors, and Mass Smart Object tasks only.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UMassStateTreeTrait`, `UMassStateTreeProcessor`, `UMassStateTreeSchema`, `FMassStateTreeInstanceFragment`, `FMassStateTreeTaskBase` | available | available |
| `UMassSmartObjectUserTrait`, `FMassClaimSmartObjectTask`, `FMassFindSmartObjectTask`, `FMassUseSmartObjectTask`, `USmartObjectMassBehaviorDefinition` | available | available |
| `USmartObjectSubsystem`, `USmartObjectComponent` | available | available |
| `UMassSmartObjectSubsystem`, `UMassSmartObjectProcessor`, `ASmartObject`, `FMassStateTreeFragment` | not found | not found |

## Proof

Spawn Mass agents with a Mass StateTree (and a Smart Object claim/use path when that is in scope), run headless, and log `CCGS_MASS` with `entities` and `processor_ms`. FAIL if required agents never activate the StateTree or never complete the written claim/use step (use official task or fragment state, not a guessed counter), if `entities` is outside the written bounds, or if `processor_ms` exceeds the threshold. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official Mass agents are wired to StateTree or to Smart Object find/claim/use tasks. Do NOT use it for: generic Mass-vs-BT choice (`ue-mass-ai`); authoring a non-Mass StateTree schema (`ue-cpp-state-trees`); writing a new Mass processor from scratch (`ue-mass-fragments-processors`); ZoneGraph-only crowd movement (`ue-mass-crowd-zonegraph`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the Mass entity config, the Mass StateTree asset/schema, any Smart Object definitions, and the entity / `processor_ms` thresholds.
3. Confirm official Mass StateTree and Smart Object types on this pin. Use `FMassStateTreeInstanceFragment` and `USmartObjectSubsystem`. Do not invent `UMassSmartObjectSubsystem` or `ASmartObject`.
4. Enable Experimental `GameplayBehaviorSmartObjects` only if required, after sign-off, a lock, and "May I write this to [path]?".
5. Spawn via `ue-mass-spawning`, run the headless `CCGS_MASS` proof, and record official activation or claim/use evidence.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER name the instance fragment `FMassStateTreeFragment`. The official type is `FMassStateTreeInstanceFragment`.
- NEVER invent `UMassSmartObjectSubsystem`, `UMassSmartObjectProcessor`, or `ASmartObject`.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when StateTree activation or the written claim/use step has no official evidence.

### 4. Definition of Done (evidence required)

- Required evidence: the Mass StateTree (and Smart Object definition when in scope), official activation or claim/use evidence, and a `CCGS_MASS` line with `entities` and `processor_ms` against pre-written thresholds.
- FAIL if activation or the written claim/use step has no official evidence, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Schema is `UMassStateTreeSchema`, not a generic non-Mass schema used as if it were Mass
- [ ] Instance fragment is `FMassStateTreeInstanceFragment`
- [ ] Smart Object tasks use official `FMassFind/Claim/UseSmartObjectTask` names
- [ ] World objects go through `USmartObjectSubsystem` / `USmartObjectComponent`
- [ ] Experimental plugins had sign-off when used
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official Mass StateTree and Mass Smart Object types listed above are present. Live StateTree/Smart Object run was not executed in this staging pass. |
| 5.8.4 | The same official types are present. Live run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can abort before StateTree activation is observable. That is a host failure, not a missing tree.
- 5.8.4: do not treat a 5.8-only UAF Mass helper as a required StateTree type on this skill's default path.
- Both pins: a StateTree asset that is not using `UMassStateTreeSchema` will not drive Mass entities even if `UMassStateTreeTrait` is on the config. Claiming without `FMassFindSmartObjectTask` first can leave `FMassSmartObjectUserFragment` empty and make the proof look like a missing world object.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MassAI / SmartObjects / StateTree trees on 2026-11-17.
- `UMassStateTreeTrait`, `UMassStateTreeProcessor`, `FMassStateTreeInstanceFragment` headers
- `UMassSmartObjectUserTrait`, `FMassClaimSmartObjectTask`, `USmartObjectMassBehaviorDefinition` headers
<!-- skill-contract:end -->
