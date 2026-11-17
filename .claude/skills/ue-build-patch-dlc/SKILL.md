---
name: ue-build-patch-dlc
description: "MUST use when official release-version, patch or DLC packaging must be proven with a CCGS_BUILD PATCHDLC line (-createreleaseversion, -basedonreleaseversion, -DLCName, -GeneratePatch). Complements ue-build-uat-profiles; no secrets in examples."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [release-manager, devops-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Release / packaging (official UAT release-version and DLC flags). Complements `ue-build-uat-profiles` (base BuildCookRun profiles) and `ue-build-iostore-chunks` (containers). Process checklists stay in `day-one-patch` / `hotfix`.

# Release versions, patching and DLC

Official UAT parse names in `ProjectParams.cs` (both pins, quote this spelling):

- `-createreleaseversion` and `-createreleaseversionroot`
- `-basedonreleaseversion` and `-basedonreleaseversionroot`
- `-originalreleaseversion`
- `-GeneratePatch` and `-AddPatchLevel` (these two use this PascalCase parse string)
- `-DLCName` and `-DLCIncludeEngineContent` (PascalCase parse strings)

A patch or DLC cook that is based on a release must name the release with `-basedonreleaseversion` (and the root if the default path is not used). Creating a release folder uses `-createreleaseversion`. Do not invent `-BasedOnReleaseVersion` as a different flag; the registered parse name is `-basedonreleaseversion`.

Do not put branch secrets, pak keys or publisher credentials in example command lines. BuildPatchTool exists as `Engine/Programs/BuildPatchTool` with a config in these launcher trees; do not invent undocumented BuildPatchTool flags.

On 5.7.4, if an editor/cooker host is launched, use `-RenderOffScreen`, never `-nullrhi`.

Proof line:

`CCGS_BUILD PATCHDLC pin=<5.7.4|5.8.4> createrelease=<ver|-> basedon=<ver|-> dlc=<name|-> generatepatch=<0|1>`

FAIL if the line is missing, if a based-on patch or DLC was required but `basedon` is empty, if `-basedonreleaseversion` was misspelt, or if secrets appeared in the command line.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, create release version <REL_VER> with -createreleaseversion and, if a patch or DLC is required, cook with -basedonreleaseversion=<REL_VER> and optional -DLCName=<DLC> and -GeneratePatch. Do not put keys in the command line. Emit CCGS_BUILD PATCHDLC and FAIL if basedon is empty when a based-on cook was required.`
2. `Leave base BuildCookRun profiles to ue-build-uat-profiles. Leave signing keys to ue-sec-pak-signing-encryption.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when official release-version, patch or DLC packaging must be proven with `CCGS_BUILD PATCHDLC`. Do NOT use it for: narrative patch notes (`patch-notes`, `day-one-patch`), pak signing (`ue-sec-pak-signing-encryption`), or a base game package with no release-version flags (`ue-build-uat-profiles`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the release version string to create, the version to base a patch or DLC on, the optional `-DLCName`, and whether `-GeneratePatch` / `-AddPatchLevel` are required.
3. Confirm the parse names on this pin (`-createreleaseversion`, `-basedonreleaseversion`, `-DLCName`, `-GeneratePatch`). Do not invent a differently cased alias as a second official name.
4. After a lock and "May I write this to [paths]?", run or record the command only on approved paths, with no secrets in the line. On 5.7.4 pass `-RenderOffScreen` to an editor/cooker host and never `-nullrhi`.
5. Capture `CCGS_BUILD PATCHDLC`. FAIL if `basedon` is empty when a based-on patch or DLC was required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `-BasedOnReleaseVersion` as a different flag; the registered parse name is `-basedonreleaseversion`.
- NEVER put secrets, signing keys or publisher credentials in example command lines.
- NEVER treat `day-one-patch` / `hotfix` process checklists as a substitute for these UAT flags.

### 4. Definition of Done (evidence required)

- Required evidence: the exact UAT command with registered release/DLC flags, log or staged path, and a `CCGS_BUILD PATCHDLC pin=... createrelease=... basedon=... dlc=... generatepatch=<0|1>` line.
- FAIL if the line is missing, a based-on patch or DLC was required but `basedon` is empty, a flag was misspelt, or secrets appeared in the command line.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `-createreleaseversion` / `-basedonreleaseversion` / `-DLCName` use the registered spelling
- [ ] A based-on patch or DLC recorded a non-empty `basedon`
- [ ] No secrets in examples
- [ ] Process-only patch-note skills were not used as a substitute

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | The release-version, patch and DLC parse names listed above are present. A live patch/DLC cook was not executed in this staging pass. |
| 5.8.4 | The same parse names are present. Do not invent additional undocumented BuildPatchTool flags. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the identifiers named in this skill are present on both pins unless a bullet below marks one pin only.

- Case is part of the registration: `-basedonreleaseversion` vs property `BasedOnReleaseVersion`; `-GeneratePatch` and `-DLCName` keep this PascalCase in the parse string.
- `-createreleaseversionroot` / `-basedonreleaseversionroot` are path roots, not the version string itself.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Programs/AutomationTool/AutomationUtils/ProjectParams.cs`
- `Engine/Source/Programs/AutomationTool/Scripts/CookCommand.Automation.cs`
- `Engine/Programs/BuildPatchTool` (config present in these trees)
<!-- skill-contract:end -->
