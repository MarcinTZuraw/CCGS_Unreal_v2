---
name: ue-build-package-validate
description: "MUST use when a cooked or archived package must be inventoried with official tools from Python or PowerShell and proven with a CCGS_BUILD VALIDATE line (exe, pak/ucas, UnrealPak, logs). Complements ue-build-package verification; no secrets."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-lead, devops-engineer, release-manager]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** QA / release (post-UAT artifact checks with official UnrealPak and logs). Complements `ue-build-package` (launch the packaged exe and read logs at a high level) and `ue-build-ci-headless` (the CI job that produced the archive).

# Packaging validation in Python or PowerShell

After UAT finishes, prove the archive on disk. This is not a cook profile and not an Automation test run.

Checks that are official and sourceable on both pins:

- The archived or staged directory contains the expected game executable for the platform.
- Pak and/or IoStore containers: `.pak` and/or `.ucas` / `.utoc` as required by the `-pak` / `-iostore` profile. Absence of `.ucas` when `-iostore` was required is FAIL.
- `Engine/Binaries/Win64/UnrealPak.exe` is present in both official trees and may be used to list a `.pak` (do not invent UnrealPak flags; confirm any switch against that binary's help or source on the pin, or report NOT SOURCEABLE).
- UAT / game `-log` output is scanned for `Error` / `Fatal` counts. A missing log when logging was required is NOT ASSESSED, not PASS.

Use project-approved Python or PowerShell only to walk the archive, invoke UnrealPak if needed, and write a machine-readable summary next to the official proof line. Do not invent an Unreal Python packaging API or a `UPackageValidator` class. Do not open or dump encrypted/signed paks with guessed keys — if the pack is signed, stop at presence checks and hand crypto to `ue-sec-pak-signing-encryption`.

On 5.7.4, if the packaged exe or an editor host is launched, do not pass `-nullrhi`; use `-RenderOffScreen` only for an editor/cooker host.

Proof line:

`CCGS_BUILD VALIDATE pin=<5.7.4|5.8.4> archive=<path> exe=<0|1> pak_or_ucas=<0|1> log_errors=<int>`

FAIL if the line is missing, if `exe` is 0 when an executable was required, if `pak_or_ucas` is 0 when `-pak` or `-iostore` was required, if a non-sourceable UnrealPak flag or invented validator class was used, or if secrets/keys were supplied.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, inventory archive <ARCHIVE_DIR> with approved Python or PowerShell: confirm the game exe, confirm .pak and/or .ucas/.utoc as required by the profile, optionally list a pak with official UnrealPak.exe after sourcing its flags, and count Error/Fatal in logs. No keys. Emit CCGS_BUILD VALIDATE and FAIL if exe or required containers are missing.`
2. `Leave the cook command to ue-build-ci-headless or ue-build-uat-profiles. Leave signing checks to ue-sec-pak-signing-encryption.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a cooked or archived package must be inventoried with Python or PowerShell and emit `CCGS_BUILD VALIDATE`. Do NOT use it for: running the cook (`ue-build-uat-profiles` / `ue-build-ci-headless`), Automation tests (`ue-headless-tests`), or signing verification (`ue-sec-pak-signing-encryption`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the archive or stage path, whether exe and pak/IoStore containers are required, and whether UnrealPak listing is requested.
3. Confirm `UnrealPak.exe` on this pin before using it. Do not invent validator classes or UnrealPak flags. Do not pass keys.
4. After a lock and "May I write this to [paths]?", run the inventory only on the approved archive. On 5.7.4 do not launch hosts with `-nullrhi`.
5. Capture `CCGS_BUILD VALIDATE`. FAIL if required artifacts are missing or a non-sourceable flag was used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a `UPackageValidator` (or similar) Unreal Python API.
- NEVER invent UnrealPak command-line flags; confirm them on the pin or report NOT SOURCEABLE.
- NEVER supply signing keys to inspect a pak.
- NEVER treat a missing log as PASS.

### 4. Definition of Done (evidence required)

- Required evidence: the archive path, the inventory (exe / `.pak` / `.ucas` presence), any UnrealPak command and exit code, log error counts, and a `CCGS_BUILD VALIDATE pin=... archive=... exe=<0|1> pak_or_ucas=<0|1> log_errors=<int>` line.
- FAIL if the line is missing, required exe or container files are absent, a non-sourceable flag or invented class was used, a missing log was treated as PASS, or keys were supplied.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Archive path is explicit
- [ ] Exe and pak/ucas presence match the cook profile
- [ ] UnrealPak flags were sourced or skipped
- [ ] No keys; missing logs are NOT ASSESSED

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UnrealPak.exe`, staged `.pak` / IoStore containers and UAT logs are the official evidence sources. A live archive inventory was not executed in this staging pass. |
| 5.8.4 | The same official tools are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the identifiers named in this skill are present on both pins unless a bullet below marks one pin only.

- Do not confuse this inventory with `ue-headless-tests` JSON verdicts or with `ue-build-package`'s interactive smoke launch — this skill records artifact presence and sourced UnrealPak listing.
- IoStore builds may have `.ucas`/`.utoc` rather than only `.pak`; require what the profile actually asked for.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Binaries/Win64/UnrealPak.exe`
- `Engine/Programs/UnrealPak`
- `Engine/Source/Programs/AutomationTool/Scripts/CopyBuildToStagingDirectory.Automation.cs`
<!-- skill-contract:end -->
