---
name: ue-build-shipping-harden
description: "MUST use when a Shipping package is hardened with official packaging settings and UAT flags and proven with a CCGS_BUILD SHIP line (clientconfig=Shipping, ForDistribution, -distribution, -nodebuginfo). Complements ue-sec-pak-signing-encryption."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [release-manager, devops-engineer, security-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Release / packaging (official Shipping config and distribution switches). Complements `ue-build-uat-profiles` (`-clientconfig=Shipping`) and work-branch `ue-sec-pak-signing-encryption` / `ue-sec-secrets-config-hygiene` (keys and secrets — do not duplicate).

# Shipping configuration hardening

Own `UProjectPackagingSettings` (`config=Game`, defaultconfig). Quote these properties exactly:

- `BuildConfiguration` of type `EProjectPackagingBuildConfigurations` (`PPBC_Debug`, `PPBC_DebugGame`, `PPBC_Development`, `PPBC_Test`, `PPBC_Shipping`). All five values are present. `GetValidPackageConfigurations()` may mark some as **not valid for this project** (for example DebugGame restrictions in the customisation). That is a support limit, not an absent enum.
- `ForDistribution`, `FullRebuild`, `IncludeDebugFiles`
- `IncludeCrashReporter` (not `bIncludeCrashReporter`)
- `UsePakFile`, `bUseIoStore`, `bCompressed`

Matching UAT flags (both pins): `-clientconfig=Shipping` (or another official config name), `-distribution`, `-nodebuginfo`, `-crashreporter`, `-makebinaryconfig`, `-unattended`, `-UTF8Output`.

Do not invent a `bUsePakFile` or `bIncludeCrashReporter` alias. Do not redo pak signing or encryption here. Do not put keys in examples.

On 5.7.4 use `-RenderOffScreen` for an editor/cooker host, never `-nullrhi`. A Shipping package itself is not validated by `-nullrhi`.

Proof line:

`CCGS_BUILD SHIP pin=<5.7.4|5.8.4> clientconfig=Shipping distribution=<0|1> fordistribution=<0|1> nodebuginfo=<0|1> include_debug=<0|1>`

FAIL if the line is missing, if `clientconfig` is not Shipping when a Shipping package was required, if `ForDistribution` / `IncludeDebugFiles` / `IncludeCrashReporter` were misnamed, or if an enum value was called absent when it is only invalid for this project.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, harden a Shipping package of <UPROJECT>: set UProjectPackagingSettings BuildConfiguration to PPBC_Shipping, ForDistribution as planned, IncludeDebugFiles / -nodebuginfo as planned, and -clientconfig=Shipping -distribution -makebinaryconfig -unattended -UTF8Output. Do not name UsePakFile as bUsePakFile. Emit CCGS_BUILD SHIP and FAIL if clientconfig is not Shipping.`
2. `Leave CrashReportClient ini keys to ue-build-crash-report. Leave pak signing to ue-sec-pak-signing-encryption.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Shipping package must be hardened with official packaging settings and UAT flags and proven with `CCGS_BUILD SHIP`. Do NOT use it for: pak signing/encryption (`ue-sec-pak-signing-encryption`), secrets hygiene (`ue-sec-secrets-config-hygiene`), or CrashReportClient ini keys (`ue-build-crash-report`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the required Shipping configuration, whether distribution and debug files are included, and whether crash reporter should be packaged.
3. Confirm `UProjectPackagingSettings` property names and `EProjectPackagingBuildConfigurations` on this pin. Treat a configuration rejected by `GetValidPackageConfigurations()` as not valid for this project, not as absent. Confirm `-distribution` and `-nodebuginfo`.
4. After a lock and "May I write this to [paths]?", apply approved settings only, with no keys in the command line. On 5.7.4 pass `-RenderOffScreen` to an editor/cooker host and never `-nullrhi`.
5. Capture `CCGS_BUILD SHIP`. FAIL if `clientconfig` is not Shipping when required, or a property was misnamed.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER quote `UsePakFile` as `bUsePakFile` or `IncludeCrashReporter` as `bIncludeCrashReporter`.
- NEVER describe `PPBC_DebugGame` (or another present enum value) as absent because it is not valid for this project.
- NEVER put signing keys or secrets in examples; leave that to the security skills.

### 4. Definition of Done (evidence required)

- Required evidence: the `UProjectPackagingSettings` values and UAT flags used, and a `CCGS_BUILD SHIP pin=... clientconfig=Shipping distribution=<0|1> fordistribution=<0|1> nodebuginfo=<0|1> include_debug=<0|1>` line.
- FAIL if the line is missing, `clientconfig` is not Shipping when a Shipping package was required, a property was misnamed, or a present enum value was called absent.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `-clientconfig=Shipping` and `PPBC_Shipping` / `BuildConfiguration` agree
- [ ] `ForDistribution`, `IncludeDebugFiles`, `IncludeCrashReporter`, `UsePakFile` use official names
- [ ] Invalid-for-project configs were not called absent
- [ ] No secrets or signing keys in examples

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UProjectPackagingSettings`, the five `EProjectPackagingBuildConfigurations` values, and the UAT flags named above are present. A live Shipping package was not produced in this staging pass. |
| 5.8.4 | The same types and flags are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the identifiers named in this skill are present on both pins unless a bullet below marks one pin only.

- `GetValidPackageConfigurations()` can disable a present enum value for a project; that is not absence.
- Prefixes differ: `UsePakFile` vs `bUseIoStore` vs `IncludeCrashReporter` / `IncludeDebugFiles` / `ForDistribution` (no leading `b`).

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Developer/DeveloperToolSettings/Classes/Settings/ProjectPackagingSettings.h`
- `Engine/Source/Programs/AutomationTool/AutomationUtils/ProjectParams.cs`
<!-- skill-contract:end -->
