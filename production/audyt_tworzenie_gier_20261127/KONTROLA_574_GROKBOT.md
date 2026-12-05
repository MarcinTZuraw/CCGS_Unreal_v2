# Independent check of the AAA skeleton on UE 5.7.4 (a second pair of eyes)

- Date: 2026-11-27, 21:50–23:50 (London time). Commit under check: `5307f70` (HEAD). Note: the working tree had uncommitted changes from the technical owner (`tools/ue_run.py`, new `tools/ue_ubt_guard.py`), so runs after 23:35 already used that version of `ue_run.py`.
- Engine: UE 5.7.4 (`G:` – Epic install). Editor flags always `-RenderOffScreen -muteaudio` (never `-nullrhi` / `-nosound`). Test projects in `<SCRATCH>` (outside the CCGS kit). Nothing was approved on the author's behalf in the live repo.
- Run notes: `<SCRATCH>/notes.md`, static check `<SCRATCH>/static_check.json`, final runner `<SCRATCH>/runner_reszta.ps1` + `DONE.txt`.

## Results

| Project | Command | Win10/11 startup files + configuration | Active plugins | Editor build Win64 Development | Setup / Verify | Automation `SzkieletAaa.+Genre.+Mod.` | Notes |
|---|---|---|---|---|---|---|---|
| moba | `new --template aaa --preset moba_online` | OK | GenreMoba, ModMultiplayerOnline | PASS (13 min) | setup PASS (2nd attempt), verify PASS (2nd attempt) | **65/65** | 1st setup hung behind a second UBT; 1st verify: crash on exit |
| br | `--preset battle_royale` | OK | GenreFps, ModMultiplayerOnline, ModOpenWorld | PASS (45 min, HDD busy) | not run | not run | **unfinished** (build only) |
| racing | `--genre racing` | OK | GenreRacing | PASS (22 min) | PASS / PASS | **65/65** | self-test PASS, `pawn_check=ok:vehicle_moved_2418_cm_at_58.5_km/h` |
| owrpg | `--preset open_world_rpg` | OK | GenreRpg, ModOpenWorld | PASS (21 min) | not run | not run | **unfinished** (build only) |

The generator every time: PASS, 20 genre plugins + 3 modifiers, 131 events × 18 surfaces, 610 slots, 2340 hybrid sets.

### 1. Startup files (script check, without UE)
- Every project: `SzkieletAaa.uproject` (`EngineAssociation` 5.7), `Config/Default{Engine,Game,Input,Editor,Scalability}.ini`, `Config/Windows/WindowsEngine.ini` and `WindowsGame.ini`, section `[/Script/WindowsTargetPlatform.WindowsTargetSettings]` with `DefaultGraphicsRHI_DX12`, `Source/SzkieletAaa.Target.cs` and `SzkieletAaaEditor.Target.cs` with `BuildSettingsVersion.V6` / `EngineIncludeOrderVersion.Unreal5_7`.
- Startup scripts: 11 `.bat` files (`00_ustawienia_setup.bat` … `08_gatunek_genre.bat`, `_silnik_engine.bat`, `ue_root.local.bat`); the template has no `.ps1` files (that is not an error).
- `DefaultGenre`, `+OtherGenres`, `+ActiveModifiers` in `DefaultGame.ini` match the preset from `genres.json`; `BuiltInInitialFeatureState=Active` is exactly the preset plugins, the rest `Registered`.
- The genre plugin README has a line `genre_id: <id>`, modifier plugins `modifier_id: <id>`.

### 2–3. Build and tests
- All 4 Editor Win64 Development builds on 5.7.4: PASS.
- Automation moba and racing: 65/65 (matching the technical owner's result of 65/65 on 5.7.4). `SzkieletAaa.Fx.Hybrids`: `combinations=2340 failed=0 events=131 slots=610 genres=20 modifiers=3`; `SzkieletAaa.Fx.Validate`: `blocked_for_shipping=0`.
- Racing, self-test in `-game -CcgsSelfTest` mode in the editor (not from a package; `package` + `launch --selftest` were not part of this check): `CCGS_SELFTEST PASS genre=racing pawn=GenreRacingVehicle_0 ... fx_fired=21 fx_found=21 problems=0 features_failed=0 pawn_check=ok:vehicle_moved_2418_cm_at_58.5_km/h` (24.2 m > 1 m, 58.5 km/h > 5 km/h).

### 4. Effects (script, without UE)
- `Scripts/fx_events.json` has 131 events = `effects-events.yaml`. For events that concern the selected genres and modifiers (moba 33, br 41, racing 26, owrpg 41) every slot in `Scripts/fx_slots.json` has sound and VFX (Niagara, burst, screen VFX, decal, or camera shake), and surface-dependent events have a slot for each of the 18 surfaces. Gaps: 0.

### 5. Scenario gate
Tests in a one-off copy of `git archive HEAD` in `<SCRATCH>/gate_copy` (nothing was written in the live repo):
- Without a scenario: 13 variants of `step.py begin` refused with code 1 `SCENARIO FIRST [scenario_missing]`: 5 agents (game-designer, creative-director, producer, lead-programmer, unreal-specialist) on `concept.game-concept`, `production.implement`, `--paths design/...` and `--paths Source/...` without `--stage`, without `--stage` and `--paths`, `CCGS_OWNERSHIP_MODE=off`, `CCGS_DOD=off`, stage `author.scenario`. Ordinary work on kit files (`--paths docs/...`) is refused only for lack of a lock (as designed).
- `locks.py acquire` on game data (`design/gdd/...`, `Source/Game/Gameplay/...`, `tests/...`, `design/scenario/scenario.md`, also with `CCGS_OWNERSHIP_MODE=off`): code 1. Hooks `guard` and `guard-bash` with `CCGS_AGENT`: code 2 (blocked).
- `team.py scenario approve --by creative-director` and `--by producer`: refused ("only the game author approves the scenario").
- Only in the copy: approval of the example scenario as the author, to check the state after the gate. `begin` stops being blocked by the scenario, but `truth_not_approved`, `handoff_missing`, and `milestone_entry` still block it. Editing the scenario after approval immediately closes work (`scenario_changed`).
- No agent flag bypasses the gate.

### 6. Python test set
- `suite_per_file`: 55 files, **1030 passed / 6 failed / 43 skipped / 0 errors**.
- 6 old failures wait on author decisions: `test_no_personal_refs` (authors in git history), `test_governance` ×2 (hash of `PROJECT_TRUTH.md`), `test_repo_integrity` Hygiene and DocLinks, `test_unrealclaude` (pins 5.7.4/5.8.4). `test_ue_aaa_template` and `test_ue_run` are green, so after the racing fix there is one old failure fewer than the 7 reported earlier.

## Findings

1. **Setup hangs when a second UBT is running** (technical side: tools). `ccgs_aaa_setup.py` for moba hung for 33 min after `Launching UnrealBuildTool... -Mode=QueryTargets`, because another project's build held the UBT mutex (`-WaitMutex`). The editor was killed, and the second attempt after the builds finished passed in 1 min. The technical owner adds a UBT lock and a QueryTargets timeout in stage 4 (`tools/ue_ubt_guard.py` is already in the working tree). Recommendation: one UE/UBT process at a time, enforced by the runner.
2. **Crash 0xC0000005 on editor exit** (technical side: tools/engine). The first `ccgs_verify_content.py` for moba printed `CCGS_VERIFY OK`, but the process ended with code 3221225477 after `LogExit: Exiting.`, so `ue_run` correctly reported FAIL. Second attempt: PASS with code 0. One-off, to watch.
3. br and owrpg: build only (PASS); setup, verify, and automation were not run for lack of time. Status: **unfinished**.
4. Environment: the working directory is on an HDD. Parallel UBT and the editor saturated the disk (over 500% disk time), which is why the br build took 45 min.
5. On the catalog, pipeline, and agent documentation side no errors were found (effects, presets, plugins, and the gate match the data).

## Final state
After the end: 0 UnrealEditor/UnrealBuildTool/ShaderCompileWorker/dotnet processes started by the check.
