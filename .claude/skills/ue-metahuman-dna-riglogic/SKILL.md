---
name: ue-metahuman-dna-riglogic
description: "MUST use when official MetaHuman DNA assets or RigLogic are imported, bound or proven (UDNAAsset, FAnimNode_RigLogic, UDNAAssetImportFactory, ImportFromFaceDna). 5.8-only DNA export/config types are forbidden on 5.7.4."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, gameplay-programmer, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official MetaHuman, RigLogic, LiveLinkFaceImporter and installed Marketplace MetaHuman plugin trees of the 5.7.4 and 5.8.4 engines. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Licence note:** MetaHuman content (characters, DNA, performances, bundled grooms and similar assets) is under Epic's MetaHuman licence and is limited to Unreal Engine use. This skill's text is `wlasny_PP` and does not restate the licence wording. Confirm the current terms on the official MetaHuman page before shipping. Do not treat third-party Marketplace extras as official Epic plugins. Asset provenance tag for MetaHuman content: `producent_1_1` when unchanged, `pochodny_od_producenta` when edited or exported; MetaHuman content is never tagged `wlasny_PP` (only this skill text is).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Engine Programmer (DNA and RigLogic). Complements `ue-metahuman-creator`.

# MetaHuman DNA and RigLogic

The official DNA asset is `UDNAAsset` (`Engine/Plugins/Animation/RigLogic/Source/RigLogicModule/Public/DNAAsset.h`) on both pins. Runtime evaluation in an animation graph uses `FAnimNode_RigLogic`. Import helpers present on both pins include `UDNAAssetImportFactory` and `UDNAImporterLibrary`. The Character Editor subsystem method `ImportFromFaceDna` is present on both pins (`MetaHumanCharacterEditorSubsystem.h`).

The `RigLogic` plugin has no `EnabledByDefault` field (treat as not default). Enable it only after sign-off, a lock, and "May I write this to [path]?". Do not use Experimental `RigLogicUAF` as this skill's default path. `RigLogicMutable` exists on 5.7.4 only (Experimental, default off) and is absent on 5.8.4 — do not require it on 5.8.4.

5.8.4 only (forbidden on 5.7.4): `FDNAConfig`, `EDNACopyPolicy`, `ERigLogicInitPolicy`, `ERigLogicFloatingPointType`, `UDNAConfigHolder`, `UDNAImporter`, `UAssetDefinition_DNAAsset`, `UConvertLegacyDNAAssetsCommandlet`, and DNA export helpers on `UMetaHumanCharacterExportBlueprintLibrary` (`ExportDNA`, `ExportPosedDNA`). A 5.7-only enum `ERigLogicRotationOrder` must not be required on 5.8.4; confirm enums in this pin's `RigLogic.h`.

OpenRigLogic sample content is a 5.8 Marketplace sample, not an API, and is not required.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `UDNAAsset`, `FAnimNode_RigLogic`, `UDNAAssetImportFactory`, `UDNAImporterLibrary`, `ImportFromFaceDna` | available | available |
| Plugin `RigLogic` (default field absent) | available | available |
| `ExportDNA` / `FDNAConfig` / `UDNAImporter` | not found as these 5.8 types/methods | available (5.8-only) |
| Plugin `RigLogicMutable` | Experimental, default off | not available |

## Proof

Import or bind a DNA asset, evaluate it through official `FAnimNode_RigLogic` (or a confirmed import into a character), and log `CCGS_MH pin=<5.7.4|5.8.4> count=<int> time_ms=<float>`. `count` is the official number of DNA assets or characters that evaluated. FAIL if RigLogic never runs or the DNA asset is missing, if `count` / `time_ms` miss the thresholds, or if the line is missing. On 5.7.4 NEVER pass `-nullrhi`.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and evidence.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official MetaHuman DNA assets or RigLogic evaluation are imported, bound, or proven. Do NOT use it for: Creator sculpting (`ue-metahuman-creator`); in-engine DCC export (`ue-metahuman-export-packaging`); requiring 5.8 DNA export types on 5.7.4; UAF RigLogic.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the DNA file or `UDNAAsset`, the skeletal mesh or character, the intended RigLogic node, and the `count` / `time_ms` thresholds.
3. Confirm `UDNAAsset` and `FAnimNode_RigLogic` on this pin. Enable `RigLogic` only after sign-off, a lock, and "May I write this to [path]?". On 5.7.4 do not call `ExportDNA` or use `FDNAConfig`.
4. Import or bind through official factories/libraries or `ImportFromFaceDna`. Record the MetaHuman licence for the DNA and character.
5. Run the headless `CCGS_MH` proof showing official evaluation or a successful official import.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call `ExportDNA` / `ExportPosedDNA` or use `FDNAConfig` on 5.7.4.
- NEVER require `RigLogicMutable` on 5.8.4 or `RigLogicUAF` as the default path.
- NEVER ignore the MetaHuman licence for DNA or the character.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when DNA/RigLogic never evaluates or when the `CCGS_MH` line misses the bounds.

### 4. Definition of Done (evidence required)

- Required evidence: the `UDNAAsset` (or official import log), official RigLogic or import evidence, a licence note, and a `CCGS_MH` line against pre-written thresholds.
- FAIL if official DNA/RigLogic evidence is missing, if counts or time miss the thresholds, or if the log line is missing.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Asset type is official `UDNAAsset`
- [ ] Graph or import path uses `FAnimNode_RigLogic` or `ImportFromFaceDna`
- [ ] 5.8-only DNA export/config types were not used on 5.7.4
- [ ] UAF / Mutable were not required as the default path
- [ ] Licence for DNA was recorded
- [ ] 5.7.4 used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Official `UDNAAsset`, `FAnimNode_RigLogic`, import factory/library, and `ImportFromFaceDna` are present. 5.8 DNA export/config types are absent. A live RigLogic run was not executed in this staging pass. |
| 5.8.4 | The same official types plus 5.8 DNA export/config helpers. `RigLogicMutable` is absent. A live RigLogic run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: copying a 5.8 export command that calls `ExportDNA` will not compile. `-nullrhi` can skip animation evaluation so RigLogic looks idle.
- 5.8.4: `ImportFromIdentity` is a Character Editor method, not a DNA-asset API, and was not found on the 5.7.4 subsystem header. Do not use it on 5.7.4.
- Both pins: `UDNAImporterLibrary` is editor-side. A packaged game must rely on a cooked `UDNAAsset` and `FAnimNode_RigLogic`, not the import factory.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 RigLogic and MetaHumanCharacter trees on 2026-11-17.
- `DNAAsset.h`, `AnimNode_RigLogic.h`, `DNAImporterLibrary.h`, `MetaHumanCharacterEditorSubsystem.h`
<!-- skill-contract:end -->
