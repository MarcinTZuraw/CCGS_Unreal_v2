# AAA game skeleton for UE 5.7.4 and 5.8.4

A C++ template in `tools/templates/ue_aaa`, rendered by `tools/ue_aaa_template.py`. One command creates a complete game project with genres from the catalog (`.claude/docs/genres/genres.json`) as GameFeature plugins, modifiers (`Mod*`), startup files for Windows 10/11, pl/en texts, and a data-driven effects layer. Skill: `.claude/skills/ue-aaa-skeleton/SKILL.md`.

## Quick start

```
python tools/ue_run.py genres
python tools/ue_run.py new --template aaa --name MojaGra --engine 5.7 --dir <folder outside the kit> --genre fps [--mod coop]... [--preset <id>]
python tools/ue_run.py build  --uproject <folder>/MojaGra.uproject
python tools/ue_run.py python --uproject <folder>/MojaGra.uproject --script Scripts/ccgs_aaa_setup.py
python tools/ue_run.py python --uproject <folder>/MojaGra.uproject --script Scripts/ccgs_verify_content.py
python tools/ue_run.py test   --uproject <folder>/MojaGra.uproject --filter "MojaGra.+Genre.+Mod."
python tools/ue_run.py package --uproject <folder>/MojaGra.uproject --out <folder>/Archive
python tools/ue_run.py launch --archive <folder>/Archive --map /GenreFps/Maps/L_GenreFps_Test --selftest
```

`--engine 5.8` gives a project for UE 5.8.4 (Target V7/Unreal5_8). Inside the project the same steps are run by the files `00_...bat` through `08_gatunek_genre.bat` (described in the project's `README.md` and `README_START.md`).

## Genres

| genre_id | Plugin | Test map | Tests |
|---|---|---|---|
| fps | GenreFps | /GenreFps/Maps/L_GenreFps_Test | Genre.fps.* |
| tpp_action | GenreTppAction | /GenreTppAction/Maps/L_GenreTppAction_Test | Genre.tpp_action.* |
| rpg | GenreRpg | /GenreRpg/Maps/L_GenreRpg_Test | Genre.rpg.* |
| strategy | GenreStrategy | /GenreStrategy/Maps/L_GenreStrategy_Test | Genre.strategy.* |
| racing | GenreRacing | /GenreRacing/Maps/L_GenreRacing_Test | Genre.racing.* |
| platformer | GenrePlatformer | /GenrePlatformer/Maps/L_GenrePlatformer_Test | Genre.platformer.* |
| survival_horror | GenreSurvivalHorror | /GenreSurvivalHorror/Maps/L_GenreSurvivalHorror_Test | Genre.survival_horror.* |
| action_adventure | GenreActionAdventure | /GenreActionAdventure/Maps/L_GenreActionAdventure_Test | Genre.action_adventure.* |

The table shows eight genres written by hand in the template. Plugins are generated from data: every catalog entry (`genres.json` + `genre-acceptance.json`, `"kind": "genre"` or no `kind`) gets a `Genre<PascalId>` plugin. A genre without a hand-written plugin gets a technical skeleton from `tools/ue_aaa_scaffold.py`: input actions from the criteria (keyboard/mouse + gamepad), HUD keys, a pawn on the core character, tests `Genre.<id>.Smoke` and `Genre.<id>.Input`, a README with the `readme_line` from the catalog (`genre_id: <id>`) and a list of open criteria; the test prefix comes from `automation_test_prefix`. The generator invents no genre mechanics; those are later tasks according to the acceptance criteria.

`python tools/ue_run.py genres` prints the catalog and the plugins (hand-written/generated, criterion count, whether the genre is in `effects-events.yaml`) and ends FAIL when an entry has no acceptance criteria. `--scaffold-into <folder>` writes the generated plugins for review (it never overwrites). The test `tools/test_ue_aaa_template.py` (Catalogue) fails when a catalog genre or modifier has no plugin or no criteria.

## Modifiers and presets

- A modifier (for example open world, online play, cooperation) is an entry with `"kind": "modifier"` or under the catalog's modifier key. Each gets a `Mod<PascalId>` plugin with the line `modifier_id: <id>`, a component added to the core player controller, and tests `Mod.<id>.Smoke`, `Mod.<id>.Combine` (it combines with every genre).
- Active modifiers: lines `+ActiveModifiers=<id>` in `Config/DefaultGame.ini`; change: `python Scripts/ccgs_genre.py mod add|remove <id>`, then build. GameMode enables them beside the genre plugin of each experience.
- A catalog preset (`presets` in `genres.json`, for example `online_shooter`, `battle_royale`, `moba_online`, `coop_shooter`, `coop_survival`, `open_world_rpg`, `open_world_action_adventure`, `roguelite_coop`, `mmo_lite`) sets at generation: the main genre (`main_genre`, or through `--genre` one of `main_genre_alternatives` — another genre is rejected), extra genres (`other_genres` → `+OtherGenres=`, plugins `Active`), and modifiers (`+ActiveModifiers=`). List: `python tools/ue_run.py genres`.

The default genre is one value: `DefaultGenre` in `Config/DefaultGame.ini`. `Scripts/ccgs_genre.py sync` (run by the build) sets its plugin to `Active` and the rest to `Registered`. Change: `08_gatunek_genre.bat <id>` or `python Scripts/ccgs_genre.py set <id>`, then build. Acceptance criteria for every genre: `.claude/docs/genres/genre-acceptance.json`.

## Effects (VFX/SFX)

- Source: `.claude/docs/genres/effects-events.yaml` (the event and surface counts come from the file; order from `genre_order`/`modifier_order`; hybrid rules). Sound and VFX recipes are assigned to the event category, so every event has a default `wlasny_PP` effect. The template copies the file into the project's `Scripts/` and builds `DT_FxEvents` and `DT_FxSlots` from it.
- `U<Name>FxSubsystem` resolves the event for the active genre set (priority: main genre, then catalog order); music takes only the main genre. At generation, sets are checked per `hybrid_rules.verification`: every set of 1-3 identifiers (genres + modifiers, at least one genre, every genre as main) and a random sample of larger sets with a fixed seed; a variant is supplied only by the active genre that knows the event.
- Default assets are our own (`wlasny_PP`): procedural WAV sounds and procedural particle effects; the record is in `Provenance/fx_provenance.csv`.

## Asset import from a manifest

```
python tools/ue_run.py fx-import --manifest .claude/docs/genres/effects-asset-manifest.csv --uproject <folder>/MojaGra.uproject --dry-run
python tools/ue_run.py fx-import --manifest .claude/docs/genres/effects-asset-manifest.csv --uproject <folder>/MojaGra.uproject
```

- Copy only, and only into the game project (a project inside the kit is rejected); source files stay untouched.
- Rows `licencja_nieznana` are skipped; a `.uasset` newer than the project engine is skipped.
- Rows `do_oceny` are skipped unless the columns `zdarzenie` (and `powierzchnia` for surface-dependent events) explicitly name a slot; the skipped list is in `Saved/CCGS/fx_import_report.json`.
- Result: `Scripts/fx_overrides.json` (slot overrides) and appended rows in `Provenance/fx_provenance.csv`. Then run `Scripts/ccgs_aaa_setup.py` again.

## Kit license rule

Only `wlasny_PP` and explicitly redistributable CC0/MIT licenses enter the CCGS template (through LFS). Everything else from the asset library is copied only into generated game projects, through the import script, with a record of origin. The gate `Scripts/ccgs_licence_check.py --config Shipping` blocks a Shipping package that contains an asset with a disallowed license.

## Tests

- `python tools/test_ue_aaa_template.py` — catalog completeness (a plugin and criteria for every entry), a synthetic catalog (new genre, modifiers, preset), criteria AC-C01..C14 checkable without the engine, input, HUD, test names, maps, effect tables, a sound and VFX recipe for every event, hybrid verification, presets, the genre switch, translations, hygiene.
- `python tools/test_fx_import.py` — import rules on test data.
- `python tools/test_ue_run.py` — runner commands (class AaaSkeleton).
- In the engine: automated tests `Genre.<id>.*` and `Mod.<id>.*`, `Scripts/ccgs_verify_content.py`, `launch --selftest`.

## Known gaps

- Particle effects are a procedural stand-in in C++ (no Niagara assets); real Niagara systems come from import.
- The racing car is a procedural glTF model imported in `ccgs_aaa_setup.py`.
- Generated genres have only a technical skeleton; the project tests named in the criteria are in the plugin README as open.
- Genres outside `effects-events.yaml` use only the base events until the catalog owner adds their events.
