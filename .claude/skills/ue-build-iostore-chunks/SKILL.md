---
name: ue-build-iostore-chunks
description: "MUST use when pak/IoStore containers or chunk assignment must be proven with a CCGS_BUILD IOSTORE line. Complements ue-build-package and ue-sec-pak-signing-encryption; do not redo signing keys."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [release-manager, devops-engineer, tools-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Release / packaging (official pak/IoStore flags and chunk rules). Complements `ue-build-package` (includes `-pak -iostore` in the default command) and work-branch `ue-sec-pak-signing-encryption` (signing/encryption keys — do not duplicate).

# Pak, IoStore and chunking

UAT flags on both pins: `-pak`, `-iostore`, `-skippak`, `-skipiostore`, `-compressed`, `-ForceUncompressed`, `-makebinaryconfig`, `-createchunkinstall` (help text: requires `-stage` and `-manifests`), plus `-chunkinstalldirectory`, `-chunkinstallversion`, `-chunkinstallrelease`.

Project settings live on `UProjectPackagingSettings` (`DeveloperToolSettings`, `config=Game`, defaultconfig; ini path cited in tree comments as `/Script/UnrealEd.ProjectPackagingSettings`). Quote the owning property names exactly:

- `UsePakFile` (not `bUsePakFile`)
- `bUseIoStore`, `bUseZenStore` (Zen store for cooked output is also gated with IoStore in `return bUseZenStore && bUseIoStore`)
- `bGenerateChunks`, `bGenerateNoChunks`, `bChunkHardReferencesOnly`, `bForceOneChunkPerFile`, `MaxChunkSize`
- `bBuildHttpChunkInstallData`, `HttpChunkInstallDataDirectory`, `HttpChunkInstallDataVersion`
- `bCompressed`

Chunk IDs are **not** a field on `UPrimaryAssetLabel` itself. They live on `FPrimaryAssetRules::ChunkId` (default `-1`; the default chunk is 0) via `UPrimaryAssetLabel::Rules`. `EPrimaryAssetCookRule CookRule` is the cook-rule field on the same struct. Do not invent `UPrimaryAssetLabel::ChunkId`.

5.8-only: `-RunChunkAssigner` (help: run OplogChunkAssigner before staging to generate pak chunk manifests from the Zen oplog). Do not require it on 5.7.4.

Do not put encryption/signing keys in examples. Signing flags (`-signpak`, `-signedpak`, `-signed`, `-skipencryption`) belong to `ue-sec-pak-signing-encryption`.

On 5.7.4 use `-RenderOffScreen` for an editor/cooker host, never `-nullrhi`.

Proof line:

`CCGS_BUILD IOSTORE pin=<5.7.4|5.8.4> pak=<0|1> iostore=<0|1> chunks=<0|1> chunkassigner=<0|1|na>`

FAIL if the line is missing, if `-createchunkinstall` was used without `-stage` and `-manifests`, if `UPrimaryAssetLabel::ChunkId` was invented, if `UsePakFile` was quoted as `bUsePakFile`, or if `-RunChunkAssigner` was required on 5.7.4.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, enable -pak and -iostore for <UPROJECT> and, if chunking is required, set FPrimaryAssetRules::ChunkId on UPrimaryAssetLabel::Rules and UProjectPackagingSettings::bGenerateChunks. If using -createchunkinstall, also pass -stage and -manifests. Do not require -RunChunkAssigner on 5.7.4. Emit CCGS_BUILD IOSTORE and FAIL if a field is attached to the wrong class.`
2. `Leave pak signing and encryption keys to ue-sec-pak-signing-encryption. Leave Zen/DDC iteration to ue-build-cook-zen-ddc.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when pak/IoStore containers or chunk assignment must be proven with `CCGS_BUILD IOSTORE`. Do NOT use it for: pak signing/encryption (`ue-sec-pak-signing-encryption`), the default package command (`ue-build-package`), or inventing `UPrimaryAssetLabel::ChunkId`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether `-pak` / `-iostore` / chunks / HTTP chunk install are required, and any `FPrimaryAssetRules::ChunkId` plan.
3. Confirm owning types on this pin: `UProjectPackagingSettings::UsePakFile` and `bUseIoStore`; chunk IDs on `FPrimaryAssetRules::ChunkId`. Do not require `-RunChunkAssigner` on 5.7.4. `-createchunkinstall` needs `-stage` and `-manifests`.
4. After a lock and "May I write this to [paths]?", apply approved settings only. Leave keys to the signing skill. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_BUILD IOSTORE`. FAIL if a property was mis-owned or a 5.8-only flag was required on 5.7.4.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UPrimaryAssetLabel::ChunkId`; the field is `FPrimaryAssetRules::ChunkId` on `UPrimaryAssetLabel::Rules`.
- NEVER quote `UsePakFile` as `bUsePakFile`.
- NEVER require `-RunChunkAssigner` on 5.7.4.
- NEVER embed signing or encryption key material in examples.

### 4. Definition of Done (evidence required)

- Required evidence: the UAT flags and `UProjectPackagingSettings` / `FPrimaryAssetRules` values used, and a `CCGS_BUILD IOSTORE pin=... pak=<0|1> iostore=<0|1> chunks=<0|1> chunkassigner=<0|1|na>` line.
- FAIL if the line is missing, `-createchunkinstall` lacked `-stage`/`-manifests`, a field was attached to the wrong class, or `-RunChunkAssigner` was required on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `UsePakFile` and `bUseIoStore` used the official property names
- [ ] Chunk IDs were set on `FPrimaryAssetRules::ChunkId`
- [ ] `-createchunkinstall` was only used with `-stage` and `-manifests`
- [ ] No keys in examples; `-RunChunkAssigner` not required on 5.7.4

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `-pak`, `-iostore`, `-createchunkinstall` and the packaging/chunk types above are present. `-RunChunkAssigner` is not a 5.7 requirement. |
| 5.8.4 | The same types are present. `-RunChunkAssigner` exists and must not be required on 5.7.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the identifiers named in this skill are present on both pins unless a bullet below marks one pin only.

- Owning class matters: `UsePakFile` vs `bUseIoStore` prefixes differ; chunk ID is on `FPrimaryAssetRules`, not on `UPrimaryAssetLabel` directly.
- `-createchunkinstall` is not supported without `-stage` and `-manifests` (help text); the flag is still present.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Programs/AutomationTool/AutomationUtils/ProjectParams.cs`
- `Engine/Source/Developer/DeveloperToolSettings/Classes/Settings/ProjectPackagingSettings.h`
- `Engine/Source/Runtime/Engine/Classes/Engine/AssetManagerTypes.h` (`FPrimaryAssetRules`)
- `Engine/Source/Runtime/Engine/Classes/Engine/PrimaryAssetLabel.h`
<!-- skill-contract:end -->
