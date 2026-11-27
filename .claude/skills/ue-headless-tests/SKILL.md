---
name: ue-headless-tests
description: "Run Unreal tests headless on 5.7.4 and/or 5.8.4 (editor boot, Automation, Functional, Gauntlet editor and packaged-build runs) and report one JSON verdict per engine. MUST use whenever tests are run to prove a change."
argument-hint: "--engine 5.7|5.8|all --mode boot|automation|functional|gauntlet|target [--filter F]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(python .claude/skills/ue-headless-tests/scripts/run_tests.py *), Bash(py .claude/skills/ue-headless-tests/scripts/run_tests.py *), Bash(python tools/ue_engine_path.py *), Bash(git status *), Bash(git diff *)
model: sonnet
owners: [qa-lead, qa-tester, gameplay-programmer, engine-programmer, tools-programmer, devops-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
license: MIT
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, project-owner contribution, 2026-11-16; repository MIT licence) built from identifiers checked in the installed 5.7.4 and 5.8.4 engine sources (`AutomationCommandline.cpp`, `AutomationControllerManager.cpp/.h`, `AutomationState.h`, `LaunchEngineLoop.cpp`, Gauntlet `UE.Automation.cs` and `UE.BootTest.cs`) and Epic's Automation Test Framework and Gauntlet documentation, which is not quoted. Runner: `scripts/run_tests.py` (stdlib Python; unit tests `tools/test_ue_headless_tests.py`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Headless test runs (5.7.4 / 5.8.4)

This skill runs tests. It does not write them: writing tests is `ue-automation-tests`, which hands the run to this skill. One script, `scripts/run_tests.py`, starts the engine, waits, parses the results and prints a JSON list with one object per engine:

`{engine, engine_version, mode, filter, verdict, exit_code, total, passed, failed[{path, first_error}], reason, log, log_tail, out_dir, uproject, windows_sdk, resumed_after_crash, crash_lines}`

Verdicts are `PASS`, `FAIL`, `CRASH`, `TIMEOUT`, `NO_TESTS` and `ENV_BLOCKED`. The script exits 0 only when every engine in the run is `PASS`. Output goes to `<project>/Saved/AgentTests/<engine_version>-<mode>-<timestamp>/` (`console.log`, `editor.log`, `report/index.json`, `build.log`, `result.json`).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Automation Test Framework" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.7)). Checked in the installed 5.7.4 tree (2026-11-16): `Automation RunTests` / `RunTest` command (`AutomationCommandline.cpp`), the line `...Automation Test Queue Empty %d tests performed.`, `-testexit=` handling (`FOutputDeviceTestExit`, `LaunchEngineLoop.cpp`), `<ReportExportPath>/index.json` written from `FAutomatedTestPassResults` (`tests[]` with `fullTestPath`, `state`, `entries[].event.type`), `EAutomationState` NotRun/InProcess/Fail/Success/Skipped, the log line `Test Completed. Result={%s} Name={%s} Path={%s}`, `ABSLOG=`, `=== Critical error: ===`. Gauntlet: `UE.EditorBootTest` (`UE.BootTest.cs`, runs the editor with `QUIT_EDITOR`), `UE.EditorAutomation` and `UE.TargetAutomation` (`UE.Automation.cs`, `-RunTest` required), `ResumeOnCriticalFailure` (adds `-ResumeRunTest`), `ReportExportPath`. Pitfall: `-nullrhi` crashes the 5.7.4 editor with "Null assigned to TNotNull" even on an empty project (observed by the project owner), so `-nullrhi` MUST NOT be used on 5.7.4 and the runner uses `-RenderOffScreen` there. |
| UE 5.8.4 | Epic page "Automation Test Framework" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.8)). The same commands, log lines, report fields, `-testexit=`, Gauntlet tests (`UE.EditorBootTest`, `UE.EditorAutomation`, `UE.TargetAutomation`) and `ResumeOnCriticalFailure` are present in the installed 5.8.4 tree (2026-11-16). C++ projects: `Engine/Config/Windows/Windows_SDK.json` asks for Windows SDK `10.0.22621.0` (MainVersion, min 10.0.19041.0); an incomplete newer SDK (headers without `ucrt` or `Lib`) does not count, and a build that fails for that reason MUST NOT be reported as a test `FAIL`: it is `ENV_BLOCKED`. The Gauntlet page Epic publishes for 5.9 is not a source for these pins; only the identifiers above were checked. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass). For runs, this skill's own verdicts (PASS, FAIL, CRASH, TIMEOUT, NO_TESTS, ENV_BLOCKED) are mapped as: PASS -> PASS; FAIL, CRASH, TIMEOUT -> FAIL; NO_TESTS, ENV_BLOCKED -> NOT ASSESSED.

## When to use

- After any change that tests cover, before calling it done.
- For a change that must work on both engine lines: run `--engine all`; both must be `PASS`.
- Packaged-build checks after `ue-build-package`: `--mode target --build <packaged build>`.

## When not to use

Writing or fixing tests (`ue-automation-tests`), performance captures (`ue-insights-profile`), soak runs (`soak-test`).

## Setup (once per machine)

Engine roots come from the existing CCGS binding, never a separate file: `UE_ROOT_5_7` / `UE_ROOT_5_8`, or `engine.path_5_7` / `engine.path_5_8` in the gitignored `project.local.yaml` (check with `python tools/ue_engine_path.py`). `UE_ROOT` is used only when its `Build.version` matches the requested line. The project for each engine goes in the same machine-local file:

```yaml
engine:
  path_5_7: '<UE 5.7 install root>'
  path_5_8: '<UE 5.8 install root>'
  project_5_7: '<5.7 project copy>/Game57.uproject'
  project_5_8: '<5.8 project copy>/Game58.uproject'
```

Use single quotes or forward slashes. Keep one project copy (or git worktree) per engine: assets saved in 5.8 do not open in 5.7, and `Binaries/` are per engine. The runner refuses `--engine all` when both keys point at the same `.uproject`, and refuses a project whose `EngineAssociation` names the other line.

## Steps

1. **Resolve engines and projects.** Run `python tools/ue_engine_path.py` for the active pin; for cross-version work make sure `project_5_7` and `project_5_8` both resolve. A missing engine or project is `ENV_BLOCKED` with the reason; fix the setup, do not skip the engine.
2. **Build the editor module (C++ projects only).** The runner does this itself when the `.uproject` lists `Modules`: `Build.bat <Project>Editor Win64 Development -Project=<uproject> -WaitMutex`. A failed build is `FAIL` with `build.log`, with the reason `UBT RulesError: ...` when `build.log` shows duplicate ModuleRules classes in engine plugins (the reason names them; move the duplicate plugin copies out of `Engine/Plugins`), or `ENV_BLOCKED` only when `build.log` shows a Windows SDK error. The `windows_sdk` field lists the complete and incomplete SDKs against the engine's own `Windows_SDK.json` MainVersion for information only: an older complete SDK pinned through UnrealBuildTool `BuildConfiguration.xml` builds both 5.7.4 and 5.8.4, so a lower installed SDK alone does not block. Blueprint-only projects skip this step. Building, packaging and launching outside a test run: `python tools/ue_run.py build|package|launch` (same engine and project resolution).
3. **Boot gate.** `--mode boot` (Gauntlet `UE.EditorBootTest`: the editor starts and quits after init). If it is not `PASS`, stop and report; later modes would only repeat the crash.
4. **Run the tests.** Pick the mode:
   - `automation` (default filter `Project`): `UnrealEditor-Cmd.exe <uproject> -ExecCmds="Automation RunTests <filter>" -TestExit="Automation Test Queue Empty" -unattended -RenderOffScreen -muteaudio -nosplash -nopause -stdout -UTF8Output -ReportExportPath=<out>/report -abslog=<out>/editor.log`. Do not add `;Quit` to `-ExecCmds`: it can end the editor before the queue finishes. `-nullrhi` is never used, on either pin: it crashes the 5.7.4 editor and it skips rendering, which Movie Render Queue / Movie Render Graph, screenshot or capture tests and `ue-cine-*` proofs need (the 5.8.4 Movie Render Pipeline aborts itself when `FApp::CanEverRender()` is false; a commandlet host additionally needs `-AllowCommandletRendering`). `--render` is accepted for older callers and changes nothing.
   - `functional`: same command, default filter `Project.Functional Tests`.
   - `gauntlet`: `RunUAT.bat RunUnreal -project=<uproject> -build=editor -test=UE.EditorAutomation -runtest=<filter> -ReportExportPath=<out>/report`.
   - `target`: `RunUAT.bat RunUnreal -project=<uproject> -test=UE.TargetAutomation -build=<packaged build> -runtest=<filter>` with optional `--platform` / `--device`; the packaged build comes from `ue-build-package`.
   - Project-specific Gauntlet tests with parameters: `--gauntlet-test "MyTest(foo,bar='x')"` (passed as `-test=`).
   - `--resume-on-crash` (gauntlet/target) passes `-ResumeOnCriticalFailure`; Gauntlet then reschedules the pass after a crash. The result still says `CRASH` and lists `crash_lines` and `resumed_after_crash`; only `--accept-resumed-crash`, when the user asks for it, lets the remaining tests decide, and the reason still names the crash.
5. **Read the verdict.** The runner reads `report/index.json` first (`tests[].fullTestPath`, `state`, `entries[].event.type == Error`), falls back to `Test Completed. Result={..} Name={..} Path={..}` lines in the log, and always scans the log for `=== Critical error: ===`, `Fatal error:` and `Unhandled Exception:`. Rules: a crash marker gives `CRASH`; a killed run gives `TIMEOUT`; any failed test or Error entry gives `FAIL`; a test left `InProcess` gives `FAIL`; no matched tests, or only skipped / not-run tests, gives `NO_TESTS`; a non-zero exit with no failed test gives `FAIL`; `PASS` needs at least one passed test.
6. **Act on it.** `NO_TESTS` means the filter is wrong or the tests are not compiled: fix the filter, never report it as success. `ENV_BLOCKED` goes to the user as an environment problem with the reason (for example the Windows SDK). `FAIL`/`CRASH`/`TIMEOUT` go back to the owner of the code with the failed names and first errors.
7. **Report.** For each engine: engine and engine_version, verdict, total/passed, failed test names with first errors, log path and out_dir. Paste the JSON or attach `result.json`.

## Rules

- The `verdict` field is the only truth. Exit code 0 or a quiet log is not a pass.
- Only `PASS` is success. `NO_TESTS`, `ENV_BLOCKED`, `TIMEOUT`, `CRASH` and `FAIL` are not.
- A cross-version change needs `PASS` on both 5.7 and 5.8.
- Never disable, skip, delete or weaken a test, filter or assertion to get a pass unless the user asks for it.
- Never hide a crash: a resumed crash is reported even when the run continued.

## Output
The JSON list from the runner plus the per-engine summary from step 7.

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval. The runner itself writes only under the project's `Saved/AgentTests/`.

## Next step
Recommended next: `/story-done` (attach `result.json`), or `/ue-automation-tests` to fix a failing or missing test.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Unreal tests are run headless to prove a change, on 5.7.4, 5.8.4 or both. Do NOT use it for: Writing or fixing tests (`ue-automation-tests`), performance captures (`ue-insights-profile`), soak runs (`soak-test`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Resolve engines and projects. Run `python tools/ue_engine_path.py` for the active pin; for cross-version work make sure `project_5_7` and ...
3. Build the editor module (C++ projects only). The runner does this itself when the `.uproject` lists `Modules`: `Build.bat <Project>Editor Win64 ...
4. Boot gate. `--mode boot` (Gauntlet `UE.EditorBootTest`: the editor starts and quits after init). If it is not `PASS`, stop and report; later modes ...
5. Run the tests. Pick the mode:
6. Read the verdict. The runner reads `report/index.json` first (`tests[].fullTestPath`, `state`, `entries[].event.type == Error`), falls back to `Test ...
7. Act on it. `NO_TESTS` means the filter is wrong or the tests are not compiled: fix the filter, never report it as success. `ENV_BLOCKED` goes to the ...
8. Report. For each engine: engine and engine_version, verdict, total/passed, failed test names with first errors, log path and out_dir. Paste the JSON ...
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER put ;Quit in -ExecCmds (use -TestExit="Automation Test Queue Empty"); NEVER report NO_TESTS, ENV_BLOCKED, TIMEOUT or a resumed CRASH as a pass; NEVER disable or weaken a test to get PASS unless the user asks.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the runner JSON (or Saved/AgentTests/<ver>-<mode>-<ts>/result.json) per engine with verdict PASS, total and passed >= 1, the boot-gate result, and the log path; for a cross-version change both 5.7 and 5.8 entries are PASS.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Boot gate (UE.EditorBootTest) passed before the test run
- [ ] Report index.json parsed, log scanned for crash markers
- [ ] Failed tests listed with first errors
- [ ] One project copy per engine

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Automation Test Framework" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.7)). Checked in the installed 5.7.4 tree (2026-11-16): `Automation RunTests` / `RunTest` command (`AutomationCommandline.cpp`), the line `...Automation Test Queue Empty %d tests performed.`, `-testexit=` handling (`FOutputDeviceTestExit`, `LaunchEngineLoop.cpp`), `<ReportExportPath>/index.json` written from `FAutomatedTestPassResults` (`tests[]` with `fullTestPath`, `state`, `entries[].event.type`), `EAutomationState` NotRun/InProcess/Fail/Success/Skipped, the log line `Test Completed. Result={%s} Name={%s} Path={%s}`, `ABSLOG=`, `=== Critical error: ===`. Gauntlet: `UE.EditorBootTest` (`UE.BootTest.cs`, runs the editor with `QUIT_EDITOR`), `UE.EditorAutomation` and `UE.TargetAutomation` (`UE.Automation.cs`, `-RunTest` required), `ResumeOnCriticalFailure` (adds `-ResumeRunTest`), `ReportExportPath`. Pitfall: `-nullrhi` crashes the 5.7.4 editor with "Null assigned to TNotNull" even on an empty project (observed by the project owner), so `-nullrhi` MUST NOT be used on 5.7.4 and the runner uses `-RenderOffScreen` there. |
| 5.8.4 | Epic page "Automation Test Framework" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.8)). The same commands, log lines, report fields, `-testexit=`, Gauntlet tests (`UE.EditorBootTest`, `UE.EditorAutomation`, `UE.TargetAutomation`) and `ResumeOnCriticalFailure` are present in the installed 5.8.4 tree (2026-11-16). C++ projects: `Engine/Config/Windows/Windows_SDK.json` asks for Windows SDK `10.0.22621.0` (MainVersion, min 10.0.19041.0); an incomplete newer SDK (headers without `ucrt` or `Lib`) does not count, and a build that fails for that reason MUST NOT be reported as a test `FAIL`: it is `ENV_BLOCKED`. The Gauntlet page Epic publishes for 5.9 is not a source for these pins; only the identifiers above were checked. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Pitfall: `-nullrhi` crashes the 5.7.4 editor with "Null assigned to TNotNull" even on an empty project (observed by the project owner), so `-nullrhi` MUST NOT be used on 5.7.4 and the runner uses `-RenderOffScreen` there.
- 5.8.4: C++ projects: `Engine/Config/Windows/Windows_SDK.json` asks for Windows SDK `10.0.22621.0` (MainVersion, min 10.0.19041.0); an incomplete newer SDK (headers without `ucrt` or `Lib`) does not count, and a build that fails for that reason MUST NOT be reported ...

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP`: written only from the Epic pages below and identifier checks in the installed 5.7.4 and 5.8.4 trees; no third-party text or code.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.8
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `tools/team.py`
- Repository: `tools/test_ue_headless_tests.py`
<!-- skill-contract:end -->
