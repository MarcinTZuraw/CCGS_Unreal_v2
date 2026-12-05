# AAA skeleton UE 5.7.4 / 5.8.4 - test results (2026-11-27)

Owner: devops-engineer (task aaa-skeleton). Logs and test projects sit in the working directory outside the repository
(to be reproduced); this file is the only record of the results in the repository.

## Generator

- Command: `python tools/ue_run.py new --template aaa --name <Game> --engine 5.7|5.8 --dir <folder> [--genre <id>] [--mod <id>]... [--preset <id>]`
- Data: `.claude/docs/genres/genres.json` (schema 2: `genre_order`, `modifier_order`, `presets`, `presets_rule`),
  `genre-acceptance.json`, `effects-events.yaml` (schema 2, `hybrid_rules.verification`).
- Genres (20): fps, tpp_action, rpg, strategy, racing, platformer, survival_horror, action_adventure, fighting, sports,
  puzzle, sim_management, stealth, roguelike, metroidvania, narrative_adventure, rhythm, sandbox_building,
  card_deckbuilder, moba. Plugins `Genre<PascalId>`; the first 8 written by hand, 12 generated
  (`tools/ue_aaa_scaffold.py`, technical tests Smoke/Input).
- Modifiers (3): open_world, multiplayer_online, coop -> `ModOpenWorld`, `ModMultiplayerOnline`, `ModCoop`.
- Presets (9): online_shooter, battle_royale, moba_online, coop_shooter, coop_survival, open_world_rpg,
  open_world_action_adventure, roguelite_coop, mmo_lite.

## Effect matrix (from the data)

| Item | Value |
|---|---|
| Events | 131 (22 categories, including 6 moba events) |
| Surfaces | 18 |
| Slots (`DT_FxSlots` rows) | 610 (122 genre variants, 378 surface) |
| Sound and VFX recipes | every event (a recipe per category, test `test_every_event_has_sound_and_vfx_recipe`) |
| Hybrid verification | 2340 sets: 2040 of all 1-3 id sets + 300 random (fixed seed); 5380 runs with a primary genre; 1,214,145 resolutions; 0 problems |
| Default slot licenses | wlasny_PP: 610 |
| In engine (test `SzkieletAaa.Fx.Hybrids`) | combinations=2340 resolved=1209874 failed=0 events=131 slots=610 genres=20 modifiers=3 |

Effect import from the manifest (into the game project only, a `--dry-run` attempt on the 5.7 instance): 333 rows to copy
(license producent_1_1), 7 slot overrides, 21 alternatives, 207 do_oceny rows skipped, 279 other rows skipped
(136 UE 5.8 packs unusable on 5.7, 62 require engine 5.6, 81 engine 5.5), 0 errors. Slots in the test projects:
610 own (wlasny_PP), 0 from the manifest (the real import was not run).

## Engine tests (Automation, filter `SzkieletAaa.+Genre.+Mod.`)

One instance per engine (project `SzkieletAaa`), presets switched by the generated switch
(`Scripts/ccgs_genre.py set/mod`, then a build): fps base, moba_online (moba + multiplayer_online),
mmo_lite (rpg + open_world + multiplayer_online + coop). All 23 plugins compile in every instance.

| Genre / modifier | 5.7.4 base | 5.7.4 moba_online | 5.7.4 mmo_lite | 5.8.4 base | 5.8.4 moba_online | 5.8.4 mmo_lite |
|---|---|---|---|---|---|---|
| fps | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| tpp_action | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| rpg | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| strategy | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| racing | 2/3 | 2/3 | 2/3 | 2/3 | 2/3 | 2/3 |
| platformer | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| survival_horror | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| action_adventure | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| fighting, sports, puzzle, sim_management, stealth, roguelike, metroidvania, narrative_adventure, rhythm, sandbox_building, card_deckbuilder, moba | 2/2 each | 2/2 each | 2/2 each | 2/2 each | 2/2 each | 2/2 each |
| Mod.open_world, Mod.multiplayer_online, Mod.coop | 2/2 each | 2/2 each | 2/2 each | 2/2 each | 2/2 each | 2/2 each |
| SzkieletAaa.Core / .Fx / Audio.Metasound | 2/2, 3/3, 3/3 | same | same | same | same | same |
| Total | 64/65 | 64/65 | 64/65 | 64/65 | 64/65 | 64/65 |

The only failure: `Genre.racing.Vehicle` (throttle moves the car). Diagnostics in the test: in the test world created by
`UWorld::CreateWorld` the Chaos solver takes only one step (a cube dropped from 1000 cm falls 0.3 cm in 30 frames,
velocity = one gravity step), so the vehicle cannot move. The other racing tests (Smoke, HUD) pass,
and the packaged game loads the racing map with self-test PASS. Open task: a driving test as a PIE test or an in-game test.

Setup (`Scripts/ccgs_aaa_setup.py`) and content verification (`Scripts/ccgs_verify_content.py`): PASS on both engines
(after the fix: expected GameFeatureData count = genres + modifiers = 23).

## Build, package, launch, screenshot

| Instance | Editor build | Package (BuildCookRun) | Launch (Load map complete, 0 Error: lines, CCGS_SELFTEST PASS) | Screenshot |
|---|---|---|---|---|
| 5.7.4 fps base | PASS | PASS | PASS (fps map; racing map PASS) | PASS |
| 5.7.4 moba_online | PASS | PASS | PASS (moba map) | PASS |
| 5.7.4 mmo_lite | PASS | - | - | - |
| 5.8.4 fps base | PASS | PASS | PASS (fps map; racing map PASS) | PASS |
| 5.8.4 moba_online | PASS | PASS | PASS (moba map) | PASS |
| 5.8.4 mmo_lite | PASS | - | - | - |

In-game self-test: `CCGS_SELFTEST PASS genre=fps ... events=131 slots=610 problems=0 features_failed=0`.

## Python tests (kit and PC)

`tools/test_ue_aaa_template.py`, `tools/test_ue_run.py`, `tools/test_fx_import.py`, `tools/test_genre_catalogue.py`:
75 passed on the PC (before the setup fix), after it `test_ue_aaa_template.py` 36/36. Full set: see the task report.

## Environment notes

- The working directory sits on a 5400 rpm HDD: the first use of a fresh PCH (2-2.5 GB) reads it randomly
  at ~0.5-1.5 MB/s and compilation stalls for 10+ minutes (it looked like a UBA hang). Workaround: a sequential read of the
  .pch file into the cache before compilation (~50 s). Recommendation: working directory on an SSD.
- New projects from a preset (`new --preset`) generate correctly (unit tests and a PC trial: moba_online,
  mmo_lite), but their full first compilation did not fit in the time because of the above; preset e2e
  was done with the switch in a built instance.
