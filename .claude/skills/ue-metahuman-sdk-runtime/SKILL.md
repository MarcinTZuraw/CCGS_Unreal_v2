---
name: ue-metahuman-sdk-runtime
description: "MUST use when an official MetaHuman is spawned or driven at runtime through MetaHuman SDK types (UMetaHumanComponentBase, EMetaHumanBodyType, FMetaHumanCustomizableBodyPart, SpawnMetaHumanActor, example_spawn_metahuman_actor.py)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, engine-programmer, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official MetaHuman, RigLogic, LiveLinkFaceImporter and installed Marketplace MetaHuman plugin trees of the 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Licence note:** MetaHuman content (characters, DNA, performances, bundled grooms and similar assets) is under Epic's MetaHuman licence and is limited to Unreal Engine use. This skill's text is `wlasny_PP` and does not restate the licence wording. Confirm the current terms on the official MetaHuman page before shipping. Do not treat third-party Marketplace extras as official Epic plugins. Asset provenance tag for MetaHuman content: `producent_1_1` when unchanged, `pochodny_od_producenta` when edited or exported; MetaHuman content is never tagged `wlasny_PP` (only this skill text is).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Gameplay Programmer (runtime MetaHuman SDK component). Complements `ue-metahuman-creator` and `ue-metahuman-dna-riglogic`.

# MetaHuman SDK runtime

Editor creation stays in `ue-metahuman-creator`. DNA / `FAnimNode_RigLogic` binding stays in `ue-metahuman-dna-riglogic`. This skill covers placing and driving the official runtime component.

On both pins `MetaHumanSDK` is `EnabledByDefault` true. The runtime component is `UMetaHumanComponentBase` (`MetaHumanComponentBase.h`). It exposes `EMetaHumanBodyType`, body parts `Torso` / `Legs` / `Feet` as `FMetaHumanCustomizableBodyPart`, and face LOD thresholds such as `NeckCorrectivesLODThreshold` and `NeckProcControlRigLODThreshold`. Confirm every property you change on this pin's header.

`UMetaHumanCharacterEditorSubsystem::SpawnMetaHumanActor` is present on both pins but is an editor subsystem method — do not treat it as a packaged shipping spawn API. The official Python example `example_spawn_metahuman_actor.py` exists on both pins under `MetaHumanCharacter/Content/Python/examples/`. For a packaged game, spawn the cooked Blueprint or component with project code; cite the official type you use or report `NOT SOURCEABLE`.

`GetPreviewCollection` on the editor subsystem is 5.8.4 only and is forbidden on 5.7.4. Experimental `MetaHumanRuntime` and `MetaHumanCharacterUAF` plugins exist on both pins (`EnabledByDefault` false / field absent) and are not this skill's default path.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `MetaHumanSDK` (`EnabledByDefault` true); `UMetaHumanComponentBase`, `EMetaHumanBodyType`, `FMetaHumanCustomizableBodyPart` | available | available |
| `SpawnMetaHumanActor`; official `example_spawn_metahuman_actor.py` | available (editor) | available (editor) |
| `GetPreviewCollection` | not available | available (5.8-only, editor) |

## Proof

Spawn or load the written MetaHuman in a headless host, then log `CCGS_MH pin=<5.7.4|5.8.4> count=<int> time_ms=<float>`. `count` is the official number of spawned or present MetaHuman components/actors. FAIL if the official component is not present, if counts or time miss the thresholds, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official MetaHuman SDK runtime components are spawned, configured, or proven in a level or packaged build. Do NOT use it for: Creator editing (`ue-metahuman-creator`); DNA import (`ue-metahuman-dna-riglogic`); using `SpawnMetaHumanActor` as if it were a packaged shipping API; crowds (`ue-metahuman-crowds`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the cooked or editor character, the intended spawn path (editor vs packaged), body type / LOD thresholds, and the `count` / `time_ms` thresholds.
3. Confirm `UMetaHumanComponentBase` on this pin. Use `SpawnMetaHumanActor` only in an editor host. On 5.7.4 do not call `GetPreviewCollection`.
4. Spawn or load through the official path for that host. Record the MetaHuman licence.
5. Run the headless `CCGS_MH` proof and show official component presence.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER treat `SpawnMetaHumanActor` as a packaged shipping spawn API.
- NEVER call `GetPreviewCollection` on 5.7.4.
- NEVER make Experimental `MetaHumanRuntime` or `MetaHumanCharacterUAF` the default path.
- NEVER ignore the MetaHuman licence.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the official component is not present or when the `CCGS_MH` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the spawn/load path, official component/actor presence, a licence note, and a `CCGS_MH` line against pre-written thresholds.
- FAIL if the official component is missing, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Runtime type is official `UMetaHumanComponentBase` (or a confirmed subclass)
- [ ] Editor-only spawn APIs were not used in a packaged proof
- [ ] Body type and LOD thresholds were confirmed on this pin
- [ ] UAF / Experimental runtime plugins were not the default path
- [ ] Licence was recorded
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official `MetaHumanSDK`, `UMetaHumanComponentBase`, body types, and editor `SpawnMetaHumanActor` are present. `GetPreviewCollection` is absent. A live runtime spawn was not executed in this staging pass. |
| 5.8.4 | The same official types plus editor `GetPreviewCollection`. A live runtime spawn was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can skip component registration so `count` looks like zero. That is a host failure. Do not call `GetPreviewCollection`.
- 5.8.4: a preview collection is not a packed shipping actor. Proving only `GetPreviewCollection` does not prove a packaged spawn.
- Both pins: `NeckCorrectivesLODThreshold` of -1 keeps correctives on at every LOD and can dominate `time_ms`. Body parts (`Torso` / `Legs` / `Feet`) left unset are not a spawn failure; they are missing wardrobe.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MetaHumanSDK and MetaHumanCharacter trees on 2026-11-17.
- `MetaHumanComponentBase.h`, `MetaHumanBodyType.h`, `MetaHumanCharacterEditorSubsystem.h`, official `example_spawn_metahuman_actor.py`
<!-- skill-contract:end -->
