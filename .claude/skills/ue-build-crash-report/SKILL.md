---
name: ue-build-crash-report
description: "MUST use when CrashReportClient config or symbol upload paths must be proven with a CCGS_BUILD CRASH line. Quote FCrashReportCoreConfig, UCrashReporterSettings, UCrashReportsPrivacySettings and official [CrashReportClient] keys. No secrets."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [devops-engineer, release-manager, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** DevOps / release (official CrashReportClient ini and symbol-path settings). Complements `ue-build-shipping-harden` (Shipping packaging switches including `IncludeCrashReporter`) and `ue-build-uat-profiles` (`-crashreporter`).

# CrashReportClient config and symbols

Own the types; do not attach fields to the wrong class.

- `FCrashReportCoreConfig` (singleton in `CrashReportCoreConfig.h` / `.cpp`) reads **section `[CrashReportClient]`** from `GEngineIni`. Registered keys include `CrashReportClientVersion`, `CrashReportReceiverIP`, `DataRouterUrl`, `bAllowToBeContacted`, `bHideAllowToBeContactedOption`, `bSendLogFile`, `UserCommentSizeLimit`, `bHideLogFilesOption`, `bHideRestartOption`, `bIsAllowedToCloseWithoutSending`, `bIsAllowedToSendWithoutDetailedInfo`, `bShowEndpointInTooltip`, `CompanyName`, `bIsAllowedToCopyFilesToClipboard`, plus optional `FullCrashDump_%i_Branch` / `FullCrashDump_%i_Location`. Official `Engine/Programs/CrashReportClient/Config/DefaultEngine.ini` also sets `CanSendWhenUIFailedToInitialize`, `UIInitRetryCount`, `UIInitRetryInterval`.
- `UCrashReporterSettings` (`config = EditorPerProjectUserSettings`) owns `UploadSymbolsPath`, `DownstreamStorage`, and `RemoteStorage`. This is the symbol-path class — not `FCrashReportCoreConfig`.
- `UCrashReportsPrivacySettings` (`config=EditorSettings`) owns `bSendUnattendedBugReports`. It is a different type from both of the above (editor privacy), even though Zen auto-launch reads that property.

UAT `-crashreporter` (parse name `crashreporter`) requests a crash reporter build. `UProjectPackagingSettings::IncludeCrashReporter` is the packaging-settings bool (not `bIncludeCrashReporter`). `FORCE_CRASH_REPORT_UNATTENDED` may be added to a Target.cs or UBT command line (comment in `CrashReportCoreConfig.h`); do not invent a different macro name.

UAT `-nodebuginfo` skips copying debug files to the stage. Do not invent `stat Crash` or unofficial symbol-server products.

Do not put receiver IPs, DataRouter URLs with secrets, or upload credentials in examples — use placeholders only.

`n.VerifyPeer=false` appears in the official CrashReportClient `DefaultEngine.ini`. That is an official file fact; do not recommend turning TLS peer verification off as a hardening step.

On 5.7.4 use `-RenderOffScreen` for an editor host, never `-nullrhi`.

Proof line:

`CCGS_BUILD CRASH pin=<5.7.4|5.8.4> crashreporter=<0|1> crc_ini=<0|1> symbols=<0|1>`

FAIL if the line is missing, if a key was attached to the wrong class, if secrets appeared in examples, or if `-crashreporter` was misspelt.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, prove CrashReportClient setup for <UPROJECT>: set official [CrashReportClient] keys via FCrashReportCoreConfig, symbol paths on UCrashReporterSettings, and IncludeCrashReporter / -crashreporter if a Shipping package should include the client. Use placeholders, not secrets. Emit CCGS_BUILD CRASH and FAIL if a key is attached to the wrong class.`
2. `Leave ForDistribution / -nodebuginfo shipping switches to ue-build-shipping-harden except IncludeCrashReporter.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when CrashReportClient configuration or symbol upload paths must be proven with `CCGS_BUILD CRASH`. Do NOT use it for: Shipping distribution flags except `IncludeCrashReporter` (`ue-build-shipping-harden`), or inventing a third-party crash SaaS.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: whether crash reporter must be included, which `[CrashReportClient]` keys must be set, and whether `UCrashReporterSettings` symbol paths are required.
3. Confirm owning types on this pin: `FCrashReportCoreConfig` for `[CrashReportClient]`, `UCrashReporterSettings` for symbol paths, `UCrashReportsPrivacySettings` only for `bSendUnattendedBugReports`. Quote `-crashreporter` and `IncludeCrashReporter` correctly.
4. After a lock and "May I write this to [paths]?", apply approved config only, with placeholders instead of secrets. On 5.7.4 pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_BUILD CRASH`. FAIL if a field was attached to the wrong class or secrets were pasted.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER attach `UploadSymbolsPath` to `FCrashReportCoreConfig` or `[CrashReportClient]` keys to `UCrashReporterSettings`.
- NEVER quote `IncludeCrashReporter` as `bIncludeCrashReporter`.
- NEVER put receiver IPs, DataRouter secrets or upload credentials in examples.
- NEVER recommend disabling TLS peer verification as a hardening step.

### 4. Definition of Done (evidence required)

- Required evidence: the owning type and ini section actually set, UAT `-crashreporter` or packaging `IncludeCrashReporter` if used, and a `CCGS_BUILD CRASH pin=... crashreporter=<0|1> crc_ini=<0|1> symbols=<0|1>` line.
- FAIL if the line is missing, a key was attached to the wrong class, `-crashreporter` was misspelt, or secrets appeared in examples.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `[CrashReportClient]` keys were attributed to `FCrashReportCoreConfig`
- [ ] Symbol paths used `UCrashReporterSettings`
- [ ] Privacy flag used `UCrashReportsPrivacySettings` when relevant
- [ ] No secrets; TLS verification was not disabled as hardening

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | CrashReportClient.exe, `DefaultEngine.ini`, `FCrashReportCoreConfig`, `UCrashReporterSettings` and `UCrashReportsPrivacySettings` are present. A live crash submission was not executed in this staging pass. |
| 5.8.4 | The same types and section keys are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the identifiers named in this skill are present on both pins unless a bullet below marks one pin only.

- Three different types share the crash-report domain; owning class matters.
- Official CRC ini contains `n.VerifyPeer=false` — record it as a file fact, not a hardening recommendation.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/CrashReportCore/Public/CrashReportCoreConfig.h`
- `Engine/Source/Runtime/CrashReportCore/Private/CrashReportCoreConfig.cpp`
- `Engine/Source/Editor/UnrealEd/Public/CrashReporterSettings.h`
- `Engine/Source/Editor/UnrealEd/Classes/Analytics/CrashReportsPrivacySettings.h`
- `Engine/Programs/CrashReportClient/Config/DefaultEngine.ini`
<!-- skill-contract:end -->
