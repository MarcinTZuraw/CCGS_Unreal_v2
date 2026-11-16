---
name: ue-build-package
description: "Build, Live Coding, cook and package an Unreal project from the command line (UBT, UAT BuildCookRun) with preflight checks. MUST use when a UE project must be built, cooked or packaged from the command line."
owners: [devops-engineer, release-manager, unreal-specialist]
argument-hint: "[editor|game|package] [platform] [config]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *), Write
model: sonnet
---

# ue-build-package

**Responsible agents:** `devops-engineer`, `release-manager`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Preflight (read-only).** Resolve: `.uproject` path, engine root (`UE_ROOT` env var or the Epic Games Launcher install path, as recorded in `.claude/docs/technical-preferences.md`; never hard-code a drive), free disk space (packaging needs tens of GB), no other editor/UBT instance running, clean working tree or an explicit approval to build dirty, project asset-policy checks green. Anything unresolved = `NOT ASSESSED - <what>`; do not guess paths. Never write to a drive or folder the user has not named.
2. **Compile.** Editor target: `"<UE_ROOT>/Engine/Build/BatchFiles/Build.bat" <Project>Editor Win64 Development -Project="<path>.uproject" -WaitMutex`. Game target same with `<Project>`. Run in the background and read the log tail. Live Coding (Ctrl+Alt+F11 in the editor) is for function-body iteration only; header/reflection changes (`UCLASS`/`UPROPERTY`/`USTRUCT` layout) need an editor restart and a full build - say so instead of trusting a Live Coding "success".
3. **Package.** `"<UE_ROOT>/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun -project="<path>.uproject" -noP4 -platform=Win64 -clientconfig=Development -build -cook -stage -pak -iostore -archive -archivedirectory="<out>" -utf8output -unattended` (use `Shipping` for release candidates; add `-map=` or cook settings per the packaging settings). Confirm each flag against the installed UAT `-help` output (`NOT SOURCEABLE` otherwise).
4. **Verify the package.** Launch the packaged executable with `-log`, reach the main menu and one gameplay map, then read `Saved/Logs/*.log` for `Error`/`Fatal` and missing asset warnings; compare size to the previous build. No cooked `.pak/.ucas` is ever treated as source of truth.
5. **Record.** Write build number, config, duration, log path and result into `production/releases/` (ask before writing) and the journal; failures become a bug via `/bug-report`.
6. **Long runs.** Builds and cooks exceed hook and tool time limits: start in the background, poll, never from a hook script.

## Optional BP/ABP diagnostic evidence (not a prerequisite to cook)

Preserve the existing UBT/build, tests, UAT/cook/package and verification steps and their policies. This optional diagnostic is neither their substitute nor a new automatic blocker. New wrapper/coverage behavior is UE-runtime UNVERIFIED; historical verification notes below do not certify it.

Parse an already provided log with `python tools/ue_bp_compile_report.py parse --log "<provided-full.log>" --json`. For separately approved command preparation only: `python tools/ue_bp_compile_report.py run --uproject "<exact-approved.uproject>" --allow-project "<exact-approved.uproject>" --ue-root "<UE_ROOT>" --log-dir "<separately-approved-log-dir>" --timeout 300 --dry-run --json`. Do not remove `--dry-run` in this workflow. Project opt-in is not output/cache/temp confinement; no runtime fixture or refused-root access is authorized here.

Retain the `ccgs.bp-compile-diagnostic` v1 JSON and source logs. run/parse remain diagnostic NOT ASSESSED (exit 3, including recognized error records); dry-run exit 0 is preparation only, usage/policy is 2. Counts are log diagnostic records, not unique assets or successful compilations; BP/ABP attribution is lexical, `coverage.complete=false` and `compiled_assets=null`. Zero errors cannot PASS compilation. Record/triage findings and missing coverage separately without automatically gating cook on this uncalibrated module. Actual commandlet/compiler behavior and complete compiled-asset coverage remain OPEN.

## Output
Command lines actually used, exit codes, log paths, verdict (PASS/FAIL/NOT ASSESSED), next owner (`release-manager` for sign-off via `/release-checklist`).

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- `-utf8output`, `-clientconfig`, `-stage` exist in UAT sources (ProjectParams.cs / Automation.cs). `-noP4` was NOT FOUND in the UAT source (Perforce is opt-in via `-P4`): treat `-noP4` as redundant, harmless, and drop it if UAT warns.
- `-WaitMutex` is a real UBT option (VCProject.cs).
- Live Coding conflict: an external UBT build while Live Coding is active fails ("Unable to build while Live Coding is active"); close the editor or press Ctrl+Alt+F11 first. Header/reflection changes can end as `FailedDueToHeaderChange`: do a full build with the editor closed (source: UE 5.7 `ECompilationResult` docs, https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Core/ECompilationResult__Type?application_version=5.7).
- UBT crash with `-NoEngineChanges` was fixed in 5.7.1; the install is 5.7.4 (https://forums.unrealengine.com/t/5-7-1-hotfix-released/2681235).

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/ue-automation-tests`.

## UE 5.7.4 vs 5.8.4 (from Epic release notes; not verified against a 5.8 install)

- Toolchain: 5.7.4 needs Visual Studio 2022 v17.14+ and does NOT support MSVC 14.50 (VS 2026); 5.8.4 recommends VS 2026 / MSVC 14.50, minimum VS 2022 v17.14 / MSVC 14.38, default Windows SDK 10.0.26100.0. One machine for both lines: keep the VS 2022 14.44 toolset installed.
- `*.Target.cs`: 5.7 `DefaultBuildSettings = BuildSettingsVersion.V6`, `IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_7`; 5.8 `V7` / `Unreal5_8` (community-sourced, not in Epic's notes: confirm in the installed UnrealBuildTool). Never set the 5.8 values in a project that still opens in 5.7.
- BuildCookRun flags used by this kit are unchanged between the two lines. 5.8 adds ARM64 game targets (editor not supported on ARM64) and GameInput redist packaging (`[GameInput] IncludeRedistFiles=True`).
- Details and sources: docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a UE project must be built, cooked or packaged from the command line.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Preflight (read-only). Resolve: `.uproject` path, engine root (`UE_ROOT` env var or the Epic Games Launcher install path, as recorded in ...
3. Compile. Editor target: `"<UE_ROOT>/Engine/Build/BatchFiles/Build.bat" <Project>Editor Win64 Development -Project="<path>.uproject" -WaitMutex`. Game ...
4. Package. `"<UE_ROOT>/Engine/Build/BatchFiles/RunUAT.bat" BuildCookRun -project="<path>.uproject" -noP4 -platform=Win64 -clientconfig=Development ...
5. Verify the package. Launch the packaged executable with `-log`, reach the main menu and one gameplay map, then read `Saved/Logs/*.log` for ...
6. Record. Write build number, config, duration, log path and result into `production/releases/` (ask before writing) and the journal; failures become a ...
7. Long runs. Builds and cooks exceed hook and tool time limits: start in the background, poll, never from a hook script.
8. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call a build green without the UBT/UAT exit code and log.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the UBT/UAT command, exit code, log path and a launched packaged build.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Builds use the engine resolved from engine.version
- [ ] Cook warnings are reviewed, not ignored
- [ ] The packaged build launches on the target

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | No per-pin difference is recorded in this skill: NOT ASSESSED until checked. |
| 5.8.4 | Same: check before use. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4 and 5.8.4: before using any engine identifier from this skill, run `python tools/ue_api_anchor_check.py --skill ue-build-package` against the active pin; a missing identifier MUST NOT be used.
- Docs for one pin do not prove the other: open the Epic page with `?application_version=` set to the active pin.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Core/ECompilationResult__Type?application_version=5.7
- https://forums.unrealengine.com/t/5-7-1-hotfix-released/2681235
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `tools/team.py`
<!-- skill-contract:end -->
