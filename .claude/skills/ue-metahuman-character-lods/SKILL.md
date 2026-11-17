---
name: ue-metahuman-character-lods
description: "MUST use when an assembled MetaHuman's grooms and LODs are built or proven for game use (UMetaHumanCharacterInstance Assemble/GetAssemblyOutput, ULODBakingUtility, UMetaHumanComponentBase LOD thresholds). Crowds: ue-metahuman-crowds."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [unreal-specialist, performance-analyst, world-builder]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official MetaHuman, RigLogic, LiveLinkFaceImporter and installed Marketplace MetaHuman plugin trees of the 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Licence note:** MetaHuman content (characters, DNA, performances, bundled grooms and similar assets) is under Epic's MetaHuman licence and is limited to Unreal Engine use. This skill's text is `wlasny_PP` and does not restate the licence wording. Confirm the current terms on the official MetaHuman page before shipping. Do not treat third-party Marketplace extras as official Epic plugins. Asset provenance tag for MetaHuman content: `producent_1_1` when unchanged, `pochodny_od_producenta` when edited or exported; MetaHuman content is never tagged `wlasny_PP` (only this skill text is).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Character specialist (assembled grooms and LODs). Complements `ue-metahuman-creator` and `ue-chaos-hair`.

# MetaHuman character grooms and LODs

Creating, conforming and editing a MetaHuman in the Character Editor stays in `ue-metahuman-creator`. Groom simulation (Chaos Hair Dataflow) stays in `ue-chaos-hair`. This skill covers the assembled game character: palettes, grooms on the built mesh, and LOD / bake settings.

On both pins the character asset is `UMetaHumanCharacter`. Assembly settings are `FMetaHumanCharacterAssemblySettings`. `UMetaHumanCharacterInstance` on 5.7.4 declares `Assemble`, `GetAssemblyOutput`, and `ClearAssemblyOutput` (`MetaHumanCharacterInstance.h`). Confirm those names on the 5.8.4 header before calling them; do not assume a rename. The default pipeline includes `ULODBakingUtility`, `UMetaHumanMaterialBakingSettings`, `UMetaHumanGroomPipeline`, and `UMetaHumanDefaultGroomPipeline`. Official Python examples present on both pins include `example_assembly.py` and `example_add_grooms.py` under `MetaHumanCharacter/Content/Python/examples/` — cite the files, do not paste their source.

Runtime LOD knobs on `UMetaHumanComponentBase` (MetaHumanSDK, both pins) include `NeckCorrectivesLODThreshold` and `NeckProcControlRigLODThreshold` (and related enable flags). `FMetaHumanCharacterEditorRenderingQualitySettings` was found on 5.8.4 only and is forbidden as a required type on 5.7.4.

MetaHuman Crowd generation is 5.8.4 only (`MetaHumanCrowd`, Experimental, `EnabledByDefault` false). Do not duplicate that workflow; use `ue-metahuman-crowds`. On 5.7.4 that plugin is absent.

`MetaHumanCharacter` is Beta and `EnabledByDefault` false on both pins. Enable it only after sign-off, a lock, and "May I write this to [path]?".

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UMetaHumanCharacter`, `FMetaHumanCharacterAssemblySettings`, `ULODBakingUtility`, groom pipeline headers, `UMetaHumanComponentBase` LOD thresholds | available | available |
| `UMetaHumanCharacterInstance::Assemble` / `GetAssemblyOutput` | available | confirm on this pin's header |
| Official `example_assembly.py`, `example_add_grooms.py` | available | available |
| `FMetaHumanCharacterEditorRenderingQualitySettings` | not found in 5.7.4 Character tree | available (5.8-only) |
| Plugin `MetaHumanCrowd` | not available | Experimental, default off — use `ue-metahuman-crowds` |

## Proof

Assemble a character with written groom and LOD settings, run headless, and log `CCGS_MH pin=<5.7.4|5.8.4> count=<int> time_ms=<float>`. `count` is the official assembled character count or the written number of LOD levels actually present on the output. FAIL if assembly output is missing, if required grooms or LOD levels are absent, if `count` / `time_ms` miss the thresholds, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official assembled MetaHuman grooms or game LODs are built, baked, or proven. Do NOT use it for: creating or conforming the character (`ue-metahuman-creator`); Chaos Hair simulation graphs (`ue-chaos-hair`); MetaHuman Crowd collections (`ue-metahuman-crowds`, 5.8.4 only).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `UMetaHumanCharacter` asset, groom list, intended LOD set, and the `count` / `time_ms` thresholds.
3. Confirm official assembly and groom-pipeline types on this pin. Enable Beta `MetaHumanCharacter` only after sign-off, a lock, and "May I write this to [path]?". On 5.7.4 do not require Crowd or 5.8 rendering-quality types.
4. Assemble through official APIs (`Assemble` / `GetAssemblyOutput` after confirming them, or the official Python example files). Record licence/provenance for the character and grooms.
5. Run the headless `CCGS_MH` proof and show that written LOD levels and grooms are present on the output.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER require `MetaHumanCrowd` or 5.8-only rendering-quality types on 5.7.4.
- NEVER paste official Python example source into a project file as if it were this skill's text; cite the filename.
- NEVER ignore the MetaHuman licence for the character or grooms.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when assembly output, required grooms, or required LOD levels are missing, or when the `CCGS_MH` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the character asset, official assembly output, written groom and LOD list vs what is present, a licence note, and a `CCGS_MH` line against pre-written thresholds.
- FAIL if assembly output or required grooms/LODs are missing, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Assembly used official Character / Instance / pipeline types
- [ ] Grooms went through official groom pipeline or the official example file
- [ ] LOD bake used `ULODBakingUtility` or another confirmed official path
- [ ] Crowds were not re-implemented here
- [ ] Licence for character and grooms was recorded
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official character, assembly settings, LOD baking utility, groom pipelines, and SDK LOD thresholds are present. `MetaHumanCrowd` is absent. A live assembly/LOD run was not executed in this staging pass. |
| 5.8.4 | The same official types plus 5.8-only editor rendering-quality types (optional, not required). Crowd work stays in `ue-metahuman-crowds`. A live run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: requiring Crowd card-hair pipelines will fail the pin. `-nullrhi` can hide groom LODs in a capture. Confirm `Assemble` before treating a missing output as a groom bug.
- 5.8.4: editor rendering-quality profiles are not the same as packaged LOD bake. Using them as the only LOD proof makes a 5.7 comparison invalid.
- Both pins: `NeckCorrectivesLODThreshold` of -1 disables LODing for that feature and can blow the budget. Chaos Hair sim cost is `ue-chaos-hair`, not this bake.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 MetaHumanCharacter and MetaHumanSDK trees on 2026-11-17.
- `MetaHumanCharacter.h`, `MetaHumanCharacterInstance.h`, `MetaHumanComponentBase.h`, `ULODBakingUtility`, official `example_assembly.py` / `example_add_grooms.py`
<!-- skill-contract:end -->
