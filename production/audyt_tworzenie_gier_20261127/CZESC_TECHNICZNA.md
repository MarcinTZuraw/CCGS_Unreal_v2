# CCGS: technical part (audit 2026-11-27)

Scope: the technical chain from an idea to a packaged game on UE 5.7.4 and 5.8.4, that is the runner `tools/ue_run.py`, headless tests, the editor connection (MCP on 5.8.4, Python on 5.7.4, UnrealClaude, Blender), test fixes, and repository hygiene. The design part is in `RAPORT.md` in this folder.

Path markers: `<REPO>` is the CCGS kit directory, `<SCRATCH>` is the working folder for test projects (set by the variable `CCGS_SCRATCH_ROOT`), and `<UE_5_7>` and `<UE_5_8>` are the engine install directories. Branch: `ccgs-aaa-ue574-20261107`. Commits of the technical part: `dbc1ffb`..`15e3841` (nothing was pushed).

## 1. Chain stages

Test projects: `<SCRATCH>/ccgs_e2e_20261127/CcgsE2E57.uproject` (5.7.4) and `<SCRATCH>/ccgs_e2e58_20261127/CcgsE2E58.uproject` (5.8.4). Both created with the command `ue_run new`. Each stage was run on the morning of 2026-11-27 (Europe/London), and the JSON result sits next to the project in the files `_57_<stage>.json` and `_58_<stage>.json`.

| Stage | Status | Evidence (command + path) | Blocker | Proposal | Needs the owner |
|---|---|---|---|---|---|
| New project (`new`) | works | `python tools/ue_run.py new --name CcgsE2E57 --dir <SCRATCH>/ccgs_e2e_20261127 --engine 5.7` and the same with `5.8`: PASS. Created: `.uproject`, module, Target.cs (V6/Unreal5_7 or V7/Unreal5_8), a C++ actor, test `<Name>.Score.AddTo`, `Config/*.ini` with `L_Start` and `Scripts/ccgs_make_start_level.py` | none | none | no |
| Compile (`build`) | works | `ue_run build --uproject <...>.uproject`: PASS on 5.7.4 and 5.8.4 (`_57_build.json`, `_58_build.json`) | 5.8 with the kit pin at 5.7 gave ENV_BLOCKED; fixed in `15e3841` (the project's EngineAssociation takes precedence over `project.yaml`) | none | no |
| Blueprint from C++ and the start map (`python`) | works | `ue_run python --uproject <...> --script Scripts/ccgs_make_start_level.py`: PASS on both. `Saved/CCGS/start_level_result.json`: `BP_<Name>ScoreActor` compiled, `/Game/Maps/L_Start`, `errors: []` | none | none | no |
| Automation test (`test`) | works | `ue_run test --uproject <...> --filter <Name>.`: PASS, 1/1 on both (`_57_test.json`, `_58_test.json`) | none | none | no |
| Package (`package`) | works | `ue_run package --uproject <...> --out <archive>`: PASS, "BuildCookRun succeeded" on both (`Saved/CCGS/5.x.4-package-*/uat.log`) | warnings about duplicate engine plugins (E1, section 4) | move the duplicates outside `Engine/Plugins` | yes |
| Package launch (`launch`) | works | `ue_run launch --archive <archive> --seconds 120`: PASS on both. Log `CCGS-launch.log` in the archive: `Load map complete /Game/Maps/L_Start`, 0 `Error:` lines, exit 0. Flags: `-log -RenderOffScreen -muteaudio -unattended -abslog=...` | none | none | no |
| Screenshot (`shot`) | works | `ue_run shot --uproject <...> --map /Game/Maps/L_Start`: PASS, `Saved/Screenshots/WindowsEditor/HighresScreenshot00000.png` on both. The 5.7.4 image was viewed: a lit floor, not a black frame | none | none | no |
| Editor MCP 5.8.4 (`mcp`) | works | `ue_run mcp --port 8123` prints the entry `http://127.0.0.1:8123/mcp` and the editor flags. The 5.8.4 editor with the ModelContextProtocol and AllToolsets plugins and `-ModelContextProtocolStartServer -ModelContextProtocolPort=8123 -RenderOffScreen -muteaudio` answered: `initialize` 200 with a session, `tools/list` returns `list_toolsets`, `describe_toolset`, `call_tool`, and `tools/call list_toolsets` 200 (`_58_mcp_tools_list.json`, `_58_mcp_list_toolsets.json`) | the plugins are Experimental and off by default | enable per project, port in `project.local.yaml` (`mcp_port_5_8`) | no |
| Editor bridge 5.7.4 | works | 5.7.4 has no built-in MCP; editor work goes through `ue_run python --script` (the stage above, PASS) | none | none | no |
| UnrealClaude | partial | `Plugins/UnrealClaude` (MIT, nested repo) is untracked; entry `unrealclaude` in `.mcp.json`; tests `tools/test_unrealclaude.py` 14/15 (fails only on the PROJECT_TRUTH hash) | optional, not tracked in git | leave it optional; track only with NOTICE and a pinned commit | yes |
| Blender MCP | partial | `third_party/blender_mcp` (GPL-3.0-or-later) is untracked; pin in `tools/install_blender_mcp.py`; Blender tests pass on Windows after the encoding fix | GPL-3.0 does not enter the repo | stays optional and untracked | no |
| Headless tests (`run_tests.py`) | works | always `-RenderOffScreen -muteaudio`, never `-nullrhi`. RulesError gives FAIL "UBT RulesError: ..." with the duplicate names, ENV_BLOCKED only on a Windows SDK error in `build.log`. `tools/test_ue_headless_tests.py` 25/25 | none | none | no |
| Full test set | partial | 49 files, each separately `python -m pytest -q <file>`: before, 19 failed; after, 896 passed / 5 failed / 43 skipped. Logs: `<SCRATCH>/ccgs_gra_probna_20261127/desktop_after/` | the 5 remaining are owner decisions (section 6) | section 6 | yes |

## 2. What changed (commits)

| Commit | Scope |
|---|---|
| `dbc1ffb` | `tools/ue_run.py` and tests: new/build/python/test/package/launch/shot/mcp. Narrow allow rules for `ue_run`, `ue_engine_path`, and `run_tests`. In `.mcp.json` the entry `unreal-mcp` = `http://127.0.0.1:${CCGS_UE_MCP_PORT:-8000}/mcp`. `docs/UNREAL-MCP-58.md` |
| `d5cc710` | ue-headless-tests: RulesError and SDK verdicts, rendering flags, a fixture with a real log |
| `15d9133` | `step.py --verify` without a shell (argv, shell=False, 127 when the program did not start) plus tests |
| `231b049` | 8 W7 packs (ue-game-bootstrap, ue-gameplay-core, ue-character-locomotion, ue-npc-sector-ai, ue-world-build, ue-vfx-audio-loop, ue-content-ingest, ue-cpp-memory-perf), the catalog, agent routing, a shared specification. Polish phrases in the skill index (W4). Counters 548 of 556. README "A new game in 6 steps" (W5) |
| `4b2305a` | A note about the runner in 77 skills. ue-build-package points at `ue_run`. Positive uses of `-nullrhi` replaced with `-RenderOffScreen -muteaudio`. W1, B2 (scaffold through `ue_run new`), B3 |
| `1bc8c61` | D1: devops-engineer owns `tools/ue_run.py` instead of the nonexistent `tools/ci/`; the pre-push gate uses `tools/perf_csv_check.py` |
| `083470d` | Test fixes without weakening assertions: provenance on a case-insensitive file system, UTF-8 encoding and a `.cmd` wrapper in the Blender tests, repo_integrity (skips vendored `Plugins/` and `third_party/`, runtime paths, NNNN placeholders) |
| `81272bd` | Placeholders instead of personal paths in the AAA plan, briefs 1-5, and README fixtures. `ue_cmd_common` takes the working folder from `CCGS_SCRATCH_ROOT` |
| `15e3841` | Fix after the 5.8.4 run: the project's EngineAssociation takes precedence over the kit pin, plus a regression test. `--dir` in ue-game-bootstrap is the project folder |

Counts after the changes: 556 skills (110 slash commands, 446 knowledge skills), 40 agents. Prompts unchanged (baseline 206 according to `RAPORT.md`).

## 3. Changes from the 920-change snapshot (branch `ccgs-desktop-niezacommitowane-20261127`, e8e6558)

| Change | Decision | Reason |
|---|---|---|
| `step.py` `split_verify_command` (`--verify` without a shell) | accepted | removes execution through a shell; tests added |
| 8 W7 packs (stage packs) | accepted after adaptation | `user-invocable: false`, narrowed allowed-tools, `ue_run` and the MCP bridge, consent through `ask.py` for `engine_plugins`; removed references to empty skills covered by the owner's question about their own content |
| Mass replacement of godot with unreal | rejected | it broke correct historical references ("parity with the Godot edition") |
| Removal of `_wylaczone_agenci` | rejected | rule: we delete nothing |
| Skills with the owner's own content (prefix covered by the question in section 6) | rejected | the question waits on the owner |
| Agent removals | rejected | 40 agents stay |
| `route_task` | rejected | out of scope, no tests |

Empty skill folders (25, no files; earlier estimated at 33) were moved to `<SCRATCH>/ccgs_puste_foldery_skilli_20261127/` with `PRZENIESIONE.csv` and `NOTATKA.txt`: 21 `ue-plugin-family-*`, 3 skill folders with the owner's own content, and `fl-studio-music-pipeline` (the full list is in `PRZENIESIONE.csv`). Two of them had only an empty `references` subfolder.

## 4. Engine plugins (E1, E2, moves on 5.7.4)

- **Duplicate ModuleRules classes on 5.7.4.** The plugins AIToolKit, EmergenceCore, TSBC_Plugin_Runtime, and TSIF_Plugin_Runtime were moved to `<SCRATCH>/port_wtyczek_20261116/wylaczone_duplikaty_57/` (list in `PRZENIESIONE.csv`). Without that, UBT ended with RulesError.
- **Plugins that crash the 5.7.4 editor.** 7 plugins were moved to `<SCRATCH>/port_wtyczek_20261116/wylaczone_crash_57/`, each with the cause from the callstack in `PRZENIESIONE.csv`. In `INSTALLED.csv` they have status ODINSTALOWANO:

  | Plugin (folder) | Files |
  |---|---|
  | DeltacastMedia | 161 |
  | LiveLinkAugmenta | 80 |
  | MetasoundBranches | 85 |
  | DiscordBridge | 302 |
  | CapyAiSdk | 31 |
  | SavJsonConverter (ConvertTools) | 53 |
  | ModbusRTU | 23 |

  Final check: 112 remaining moved plugins enabled in one project, the editor starts and finishes with exit 0. A non-critical CAIS ensure remains (GameplayTagsManager.cpp:2229). Side effect: the skill `plugin-converttools-sav-json-inspection` does not have its plugin on 5.7.4.
- **E1: package warnings about duplicate plugins.**
  - 5.7.4: MossPlugin, PlantingSystem, RestartEditor, and ScreenFade (copies in `Engine/Plugins/Marketplace` and `Engine/Plugins/_MarketplaceQuarantine_20260805`).
  - 5.8.4: BlenderEditorControlsPlugin, ScreenFade, and NiagaraUIRenderer (a Marketplace copy next to `Engine/Plugins/FX`).
  - Documented only; packages pass. Needs an owner decision.
- **E2: "Condition failed" lines.** They come from the engine itself: they appear on an empty project with Fab disabled (6 lines on 5.7, 15 on 5.8; `<SCRATCH>/port_wtyczek_20261116/test_57_po_duplikatach/e2_pusty` and `e2_bez_fab`). No plugin is behind them, so none was moved. In the launch logs of the packaged games from this audit there are 0 such lines.

## 5. Incident: stray folders 161/, 302/, 80/, 85/ in the kit tree

- **What happened.** On 2026-11-27 at 07:32, untracked folders `161`, `302`, `80`, and `85` appeared in the `<REPO>` root.
- **Cause.** A bug in the PowerShell script that moved the 5.7 plugins: the variables `$d` (file count) and `$D` (destination folder) are the same variable in PowerShell, because letter case does not matter. After the first plugin the destination turned into a number, so robocopy moved the next plugins into relative folders in the current directory.
- **Contents:**

  | Folder | Plugin | Files |
  |---|---|---|
  | `161/` | LiveLinkAugmenta | 80 |
  | `80/` | MetasoundBranches | 85 |
  | `85/` | DiscordBridge | 302 |
  | `302/` | CapyAiSdk | 31 |

  The same bug placed ModbusRTU (23 files) in `test_57_po_duplikatach/c_exit/ModbusRTU`, that is outside `Plugins/`, so the editor did not load it.
- **Repair (nothing was deleted).** All five plugins were moved with `robocopy /MOVE` to `<SCRATCH>/port_wtyczek_20261116/wylaczone_crash_57/`. The empty folders `161`, `302`, `80`, and `85` were moved to `<SCRATCH>/port_wtyczek_20261116/zablakane_foldery_desktop_20261127/` together with `NOTATKA.txt` and the file `c_exit_PRZENIESIONE_bledny_zapis.csv`.
- **Completeness checked on the morning of 2026-11-27.** `wylaczone_crash_57` contains 7 plugins, and the file counts match `PRZENIESIONE.csv`. Each has its `.uplugin` (ConvertTools contains the SavJsonConverter plugin). The four stray folders have 0 items each. `<REPO>` no longer has `161/`, `302/`, `80/`, or `85/`; `git status` shows only the known untracked `Plugins/`, `third_party/`, `production/memory/notes/`, and `production/questions/`.

## 6. Owner decisions (exact commands)

| Matter | Command / action | Needs the owner |
|---|---|---|
| PROJECT_TRUTH hash (3 tests: governance x2, unrealclaude x1) | after reading `PROJECT_TRUTH.md`: `python tools/team.py truth approve --by <owner>`. Agents do not approve this | yes |
| Authors in git history (test_history_authors_stay_impersonal) | history authors are impersonal. Do not record a personal git account here. | yes |
| Question about the owner's own content (53 hits of the project name in `Hygiene.test_no_personal_paths_projects_or_drives`) | a decision whether this content stays in the product (then enter the files in the test exceptions) or goes to a separate directory | yes |
| Working folder for the validation tools | one-time `setx CCGS_SCRATCH_ROOT <SCRATCH>` (default the neutral `C:\_SCRATCH_AI`) | yes |
| Windows SDK | keep pin 19041 in `%APPDATA%\Unreal Engine\UnrealBuildTool\BuildConfiguration.xml` (both engines build) or repair the incomplete SDK 10.0.26100 through the Visual Studio Installer (Modify, Windows 11 SDK 10.0.26100) | yes |
| Plugin duplicates (E1) | move one of the copies outside `Engine/Plugins`, for example to a folder in `<SCRATCH>`: on 5.7.4 MossPlugin, PlantingSystem, RestartEditor, and ScreenFade; on 5.8.4 BlenderEditorControlsPlugin, ScreenFade, and NiagaraUIRenderer | yes |
| Blender plugin in `<UE_5_8>` | no change, owner decision | yes |
| UnrealClaude in the repo | track only with `THIRD_PARTY_NOTICES` and a pinned commit (MIT); currently optional and untracked | yes |
| Pushing the commits | `git push origin ccgs-aaa-ue574-20261107` only after review | yes |
