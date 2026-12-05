---
name: ue-automation-tests
description: "Write and run Unreal automated tests - Automation Spec, simple tests, CQTest, Functional Tests, Gauntlet - tied to story acceptance criteria, with evidence capture. MUST use when Unreal automation tests are written or run."
owners: [qa-lead, tools-programmer, devops-engineer]
argument-hint: "[story-path | system] [write|run]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash(git status *), Bash(git diff *), Bash(git log *), Bash(git show *), Bash(python tools/locks.py *), Bash(py tools/locks.py *), Bash(python tools/ue_run.py *), Bash(py tools/ue_run.py *)
model: sonnet
---

# ue-automation-tests

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

**Responsible agents:** `qa-lead`, `qa-tester`, `devops-engineer`, `lead-programmer`. Skill authored for this repo (UE 5.7.4 and 5.8.4 C++/Blueprint; differences in docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md); see THIRD_PARTY_NOTICES.md for sources consulted.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Epic page "Automation Test Framework" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.7)). `FunctionalTestingEditor` and `RuntimeTests` plugins present, off by default. 10 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| UE 5.8.4 | Epic page "Automation Test Framework" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.8)). Same plugins and defaults as 5.7.4; the 5.9 Modular Test Framework is NOT available on 5.8.4. 10 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

## Before you start (all UE skills)

1. Read `docs/engine-reference/unreal/VERSION.md` (pinned engine version) and, if present, the matching file under
   `docs/engine-reference/unreal/modules/` or `plugins/` plus `deprecated-apis.md`. Any API or console variable that is
   neither covered there nor verifiable in the installed engine's headers (`Engine/Source/...`) is reported as
   `NOT SOURCEABLE - <name>`; never emit it from memory (`.claude/rules/skill-authoring.md`, obligation 4).
2. Lock before you edit (`.claude/rules/team-protocol.md`): `python tools/locks.py acquire <path> --owner <agent> --task <id>`.
3. `Content/` and `SourceArt/`: follow the project's asset policy (art bible, `.claude/docs/technical-preferences.md`); reuse existing assets and propose-and-ask before creating any new binary asset.
4. Verdict vocabulary: `PASS`, `CONCERNS`, `FAIL`, `NOT ASSESSED - <reason>` (an input you could not read or run is never a pass).

## Steps

1. **Pick the test type** from the story's acceptance criteria:
   - **Logic/unit:** Automation Spec (`BEGIN_DEFINE_SPEC` ... `END_DEFINE_SPEC`, `Describe`/`It`) or `IMPLEMENT_SIMPLE_AUTOMATION_TEST`; or **CQTest** (`TEST_CLASS`, `TEST_METHOD`, `ASSERT_THAT`) if the CQTest plugin/module is enabled for the pinned version.
   - **In-world behaviour:** Functional Test actor (`AFunctionalTest`) in a dedicated test map.
   - **Multi-process/soak/perf on a packaged build:** Gauntlet via `RunUAT RunUnreal`.
2. **Place and name.** Tests live in `Source/<Module>/Private/Tests/` (code root rule: other locations are not built). Name `Project.<Feature>.<Case>`; flags `EAutomationTestFlags::EditorContext | ProductFilter` (+ `EngineFilter` only for engine-level). The test module's `Build.cs` lists the needed automation dependencies; guard with `WITH_DEV_AUTOMATION_TESTS`.
3. **Write one test per acceptance criterion**: arrange (world/actor setup through the test harness, no dependence on map content you do not own), act, assert with the framework's assertion macros; deterministic (fixed seeds, no wall-clock sleeps - use latent commands).
4. **Run (installed editor required) with `/ue-headless-tests`.** Running is that skill's job: `python .claude/skills/ue-headless-tests/scripts/run_tests.py --engine <5.7|5.8|all> --mode boot`, then `--mode automation --filter Project.<Feature>` (or `functional`, `gauntlet`). It uses `-ExecCmds="Automation RunTests <filter>" -TestExit="Automation Test Queue Empty"` (never `;Quit`, which can end the editor before the queue finishes) and `-RenderOffScreen` on 5.7.4 (`-nullrhi` crashes 5.7.4). Only its `PASS` verdict counts; if no engine resolves, the verdict is `NOT ASSESSED - no editor to run tests` and the tests are only compile-reviewed.
5. **Evidence.** Save the runner `result.json` and the JSON/HTML report under `production/qa/evidence/` (referenced by `/story-done`); for UI/visual stories the project's evidence rules still apply.
6. **Flakiness and CI.** Re-run failing tests 3x before calling them flaky (`/test-flakiness`); CI invocation belongs to `devops-engineer` (`/ue-build-package`).
7. **Handoff.** `qa-tester` writes and runs; `qa-lead` signs off through `/peer-review`; gameplay owners fix through `/handoff`.

## Output
Test list (name, criterion, type, result or NOT ASSESSED), evidence paths, verdict.

## Verified against the UE 5.7.4 install (read-only check, 2026-10-18)
- Scope: these checks were made on 5.7.4 only. For UE 5.8.4 they are NOT verified against an install; read docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md before relying on them.
- `CQTest` plugin exists in the install (`Plugins/Tests/CQTest`).

## Approval
Records under `production/` (journal, handoffs, reviews, gaps, messages, team workspaces) are written through `tools/team.py` and are exempt from the per-file question (CLAUDE.md Team System block). Before writing any other file (design docs, code, config, assets, `.gitattributes`), show the draft or diff and ask: "May I write this to [path]?" - then wait for approval.

## Next step
Recommended next: `/story-done`.

## Execution pack: Gauntlet controller data (checked 2026-11-28)

| Item | 5.7.4 | 5.8.4 | Source (installed tree) |
|---|---|---|---|
| Plugin module | `Gauntlet` (one module); public headers `GauntletModule.h`, `GauntletTestController.h`, `GauntletTestControllerBootTest.h`, `GauntletTestControllerErrorTest.h` | same | `Engine/Plugins/Experimental/Gauntlet/Source/Gauntlet/Public` |
| Controller selection | `-gauntlet=<Name>[,<Name>]`: loads every `UGauntletTestController` subclass whose class name equals `<Name>` or ends with `<Name>Controller` or `Controller<Name>` (so `-gauntlet=BootTest` finds `UGauntletTestControllerBootTest`) | same | `Private/GauntletModule.cpp` `LoadControllers` |
| Timing parameters | `-gauntlet.heartbeatperiod=`, `-gauntlet.screenshotperiod=`, `-gauntlet.tickrate=` (tick default 1.0 s) | same | `GauntletModule.cpp` `PerformInitialization` |
| Controller hooks (`UGauntletTestController`) | `OnInit`, `OnPreMapChange`, `OnPostMapChange`, `OnTick`, `OnStateChange`; helpers `GetFirstPlayerController`, `GetCurrentState`, `GetTimeInCurrentState`, `GetCurrentMap`, `MarkHeartbeatActive`, static `EndTest(ExitCode)` | same | `GauntletTestController.h` |
| Engine automation tests in the plugin | none | none | plugin sources |

A project Gauntlet test has two halves: a C++ controller in a project module (a `UGauntletTestController` subclass that calls `EndTest(0)` on success and a non-zero code on failure) and a C# test on the UAT side. Run it with `python .claude/skills/ue-headless-tests/scripts/run_tests.py --mode gauntlet --gauntlet-test "<Test>"`; the controller name reaches the game through `-gauntlet=<Name>`.

Proof line written by the controller before `EndTest`:

`CCGS_GAUNTLET pin=<5.7.4|5.8.4> controller=<class> map=<map> exit=<code> heartbeats=<int>`

FAIL when `exit` is not 0, when the line is missing, or when the runner reports a crash. `heartbeats` counts the `MarkHeartbeatActive` calls, so a run with `heartbeats=0` shows the controller never reached a meaningful state.

Genre profiles (from `.claude/docs/genres/genres.json`): every genre lists `ue-automation-tests` in its common skills; `puzzle` also uses it for the system "Solvability checks". Each genre defines its own `automation_test_prefix` (for example `Mod.open_world.` for that modifier).

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Unreal automation tests are written or run.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Pick the test type from the story's acceptance criteria:
3. Place and name. Tests live in `Source/<Module>/Private/Tests/` (code root rule: other locations are not built). Name `Project.<Feature>.<Case>`; ...
4. Write one test per acceptance criterion: arrange (world/actor setup through the test harness, no dependence on map content you do not own), act, ...
5. Run (installed editor required) with `/ue-headless-tests`. Running is that skill's job: `python .claude/skills/ue-headless-tests/scripts/run_tests.py ...
6. Evidence. Save the runner `result.json` and the JSON/HTML report under `production/qa/evidence/` (referenced by `/story-done`); for UI/visual stories ...
7. Flakiness and CI. Re-run failing tests 3x before calling them flaky (`/test-flakiness`); CI invocation belongs to `devops-engineer` ...
8. Handoff. `qa-tester` writes and runs; `qa-lead` signs off through `/peer-review`; gameplay owners fix through `/handoff`.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER mark tests passed without the automation report file.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.

### 4. Definition of Done (evidence required)

- Required evidence: the automation test report (headless run) with pass/fail per test.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Tests run headless from the command line
- [ ] Each test has a clear assertion
- [ ] Failures include logs
- [ ] The Gauntlet controller class name matches the `-gauntlet=` value by the rule in `LoadControllers`, and `CCGS_GAUNTLET` reports `exit=0`
- [ ] Test names use the genre's `automation_test_prefix` from `genres.json`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Epic page "Automation Test Framework" exists for 5.7 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.7)). `FunctionalTestingEditor` and `RuntimeTests` plugins present, off by default. 10 identifier tokens from this skill and its references checked in the 5.7.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |
| 5.8.4 | Epic page "Automation Test Framework" exists for 5.8 ([link](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.8)). Same plugins and defaults as 5.7.4; the 5.9 Modular Test Framework is NOT available on 5.8.4. 10 identifier tokens from this skill and its references checked in the 5.8.4 tree (2026-11-16); project/example names excluded, no engine identifier missing. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Both pins: a `-gauntlet=` value that matches no `UGauntletTestController` subclass loads no controller, so the run proves nothing; check that the controller started in the log.
- Both pins: the Gauntlet plugin has no automation tests of its own; its proof is always a project controller and its `CCGS_GAUNTLET` line.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine?application_version=5.8
- Repository: `docs/engine-reference/unreal/VERSION.md`
- Repository: `tools/team.py`
- Installed trees 5.7.4 and 5.8.4: `Engine/Plugins/Experimental/Gauntlet/Source/Gauntlet/Public/GauntletTestController.h`, `Private/GauntletModule.cpp`; repository `.claude/skills/ue-headless-tests/scripts/run_tests.py`, `.claude/docs/genres/genres.json`.
<!-- skill-contract:end -->
