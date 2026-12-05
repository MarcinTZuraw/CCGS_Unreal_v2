# CCGS as a system that makes games: gaps and fixes (audit 2026-11-27)

Scope of this part: the design side (from the idea through the GDD to the backlog, handoffs between agents, consistency of hierarchy.json and catalog.yaml, state between sessions, onboarding, commands, agents that own the Grok Bot skills) and a smoke test of the UE 5.7.4 chain. The technical part (5.7.4 after the fixes, 5.8.4, the editor connection) is in the technical-part file in this folder (CZESC_*_TECHNICZNA.md), if it already exists.

Tree: `ccgs-aaa-ue574-20261107`, base `92a46fb` (548 skills, 40 agents, 206 prompts).

## 1. Stages: who owns them, what covers them, whether they can be carried out

| Stage | Owner | Coverage | Executable | Smoke test 5.7.4 |
|---|---|---|---|---|
| Idea → concept | creative-director, game-designer | `/start`, `/brainstorm`, genre-* (9) | yes (documents) | does not apply |
| GDD / systems | game-designer, systems-designer | `/map-systems`, `/design-system`, `/quick-design`, `/review-all-gdds` | yes (templates) | does not apply |
| Backlog / tasks | producer | `/create-epics`, `/create-stories`, `/sprint-plan`, `tools/team.py task` | yes | `team.py validate` = 0 errors |
| UE project bootstrap | technical-director, unreal-specialist | `/setup-engine` (step 7.5 is Godot only) | no (B2, technical) | project created by hand; `ue_engine_path.py` = CONSISTENT |
| C++ + UBT | gameplay-/engine-programmer | `ue-cpp-*`, `ue-build-package` | yes (Build.bat in prose, the runner) | PASS 2026-11-27 after B1 (Build.bat SmokeGameEditor, code 0; `logs/10_build_editor_go.log`); earlier FAIL (W1, B1) |
| Blueprints | ue-blueprint-specialist | `ue-bp-*`, `ue-editor-bridge-574` | partial (Python, no ready script: S1) | PASS: `BP_SmokeActor` from a C++ class created and compiled through `-ExecutePythonScript` (`logs/20_editor_python_bp_map.log`) |
| Asset import | technical-artist, tools-programmer | `ue-import-interchange`, `tools/ue_fixture_import.py` | yes | not tested in this run |
| Level / world | level-designer, world-builder | `ue-world-*`, `ue-pcg-*` | partial (Python) | PASS: map `/Game/Maps/SmokeMap` with the BP, PlayerStart, and a light saved by the same script |
| UI / audio / AI | ue-umg-specialist; audio-director; ai-programmer | `ue-umg-*`, `ue-audio-*`, `ue-behavior-trees`, `ue-cpp-state-trees` | in prose | not tested in this run |
| Automation tests | qa-lead | `ue-automation-tests`, `ue-headless-tests` | yes | PASS 1/1 `Project.Smoke.AddScore` through `run_tests.py` (with `--no-build` and with the runner's own build); the SDK diagnosis is still wrong on a failed build (W2) |
| Build / package | devops-engineer, release-manager | `ue-build-*` (12) | in prose (RunUAT) | PASS: BuildCookRun Win64 Development, BUILD SUCCESSFUL, 0 errors, 4 environment warnings (E1); the game from the package loaded `SmokeMap`, 0 `Error:` lines |
| QA / release | qa-lead, release-manager, producer | `/qa-plan`, `/release-checklist`, `/team-release` | yes | Unreal specialist added (W3) |
| "See the game" (Visual/UI) | qa-tester | `.claude/docs/run-and-observe.md` | no for Unreal (B3, technical) | does not apply |

5.8.4: the pass from start to finish ended with PASS (according to the technical part).

What works (checked with a static script): 40 agents and 548 skills have no orphaned owners, every agent has at least one skill, and `hierarchy.json` and `catalog.yaml` have no bad references. All 42 commands from `workflow-catalog.yaml` and all 18 hooks exist. The gates `step.py`, `gate_precheck.py`, and `team.py validate` pass. 191 skills from the Grok Bot packs are in the tree, and their 35 owner agents exist, each with a role card, a supervisor, a reviewer, and a "Hands to" field.

## 2. Gaps and the state of the fixes

### BLOCKING

- **B1. 5.7.4 environment: duplicate plugin modules gave RulesError in every C++ project.** FIXED in the technical part: 4 plugins were moved (AIToolKit, EmergenceCore, TSBC_Plugin_Runtime, TSIF_Plugin_Runtime) and an empty C++ project now builds on 5.7.4. Evidence from before the fix: `<SCRATCH>\ccgs_test_gry_20261127\logs\01_build_editor_proba2.log`.
- **B2. CCGS does not create an Unreal project** (step 7.5 in `setup-engine` handles only Godot). Technical: in progress in the technical part.
- **B3. `run-and-observe.md` has no Unreal row**, so visual and UI stories cannot close. Technical: in progress in the technical part.
- **B4. Narrative was welded to the P.P. canon.** FIXED (this commit):
  - writer, narrative-director, world-builder, creative-director, technical-director, and security-engineer received, before the canon rule, the paragraph "Canon scope (P.P. vs a new game)". The rule applies only when the P.P. canon file exists in `design/narrative/`. In another game the canon is `design/narrative/canon.md`, and the rule "no sentence without a source" applies to it. The records that protect P.P. were left unchanged.
  - The P.P. lore-guard skill (`.claude/skills/*-lore-guard`): step 0 added (scope P.P. only), the description narrowed to the P.P. project, guard.py unchanged.
  - New canon template for a new game: `.claude/docs/templates/narrative-canon.md`.
  - At the end of the P.P. canon file the marker `kit: exclude` was added (an HTML comment). The canon content was not changed; the file simply does not enter the release template.
- **B5. The toolchain blocked asset agents.** PARTLY FIXED (this commit). Through `tools/toolchain.py assign` only programs whose executable I checked on this PC were hooked up:

  | Category | Program | License | Agents |
  |---|---|---|---|
  | texturing, ui-art | Krita 5.3.4 | free | art-director, technical-artist / ux-designer, ue-umg-specialist |
  | animation | Cascadeur 2026.2.3 | unknown (plan unknown) | technical-artist, art-director |
  | audio, music | FL Studio 2026 | unknown (edition unknown) | sound-designer, audio-director |
  | video | OBS Studio | free | community-manager, art-director |
  | version-control | Git 2.56.0 | free | devops-engineer, release-manager |
  | other | ComfyUI (local folder) | free | technical-artist, sound-designer, art-director |

  modeling and concept-art (Blender 5.2) were left unchanged. **vfx stays UNASSIGNED**, because the PC has no VFX program outside the editor (none was invented). Paths were recorded without drive letters (`%ProgramFiles%\...`). **No category is `ready` yet**: login and confirmation (`python tools/toolchain.py login-confirm --id <category>` or `/toolchain-setup`) belong to the producer or the owner. Until then asset agents still get code 3. The test `test_shipped_registry_is_the_template_plus_blender` now allows categories with status `assigned`, without confirmed login, and with a path that has no drive letter.

### IMPORTANT

- **W1.** The Target.cs pattern in `ue-cpp-module-build-system` works only on 5.8 (`CS0117 V7 / Unreal5_8` on 5.7.4). Technical.
- **W2.** `run_tests.py` attributes RulesError to a missing Windows SDK, applies the SDK 22621 requirement to 5.7 as well, and does not add `-muteaudio`. Technical.
- **W3.** `team-release` and `team-polish` had an engine specialist only for Godot. FIXED (this commit): added `unreal-specialist` (engine version compatibility, the BuildCookRun log, `ue-build-package-validate`, and in polish profiling through `ue-insights-headless-capture` and `ue-perf-regression-compare`) and `ue-replication-specialist`.
- **W4.** Skill routing does not understand commands in Polish. Technical.
- **W5.** Onboarding from the README (an upstream clone, a Godot example, no `project.local.yaml`). Technical and documentation.
- **W6.** The template inherited gaps of CCGS itself. FIXED (this commit):
  - GAP-002…006 (open, they concern CCGS integration) have `kit: exclude`, and `tools/build_release.py` skips .md files with the `kit: exclude` marker.
  - GAP-001 (a closed engine-version decision, with a link in PROJECT_TRUTH; `test_governance` requires it) stays in the template.
  - `tools/team-init.py` already copied only `production/gaps/_TEMPLATE.md` into a new project.
  - New test `test_kit_exclude_files_not_in_template` in `tools/test_release.py`.
  - Left for a decision: `PROJECT_TRUTH.md` in the template still describes the P.P. state (the digest belongs to the owner).
- **W7.** 6 stage packs from the parked branch: the technical part restores them (consent given).

### MINOR

- **D1.** References to the nonexistent `tools/ci/`. Technical.
- **D2.** `/accessibility-review` in `ue-audio-subtitles` replaced with `/ux-review`. FIXED (this commit). The second item (`/design-systems` in UPGRADING.md) turned out to be a false alarm: it is a description of a historical rename to `/map-systems`, so it stays unchanged.
- **D3.** Uneven owner load (gameplay-programmer 169 skills). To consider at the next catalog tidy.
- **D4.** Permissions to build UE. Technical, in progress.
- **D5.** On the Desktop there are 33 empty skill folders (a leftover of parked changes, no files). They were not touched. They cause 3 failed tests in `tools/test_repo_integrity.py` (Frontmatter::test_skills, Catalog::test_catalog_matches_disk, Catalog::test_counters_in_framework_docs), because the test counts 581 folders instead of 548 skills.

## 3. To land in the technical part (the 5.7.4 chain)

| # | File / place | Change | Test |
|---|---|---|---|
| B2 | `.claude/skills/setup-engine/references/7.5-scaffold.md`, `.claude/docs/workflow-catalog.yaml` | an Unreal section (`.uproject`, `Source/<Name>`, Target.cs depending on version: 5.7 V6/Unreal5_7, 5.8 V7/Unreal5_8, `Config/DefaultEngine.ini`, `project.local.yaml`), artifact `*.uproject` | a new scaffold test + Build.bat with code 0 |
| B3 | `.claude/docs/run-and-observe.md` | an Unreal row and section: a headless screenshot (`-game -RenderOffScreen -muteaudio`, HighResShot), a copy to `production/qa/evidence/` | a PNG from the test map |
| W1 | `.claude/skills/ue-cpp-module-build-system/SKILL.md`, `tools/ue_api_anchor_check.py` | a Target.cs variant for 5.7, a check of enum elements | Build.bat 5.7 and 5.8 |
| W2 | `.claude/skills/ue-headless-tests/scripts/run_tests.py` | recognizing RulesError, SDK depending on version, `-muteaudio` | a fixture with RulesError in `tools/test_ue_headless_tests.py` |
| W4 | `tools/skill_index_build.py` + a catalog rebuild | Polish keywords for about 40 flow skills | 6 Polish queries with a hit |
| W5 | `README_UNREAL_EDITION.md`, `README.md` | "A new game in 6 steps" | `tools/test_repo_integrity.py` |
| D1 | `.claude/agents/devops-engineer.md`, `.claude/docs/hooks-reference/pre-push-test-gate.md` | the reference to `tools/ci/` | `tools/test_repo_integrity.py` |

Ready project-file pattern and test: `<SCRATCH>\ccgs_test_gry_20261127\SmokeGame` (actor `ASmokeActor`, test `Project.Smoke.AddScore`, `GameDefaultMap=/Game/Maps/SmokeMap`).

## 4. Smoke test 5.7.4: result (rerun 2026-11-27, 07:39–07:52 UTC)

Environment: 5.7.4, engine plugins after the tidy in the technical part (11 moved: 4 duplicates and 7 that crash the editor; the other 112 load). Game project: `<SCRATCH>\ccgs_test_gry_20261127\SmokeGame`. `tools/ue_run.py` was not in the tree yet, so every step followed the path described in the skills (`ue-build-package`, `ue-headless-tests`, `-ExecutePythonScript` according to the `ue-*-python-*` skills). Flags: `-RenderOffScreen -muteaudio`, without `-nullrhi` and `-nosound` (exception: the runner itself does not add `-muteaudio`, W2). Logs in `<SCRATCH>\ccgs_test_gry_20261127\logs`.

| Step | Result | Evidence |
|---|---|---|
| Project creation | no tool in CCGS (B2; the `ue-game-bootstrap` folder is empty, W7); the project was made by hand from the pattern; `ue_engine_path.py` = CONSISTENT | `00_ue_engine_path.txt` |
| C++ compile (Build.bat SmokeGameEditor Win64 Development) | **PASS**, code 0, 224 s, attempt 1 | `10_build_editor_go.log` |
| Blueprint + map (editor, `-ExecutePythonScript`) | **PASS**, attempt 1: `BP_SmokeActor` (parent `ASmokeActor`) compiled and saved, map `SmokeMap` saved, code 0. The script had to be written from scratch (S1). At editor start, 6 lines `LogAutomationTest: Error: Condition failed` before the project loaded (E2) | `20_editor_python_bp_map.log`, `SmokeGame/Saved/Smoke/bp_map_result.json` |
| Automation test (`run_tests.py --engine 5.7 --mode automation --filter Project.Smoke`) | **PASS** 1/1, attempt 1 with `--no-build`; also checked with the runner build: PASS 1/1 | `30_run_tests_automation_go.log`, `31_run_tests_with_build.log` |
| Package (RunUAT BuildCookRun Win64 Development, `-pak -iostore -archive -map=/Game/Maps/SmokeMap`) | **PASS**, BUILD SUCCESSFUL, code 0, 0 errors, 4 warnings about duplicate Marketplace plugins (E1), 4 min 37 s | `40_package_win64_dev.log` |
| Launch of the game from the package (`-log -RenderOffScreen -muteaudio`, 45 s, then close) | **PASS**: `LoadMap /Game/Maps/SmokeMap` completed, 0 `Error:` lines; no CCGS tool for this step (S2) | `50_packaged_run.log` |

Gaps revealed in this run:

- **W2 (confirmed, technical).** `run_tests.py`, `one_engine()`: the condition `SDK_BLOCK_RE.search(btext) or (sdk and not sdk.get("meets_required"))` returns ENV_BLOCKED "Windows SDK" on every failed build, because on this PC `meets_required` is False (required 10.0.22621.0, complete 10.0.19041.0, incomplete 10.0.26100.0), and the 5.7.4 build passes anyway. Fix: ENV_BLOCKED only on a `SDK_BLOCK_RE` hit; attach the SDK data as context; give RulesError as FAIL with the reason "UBT RulesError". `automation_cmd()` adds `-muteaudio`. Test: a log fixture with RulesError and with an SDK error in `tools/test_ue_headless_tests.py`.
- **S1 (technical, from W7).** No ready script "Blueprint from a C++ class + start map" in CCGS. Pattern that works on 5.7.4: `SmokeGame/Scripts/smoke_bp_map.py` (BlueprintFactory with `parent_class`, `BlueprintEditorLibrary.compile_blueprint`, `LevelEditorSubsystem.new_level` / `save_current_level`, `EditorActorSubsystem.spawn_actor_from_class`, and at the end `SystemLibrary.quit_editor`). Proposed place: the `ue-game-bootstrap` pack (W7) or an `editor-python` stage in `tools/ue_run.py`.
- **S2 (technical).** `ue-build-package` requires evidence that "the game from the package reached the first map without `Error:`", but it gives neither a command nor a tool. Fix: a `run` stage in `tools/ue_run.py` (the exe with `-log -RenderOffScreen -muteaudio -abslog=<log>`, a time limit, closing the process, a check of `LoadMap ... complete` and of no `Error:`) and one command line in the skill.
- **E1 (environment, technical).** Duplicate Marketplace plugins in the 5.7 engine: MossPlugin, PlantingSystem, RestartEditor, ScreenFade (copies in `Engine/Plugins/Marketplace` and `_MarketplaceQuarantine_20260805`). They do not block, only warnings while cooking.
- **E2 (engine/environment, technical).** 6 lines `LogAutomationTest: Error: Condition failed` at editor start, right after the plugins load (FabLauncher), before the project. It does not affect the results; to check which engine plugin prints them.

## 5. Known 22 failed tests (not re-investigated)

Personal paths, drive letters, and project names in files; the upstream author in history; the PROJECT_TRUTH digest; missing `third_party/blender_mcp`; missing `Plugins/UnrealClaude`; the blender-mcp version pin; the Blender 5.2 setting; 4 tests of unimplemented dispatch proposals; a letter-case test on Windows.

## 6. For the owner to decide

1. Login and confirmation of the programs in the toolchain (10 categories wait on login) and the choice of a program for vfx.
2. Cascadeur and FL Studio licenses (entered as `unknown`).
3. `PROJECT_TRUTH.md` in the template describes P.P.; a change, if any, needs a new digest.
4. Left unchanged: the Windows SDK and the Blender plugin in 5.8.

## 7. Tests after the changes

- Related set (skill contract, owners, agent skills, repo integrity, release, team, toolchain, unrealclaude, governance, gate precheck): before the changes 9 failed, 253 passed, 1 skipped. After the changes 9 failed (the same ones, from the known group), 254 passed (the new W6 test was added), 1 skipped.
- `python tools/team.py validate`: 0 errors. `python tools/toolchain.py validate`: 0 errors.
- Prompt validator: 100 prompts parsed, 100 hooked to live skills, 0 pairs above 0.85. The only error is a missing index file, which the staging format requires, not the repo.
- The full set was not run, because the 5.7.4 editor was running on the PC at that time.
