---
name: ue-asset-pipeline
description: "Asset naming, folder structure, soft-reference loading and validation audit for Unreal Content - consistent prefixes, Asset Manager types, redirectors. MUST use when UE content naming, folders, soft references or validation are set up or audited."
owners: [technical-artist, tools-programmer]
argument-hint: "[Content-subpath]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit
model: sonnet
---

# ue-asset-pipeline

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

**Responsible agents:** `technical-artist`, `tools-programmer`, `art-director`, `ue-blueprint-specialist`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Interchange Framework" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7)). `Interchange` plugin present, enabled by default. 7 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| UE 5.8.4 | Epic page "Interchange Framework" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.8)). `Interchange` plugin present, enabled by default; 5.8 import changes in `ue-interchange-58`. 7 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Choose and record one convention** (Epic-style prefixes are the default) in `project.yaml` `naming` / `design/art/` so reviewers can cite it. Typical prefixes: `BP_` Blueprint, `WBP_` widget, `ABP_` anim BP, `SM_` static mesh, `SK_` skeletal mesh, `T_` texture (suffix `_D/_N/_ORM` etc.), `M_` material, `MI_` instance, `MF_` function, `NS_` Niagara system, `DA_` data asset, `DT_` data table, `IA_`/`IMC_` input, `GE_`/`GA_` GAS, `A_`/`MS_` audio (`MS_` MetaSound source). No spaces or non-ASCII characters, PascalCase, folders by feature (`Content/<Game>/Characters/<Name>/...`).
2. **Audit by file system (no editor needed).** Glob `Content/**/*.uasset` and `*.umap`; report names that break the prefix table, paths with spaces/non-ASCII, assets sitting in the `Content/` root, duplicated names across folders.
3. **Loading policy.** Gameplay data references use `TSoftObjectPtr`/`FPrimaryAssetId` through the Asset Manager (Primary Asset Types registered in Project Settings), not hard references from base classes; no sync `LoadObject` in tick (project rule). Flag hard-reference chains found in C++ headers.
4. **Validation.** Data Validation plugin with `UEditorValidatorBase` subclasses for naming/size/reference rules (proposal only - code changes by `tools-programmer` under lock); redirector fix-up before release; Reference Viewer / Size Map checks are performed by the user in the editor - list which assets to inspect.
5. **Asset gate.** New files under `Content/`/`SourceArt/` need the project's asset-policy approval (propose and ask first); this skill renames/moves nothing itself - renames are done in the editor (to keep redirectors) after approval.

## Optional diagnostic and metadata evidence (not a release gate)

These additions supplement, never replace, the validation/manual checks and asset-policy approval above. They do not authorize UE execution, asset edits, wider executor permissions or access to refused paths. New wrappers/export adapter remain UE-runtime UNVERIFIED, regardless of historical engine-verification notes elsewhere in this skill.

Through a sanctioned local executor, command preparation only: `python tools/ue_data_validation.py run --uproject "<exact-approved.uproject>" --allow-project "<exact-approved.uproject>" --ue-root "<UE_ROOT>" --log-dir "<separately-approved-log-dir>" --timeout 300 --dry-run`. Exit 0 here is NOT EXECUTED. Do not remove `--dry-run` as part of this documentation workflow. Exact-file project opt-in is not an output/cache/temp sandbox or permission to traverse a refused root.

For an already available full log: `python tools/ue_data_validation.py parse --log "<provided-full.log>"`. run/parse emit text, not JSON; they have no quality-PASS branch. Asset-quality coverage remains NOT ASSESSED: enumeration/Success/engine exit 0 prove no actual checked coverage. Exit 1 reports an uncalibrated explicit-error contract, 2 usage/policy, 3 NOT ASSESSED; retain diagnostics without turning this parser into a new build/release gate.

Stage 1b has a real, separate metadata checker: `python tools/ue_data_validation.py check-metadata --report "<provided-normalized-metadata.json>" --profile "<explicit-opt-in-mesh-profile.json>"`. Input schemas are `ccgs.mesh-metadata` v1 and `ccgs.mesh-profile` v1; output JSON is `ccgs.mesh-assessment` v1, `assessment=supplied-metadata-only`, `runtime_attested=false`. The report/profile must agree on an explicit scope restricted to `/Game/CCGSTest` or its descendants. The example `tools/fixtures/aaa_ue574/metadata/project-profile.example.json` is not project-wide activation; the older `validator-profile.opt-in.json` is not a consumed runtime profile.

Metadata exit 0/1 means PASS/FAIL only for supplied mesh names, material-slot presence/assignment and skeletal skeleton-reference presence under that profile; 3 means incomplete/invalid/unassessable metadata, 2 CLI usage. Counts describe evaluated metadata/rules, not attested assets, compatible/existing references, all project assets or AAA quality. `ue_metadata_export.py` is a read-only-assets UE Python adapter writing an explicit report, not a standalone export CLI or a registered DataValidation validator. Real UE export, positive/negative native validation and actual checked counts remain OPEN; synthetic/fake-Unreal inputs do not close them.

## Provenance

Before accepting Content/ or SourceArt/ files, record provenance in docs/ASSET_PROVENANCE.csv (version2 contract: tools/ASSET_PROVENANCE.md). Run the read-only opt-in `python tools/asset_provenance.py --root "<explicit-approved-root>"`; after the separately reviewed integration patch, `python tools/third_party_check.py --root "<explicit-approved-root>" --assets` selects the same mode. The existing no-flag plugin/library behavior must remain unchanged. All regular files/extensions in those two scopes need registration; no automatic own tags. Choose exactly one tag: producent_1_1, pochodny_od_producenta, wlasny_PP, licencja_nieznana. Retain original files for derivatives and independent-creation proof/reference notes for own work. Unknown rights block the project policy; Daz is not globally banned, but needs per-file Interactive Licence/commercial-use assertions and evidence. Preserve receipts, terms, working files and history; report orphan rows without deleting them. A technical PASS checks inventory/declarations/evidence presence, NOT authenticity/legal terms or commercial-release permission; seek copyright-lawyer review before commercial release. Empty/incomplete scans are NOT ASSESSED. Do not execute on refused roots or infer permission from this instruction.

## Output
Violation table (path, rule, suggested fix), counts per rule, verdict, tasks per owner.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- `UEditorValidatorBase` is present in the DataValidation plugin (verified by file reference). Never move or rename `.uasset`/`.umap` with shell commands: references break; use the editor or commandlets, then fix redirectors with `ResavePackages -fixupredirects` (Epic docs; source: https://indexagentica.com/skills/unreal-engine-dev/ summarising Epic docs - secondary source, unverified in the install).

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-source-control`.

<!-- comfy:start -->
## Generowanie zasobow w ComfyUI (lokalnie)

Before generation the owner agent runs `python tools/toolchain.py require --agent <agent> --category <category>` (code 3 = GAP). Runner: `python tools/comfy.py list|check|run <workflow>`; local host only, the owner starts ComfyUI.

| Workflow | Zastosowanie | Wlasciciel | Licencja |
|---|---|---|---|
| `wan22_ti2v_5b` | wideo | community-manager | Apache-2.0 |
| `ace_step_15_music` | muzyka | audio-director | MIT |
| `stable_audio3_sfx` | SFX | sound-designer | Stability Community (rejestracja przy uzytku komercyjnym) |
| `moge2_depth_normal` | depth/normal (DirectX) z obrazu | technical-artist | MIT |

Niedostepne: Flux 2 Klein 4B (brak `qwen_3_4b.safetensors`), transkrypcja Whisper (brak wezla/modelu). Wygenerowany plik importuj dalej zgodnie z ta procedura.
<!-- comfy:end -->


## MetaSounds (UE built-in audio)

MetaSounds is the Epic MetaSound plugin built into UE 5.7/5.8 (Engine/Plugins/Runtime/Metasound, free, no download). Use it for procedural/interactive sound: author MetaSound Source assets in the editor, keep raw WAVs in Content/Audio and expose parameters to gameplay. Check readiness with `python tools/toolchain.py require --agent <agent> --category audio` (entry id audio-metasounds).

## Execution pack: Data Validation from Python (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Blueprint on `UEditorValidatorSubsystem` | `ValidateAssetsWithSettings`, `ValidateChangelist`, `ValidateChangelists`, `AddValidator`, `RemoveValidator`, `IsObjectValid`, `IsAssetValid` | same | `Engine/Plugins/Editor/DataValidation/Source/DataValidation/Public/EditorValidatorSubsystem.h` |
| Blueprint on `UEditorValidatorBase` | `AssetFails`, `AssetPasses`, `AssetWarning`, `GetValidationResult` | same | `EditorValidatorBase.h` |
| Settings (`FValidateAssetsSettings`) | `bSkipExcludedDirectories`, `bShowIfNoFailures`, `bCollectPerAssetDetails`, `ValidationUsecase`, `bLoadAssetsForValidation`, `bCaptureWarningsDuringValidationAsErrors` (default true), `MaxAssetsToValidate` | same fields; `bCaptureWarningsDuringValidationAsErrors` default false | `EditorValidatorSubsystem.h` |
| Results (`FValidateAssetsResults`) | `NumRequested`, `NumChecked`, `NumValid`, `NumInvalid`, `NumSkipped`, `NumWarnings`, `NumUnableToValidate`, `bAssetLimitReached` | same | `EditorValidatorSubsystem.h` |
| Use case enum | `EDataValidationUsecase`: `None`, `Manual`, `Commandlet`, `Save`, `PreSubmit`, `Script` | same | `Engine/Source/Runtime/CoreUObject/Public/Misc/DataValidation.h` |
| Commandlet | `UDataValidationCommandlet` (`-run=DataValidation`) | same | `DataValidationCommandlet.h` |
| Engine automation tests | none in the plugin | none | plugin sources |

Python validation of one folder (the folder comes from the task card). This needs `PythonScriptPlugin`, which is on the `engine_plugins` allowlist for both pins (`Q-ARCHITECTURE-002`) but must be enabled in the project `.uproject`; without it the step is "not applicable" and the same values are read in the editor. Run through `python tools/ue_run.py python --script <file>`; confirm every property name with `dir()` on the pin.

```python
import unreal
pin = unreal.SystemLibrary.get_engine_version()
reg = unreal.AssetRegistryHelpers.get_asset_registry()
assets = reg.get_assets_by_path("/Game/<Folder>", recursive=True)
sub = unreal.get_editor_subsystem(unreal.EditorValidatorSubsystem)
settings = unreal.ValidateAssetsSettings()
settings.set_editor_property("validation_usecase", unreal.DataValidationUsecase.SCRIPT)
settings.set_editor_property("show_if_no_failures", False)
settings.set_editor_property("capture_warnings_during_validation_as_errors", False)
flagged, results = sub.validate_assets_with_settings(assets, settings)
unreal.log("CCGS_DATAVALID pin={} requested={} checked={} invalid={} warnings={} unable={} limit_reached={}".format(
    pin, results.num_requested, results.num_checked, results.num_invalid, results.num_warnings,
    results.num_unable_to_validate, results.asset_limit_reached))
```

`validate_assets_with_settings` returns the number of assets with failures or warnings plus the results struct (an `int32` return with an out parameter becomes a tuple in UE Python). The script sets the warnings flag explicitly because its default differs between pins. FAIL when `invalid` is above 0; `unable` above 0 is NOT ASSESSED for those assets, never PASS. The commandlet run in section 4 stays the release gate; the Python run is the quick check for one folder.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when UE content naming, folders, soft references or validation are set up or audited.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Choose and record one convention (Epic-style prefixes are the default) in `project.yaml` `naming` / `design/art/` so reviewers can cite it. Typical ...
3. Audit by file system (no editor needed). Glob `Content//*.uasset` and `*.umap`; report names that break the prefix table, paths with ...
4. Loading policy. Gameplay data references use `TSoftObjectPtr`/`FPrimaryAssetId` through the Asset Manager (Primary Asset Types registered in Project ...
5. Validation. Data Validation plugin with `UEditorValidatorBase` subclasses for naming/size/reference rules (proposal only - code changes by ...
6. Asset gate. New files under `Content/`/`SourceArt/` need the project's asset-policy approval (propose and ask first); this skill renames/moves ...
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER hard-reference large assets from always-loaded classes without a reason.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: `python tools/asset_provenance.py --root <approved-root>` exit 0, `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every asset follows the prefix and folder rules
- [ ] Soft references are used for large or optional content
- [ ] Redirectors are fixed up
- [ ] `CCGS_DATAVALID` was logged for each folder the task touched, with `invalid=0`
- [ ] The Python run set `capture_warnings_during_validation_as_errors` explicitly, so the result means the same on both pins

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Interchange Framework" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7)). `Interchange` plugin present, enabled by default. 7 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| 5.8.4 | Epic page "Interchange Framework" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.8)). `Interchange` plugin present, enabled by default; 5.8 import changes in `ue-interchange-58`. 7 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- 5.7.4: `bCaptureWarningsDuringValidationAsErrors` defaults to true, on 5.8.4 to false; the same assets can fail on one pin and pass on the other unless the flag is set.
- Both pins: the DataValidation plugin has no engine automation tests; validator behaviour is proven by running the validator, not by an automation filter.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/interchange-framework-in-unreal-engine?application_version=5.8
- https://indexagentica.com/skills/unreal-engine-dev/
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `tools/fixtures/aaa_ue574/metadata/project-profile.example.json`
- Repository: `tools/team.py`
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Editor/DataValidation/Source/DataValidation/Public/EditorValidatorSubsystem.h`, `EditorValidatorBase.h`, `DataValidationCommandlet.h`; `Engine/Source/Runtime/CoreUObject/Public/Misc/DataValidation.h`.
<!-- skill-contract:end -->
