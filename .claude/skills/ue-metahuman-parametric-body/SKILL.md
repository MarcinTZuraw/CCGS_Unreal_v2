---
name: ue-metahuman-parametric-body
description: "MUST use when MetaHuman body state, body types or conforming are edited or proven (EMetaHumanBodyType, FMetaHumanBodyProperties, CommitBodyState / CompareBodyState, pin-specific conform APIs). 5.8-only conform is forbidden on 5.7.4."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, unreal-specialist, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official MetaHuman, RigLogic, LiveLinkFaceImporter and installed Marketplace MetaHuman plugin trees of the 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Licence note:** MetaHuman content (characters, DNA, performances, bundled grooms and similar assets) is under Epic's MetaHuman licence and is limited to Unreal Engine use. This skill's text is `wlasny_PP` and does not restate the licence wording. Confirm the current terms on the official MetaHuman page before shipping. Do not treat third-party Marketplace extras as official Epic plugins. Asset provenance tag for MetaHuman content: `producent_1_1` when unchanged, `pochodny_od_producenta` when edited or exported; MetaHuman content is never tagged `wlasny_PP` (only this skill text is).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Technical Designer (parametric / conformed body). Complements `ue-metahuman-creator`.

# MetaHuman parametric and conformed body

High-level create/conform/Mesh-to-MetaHuman authoring stays in `ue-metahuman-creator`. This skill is the verified body-state path: official body types, committing body state, and pin-specific conforming methods.

On both pins `EMetaHumanBodyType` and `FMetaHumanCustomizableBodyPart` live in MetaHumanSDK (`MetaHumanBodyType.h`, `MetaHumanComponentBase.h`). Editor body properties include `FMetaHumanBodyProperties` and `FMetaHumanBodyRigLogicProperties`. Body identity types include `FMetaHumanCharacterBodyIdentity` and `FMetaHumanCharacterBodyConstraint`. `UMetaHumanCharacterEditorSubsystem` methods present on both pins include `CommitBodyState`, `CompareBodyState`, `ImportFromTemplate`, and `ImportFromFaceDna`.

5.7.4 subsystem methods (confirm before use on 5.8.4 — several were renamed): `ConformBody`, `GetMeshForBodyConforming`, `GetJointsForBodyConforming`, `GetBodyConstraints`, `SetBodyConstraints`.

5.8.4 only (forbidden on 5.7.4): `ConformBodyToTarget`, `GetMeshForBodyConformingFromTemplate`, `GetMeshForBodyConformingFromDNA`, `GetJointsForBodyConformingFromTemplate`, `GetJointsForBodyConformingFromDNA`, `ImportFromIdentity`, `GetPresetBodyKeyPoints`, `SetBodyJoints`, and the official Python examples `example_conform_body_from_template.py`, `example_conform_body_whole_rig_from_dna.py`, `example_conform_from_custom_mesh.py`, `example_conform_from_identity.py`. Full-body Mesh to MetaHuman remains a 5.8 Creator feature (`ue-metahuman-creator`); do not plan it on 5.7.4.

Official Python examples present on both pins: `example_sculpt_body.py` and `example_conform_body.py` under `MetaHumanCharacter/Content/Python/examples/`. Cite the filenames; do not paste their source.

`MetaHumanCharacter` is Beta and `EnabledByDefault` false. Enable it only after sign-off, a lock, and "May I write this to [path]?".

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `EMetaHumanBodyType`, `FMetaHumanBodyProperties`, `CommitBodyState`, `CompareBodyState` | available | available |
| `ConformBody`, `GetBodyConstraints`, `SetBodyConstraints` | available | confirm on this pin — not in the 5.8 useful method list |
| `ConformBodyToTarget`, `ImportFromIdentity`, `GetMeshForBodyConformingFromDNA` | not available | available (5.8-only) |
| Official `example_sculpt_body.py`, `example_conform_body.py` | available | available |

## Proof

Commit or conform a written body state, run headless, and log `CCGS_MH pin=<5.7.4|5.8.4> count=<int> time_ms=<float>`. `count` is the official number of characters whose body state was committed or conformed. FAIL if `CommitBodyState` / the pin-confirmed conform path has no official evidence, if counts or time miss the thresholds, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official MetaHuman body types, body state, or body conforming are edited or proven. Do NOT use it for: the general Creator workflow (`ue-metahuman-creator`); DNA import itself (`ue-metahuman-dna-riglogic`); calling 5.8 `ConformBodyToTarget` or `ImportFromIdentity` on 5.7.4; crowds (`ue-metahuman-crowds`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the character, the intended body type or conform source, and the `count` / `time_ms` thresholds.
3. Confirm body APIs on this pin's `MetaHumanCharacterEditorSubsystem.h`. On 5.7.4 do not call 5.8-only conforming methods. Enable Beta `MetaHumanCharacter` only after sign-off, a lock, and "May I write this to [path]?".
4. Apply official `CommitBodyState` or the pin-confirmed conform method. Record the MetaHuman licence.
5. Run the headless `CCGS_MH` proof.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call `ConformBodyToTarget`, `ImportFromIdentity`, or `GetMeshForBodyConformingFromDNA` on 5.7.4.
- NEVER assume 5.7 method names (`ConformBody`, `GetBodyConstraints`) exist unchanged on 5.8.4 without reading that header.
- NEVER ignore the MetaHuman licence.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when official body-state evidence is missing or when the `CCGS_MH` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the character, official body-state or conform evidence, a licence note, and a `CCGS_MH` line against pre-written thresholds.
- FAIL if official body-state evidence is missing, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Body type uses official `EMetaHumanBodyType` when a type is required
- [ ] `CommitBodyState` or a pin-confirmed conform method was used
- [ ] 5.8-only conforming APIs were not used on 5.7.4
- [ ] Official Python examples were cited by filename only
- [ ] Licence was recorded
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official body types, `CommitBodyState`, `CompareBodyState`, and 5.7 conforming helpers (`ConformBody`, body constraints) are present. 5.8 Mesh-to-MetaHuman and `ConformBodyToTarget` are absent. A live body-state run was not executed in this staging pass. |
| 5.8.4 | Official body types and `CommitBodyState` plus 5.8-only conforming methods and Python examples. Confirm whether 5.7 method names still exist before calling them. A live run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: planning a full-body Mesh-to-MetaHuman or `ImportFromIdentity` step will fail the pin. `-nullrhi` can skip skeletal updates so a conform looks unchanged.
- 5.8.4: `GetMeshForBodyConformingFromDNA` is not `ImportFromFaceDna`. Mixing those two in a log makes the proof unreadable. Do not call a 5.7-only name without checking the 5.8 header.
- Both pins: `EMetaHumanBodyType` on `UMetaHumanComponentBase` can hide neck-corrective properties (`BlendableBody`). Changing type without writing it down changes LOD behaviour and invalidates a perf comparison.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MetaHumanCharacter, MetaHumanSDK, and CoreTech trees on 2026-11-17.
- `MetaHumanCharacterEditorSubsystem.h`, `MetaHumanBodyType.h`, `MetaHumanComponentBase.h`, official `example_sculpt_body.py` / `example_conform_body.py`
<!-- skill-contract:end -->
