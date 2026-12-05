# __N__

A game on the **CCGS AAA skeleton** (Unreal Engine __ENGINE__, C++, Windows 10/11, DirectX 12 / SM6, Lumen, Nanite,
Virtual Shadow Maps). Genres from the CCGS catalogue (__GENRE_COUNT__) are separate Game Feature plugins, and so are the modifiers (__MOD_COUNT__); which genre
is the default is one value in configuration. The core does not know any genre by name.

## First run (Windows 10/11)

| Step | File | What it does |
|---|---|---|
| 0 | `00_ustawienia_setup.bat` | finds engine __ENGINE__, turns on Git LFS, creates Visual Studio files |
| 1 | `01_kompiluj_build.bat` | sets genre plugin states from `DefaultGenre`, compiles the editor (Development); `01_kompiluj_build.bat Shipping` compiles the game |
| 2 | `07_przygotuj_tresc_content.bat` | creates content with no window: physical materials, sounds, effect tables, experiences, GameFeatureData, the car, maps |
| 3 | `02_edytor_editor.bat` | opens the editor |
| 4 | `03_uruchom_run.bat [map]` | runs the game without the editor, for example `03_uruchom_run.bat /GenreRacing/Maps/L_GenreRacing_Test` |
| 5 | `05_testy_tests.bat` | unattended automation tests `__N__.*`, `Genre.*` and `Mod.*` |
| 6 | `06_lokalizacja_localization.bat` | English text: gather and compile |
| 7 | `04_paczka_package.bat [Shipping]` | Windows package (pak + IoStore, VC++ prerequisites) in `Paczki\` |
| - | `08_gatunek_genre.bat <id>` | changes the default genre (then step 1); with no argument it prints the state |

Engine: scripts read `ue_root.local.bat` (written by `ue_run new`, not in git), then `UE_ROOT` /
`UE_ROOT___ENGINEU__`, then the Epic Games Launcher registry entry.

Requirements: Windows 10 or 11 (64-bit), a DirectX 12 card (Shader Model 6), Visual Studio 2022 with MSVC 14.38+ and
Windows SDK 10.0.19041+. Python: scripts use the engine's Python (`Engine\Binaries\ThirdParty\Python3`).

## Genres

| genre_id | Plugin | Test map | What works immediately |
|---|---|---|---|
| `fps` | `GenreFps` | `/GenreFps/Maps/L_GenreFps_Test` | first-person camera, hitscan, a fixed fire rate independent of the frame rate, magazine and reserve, reload, aim, sprint, crouch |
| `tpp_action` | `GenreTppAction` | `/GenreTppAction/Maps/L_GenreTppAction_Test` | third-person camera with collision, a 3-hit combo, a dodge with invulnerability frames, block, lock-on |
| `rpg` | `GenreRpg` | `/GenreRpg/Maps/L_GenreRpg_Test` | stats and levels from a table, inventory from an item table, a quest from an NPC, save and load |
| `strategy` | `GenreStrategy` | `/GenreStrategy/Maps/L_GenreStrategy_Test` | RTS camera (WASD, edge, wheel, Q/E), selection and a drag box, move orders, resource gathering, grid building |
| `racing` | `GenreRacing` | `/GenreRacing/Maps/L_GenreRacing_Test` | Chaos vehicle (4 wheels, torque curve), chase and bumper cameras, countdown, checkpoints, laps |
| `platformer` | `GenrePlatformer` | `/GenrePlatformer/Maps/L_GenrePlatformer_Test` | coyote time, jump buffer, variable jump height, double jump, dash, checkpoints, coins, death zones, springs; side view in configuration |
| `survival_horror` | `GenreSurvivalHorror` | `/GenreSurvivalHorror/Maps/L_GenreSurvivalHorror_Test` | flashlight with a battery, slot inventory with crafting, an enemy with sight and hearing, a save room, condition (GAS) |
| `action_adventure` | `GenreActionAdventure` | `/GenreActionAdventure/Maps/L_GenreActionAdventure_Test` | climbing and mantle, a context camera, a gate opened by an ability (gameplay tag), a lever and a door, melee |

Esc returns to the main menu (`/Game/Maps/L_MainMenu`): a button for every genre (the default is marked) and quit.

### Changing the default genre

One value: `DefaultGenre` in `[/Script/__N__.__N__Settings]` (`Config/DefaultGame.ini`, in the editor Project Settings
> Game). `08_gatunek_genre.bat rpg` writes it and sets `BuiltInInitialFeatureState` on the plugins: the default is
`Active`, the others `Registered`. `01_kompiluj_build.bat` and `ue_run build` do the same on every compile.
During play the map's experience enables its own plugins regardless of that setting, so every test map works.

## How it is built

- Core `Source/__N__`: GameInstance (language, save), GameMode (experience -> Game Feature plugins -> pawn),
  GameState, PlayerState with GameplayAbilities (health, condition), PlayerController, the base character, the genre
  trait component (Enhanced Input and a HUD built in code), the save subsystem, the effects subsystem. No genre names.
- Genres: `Plugins/GameFeatures/Genre<X>` - genre code and tests; `Genre<X>` (GameFeatureData) adds the genre trait
  component to the player controller (`GameFeatureAction_AddComponents`).
- Experiences: `/Genre<X>/Experiences/DA_Exp_<id>` (menu: `/Game/Experiences/DA_Exp_menu`) - plugins to
  enable, pawn, cursor, music state, ambient beds. The URL option `?Experience=<path>` overrides the map.

## Effects (picture and sound together)

Specification: `Scripts/effects-events.yaml` (64 events, 18 surfaces, concurrency classes, attenuation, buses,
ducking, hybrid rules). It produces `/Game/FX/DT_FxEvents` and `/Game/FX/DT_FxSlots`. A slot `<event>[.<surface>][@<genre>]`
points at a Niagara system or the built-in particle burst (`FxBurst`) and a sound. For the active genre set: the main genre,
then the order in the specification; `@genre` variants for events that override, music only from the main genre,
no surface -> `default`. Limits: 64 voices, 24 impact bursts at once. Log: `CCGS_FX ...`.
In-game check: run with `-CcgsSelfTest` - each genre event fires once, log `CCGS_SELFTEST PASS`.

External assets: only through
`python <CCGS>/tools/ue_run.py fx-import --manifest <effects-asset-manifest.csv> --uproject __N__.uproject`
(copies, never moves; writes `Provenance/fx_provenance.csv` and `Scripts/fx_overrides.json`; `do_oceny` rows
without an explicit assignment are skipped and listed in the report), then step 2 again. Details in `Provenance/README.md`.
