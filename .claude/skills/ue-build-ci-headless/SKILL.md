---
name: ue-build-ci-headless
description: "MUST use when a CI job must run official unattended UAT BuildCookRun packaging (not Automation/Gauntlet tests) and emit a CCGS_BUILD CI line (-unattended, -UTF8Output, -NoP4). Complements ue-headless-tests; do not duplicate it."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [devops-engineer, qa-lead, release-manager]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UAT BuildCookRun, BuildGraph, cook/Zen/DDC, pak/IoStore/chunking, release versions and DLC, UnrealBuildAccelerator, CrashReportClient, shipping packaging settings, and the official UAT/UBT flags named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** DevOps / CI (unattended UAT packaging on a build agent). Complements `ue-headless-tests` (editor Automation / Functional / Gauntlet test runs — leave tests there) and `ue-build-uat-profiles`.

# CI headless packaging (not test runs)

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

This skill proves a headless **package** job on CI. It does not run Automation, Functional or Gauntlet tests and does not replace `ue-headless-tests` or `scripts/run_tests.py`. If the job also needs tests, hand that part to `ue-headless-tests` and keep this proof about cook/stage/archive.

Official unattended packaging flags (both pins, exact case):

- `-unattended` (BuildCookRun `ProjectParams`)
- `-UTF8Output` (global, `Program.cs` / `Automation.cs`)
- `-NoP4` (global, `IsSetGlobal("-NoP4")`)
- Typical profile flags from `ue-build-uat-profiles`: `-build -cook -stage -pak -iostore -archive -archivedirectory=...`

Do not invent a `-headless` UAT package flag. Do not use `-nullrhi` as a packaging proof on 5.7.4; if a cooker or editor host is started, use `-RenderOffScreen`. A packaged game exe is launched with `-log` for smoke only after the archive exists — that smoke is not an Automation test run.

CI agents should record UAT exit code, log path and archive path. Do not store secrets in job YAML examples.

Proof line:

`CCGS_BUILD CI pin=<5.7.4|5.8.4> unattended=<0|1> utf8=<0|1> nop4=<0|1> tests=skipped`

FAIL if the line is missing, if `unattended` is 0 when a CI package was required, if `-UTF8Output` / `-NoP4` were misspelt, if this skill was used to claim Automation test results, or if `-nullrhi` was used on 5.7.4.

## Prompt templates

Fill the bracketed tokens. The contract below still wins: emit the proof line, honour FAIL thresholds, and do not invent APIs.

1. `On pin <5.7.4|5.8.4>, run an unattended CI BuildCookRun of <UPROJECT> with -unattended -UTF8Output -NoP4 -build -cook -stage -pak -iostore -archive -archivedirectory=<OUT>. Do not run Automation tests here (leave them to ue-headless-tests). On 5.7.4 never pass -nullrhi. Emit CCGS_BUILD CI tests=skipped and FAIL if unattended is 0.`
2. `Leave flag-profile design details to ue-build-uat-profiles. Leave artifact inventory to ue-build-package-validate.`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a CI job must run official unattended UAT packaging and emit `CCGS_BUILD CI`. Do NOT use it for: Automation/Functional/Gauntlet test runs (`ue-headless-tests`), VS Code Git or task wiring (`vsc-git-ccgs`, `vsc-ue-project-files`), or choosing a flag profile in isolation (`ue-build-uat-profiles`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the CI pin, the `.uproject`, the archive directory, and confirmation that tests are out of scope for this proof (`tests=skipped` unless a separate `ue-headless-tests` run is recorded elsewhere).
3. Confirm `-unattended`, `-UTF8Output` and `-NoP4` on this pin with that exact case. Do not invent `-headless`. Do not pass `-nullrhi` on 5.7.4.
4. After a lock and "May I write this to [paths]?", run or record the unattended BuildCookRun only on approved agent paths. On 5.7.4 pass `-RenderOffScreen` to an editor/cooker host and never `-nullrhi`.
5. Capture `CCGS_BUILD CI`. FAIL if `unattended` is 0 when required, or if this proof is used as a test-run verdict.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_BUILD` line is missing or when a written FAIL threshold is crossed.
- NEVER use this skill to report Automation, Functional or Gauntlet test verdicts; that is `ue-headless-tests`.
- NEVER invent a `-headless` UAT packaging flag.
- NEVER misspell `-UTF8Output` or `-NoP4`.
- NEVER pass `-nullrhi` on 5.7.4.

### 4. Definition of Done (evidence required)

- Required evidence: the unattended BuildCookRun command, UAT exit code, archive and log paths, and a `CCGS_BUILD CI pin=... unattended=<0|1> utf8=<0|1> nop4=<0|1> tests=skipped` line.
- FAIL if the line is missing, `unattended` is 0 when a CI package was required, global flags were misspelt, test results were claimed here, or `-nullrhi` was used on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `-unattended`, `-UTF8Output`, `-NoP4` use registered spelling
- [ ] Tests were left to `ue-headless-tests` (`tests=skipped` on this line)
- [ ] No invented `-headless` flag
- [ ] 5.7.4 did not use `-nullrhi`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | The unattended and global flags named above are present. A live CI agent run was not executed in this staging pass. |
| 5.8.4 | The same flags are present. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: the identifiers named in this skill are present on both pins unless a bullet below marks one pin only.

- `ue-headless-tests` already owns test runners; duplicating that contract here would collide. This line must say `tests=skipped` when only packaging was run.
- Flag case: `-UTF8Output`, `-NoP4`, not lowercase aliases.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Programs/AutomationTool/AutomationUtils/ProjectParams.cs` (`-unattended`)
- `Engine/Source/Programs/AutomationTool/Program.cs` (`-UTF8Output`)
- `Engine/Source/Programs/AutomationTool/AutomationUtils/Automation.cs` (`-NoP4`)
- `Engine/Build/BatchFiles/RunUAT.bat`
<!-- skill-contract:end -->
