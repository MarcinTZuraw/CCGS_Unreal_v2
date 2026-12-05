# __N__ - start

1. `00_ustawienia_setup.bat` - engine __ENGINE__, Git LFS, Visual Studio files.
2. `01_kompiluj_build.bat` - editor compile (first it sets genre plugin states from `DefaultGenre`).
3. `07_przygotuj_tresc_content.bat` - skeleton content: sounds, effect tables, experiences, GameFeatureData, maps.
4. `03_uruchom_run.bat` - the game (main menu); `05_testy_tests.bat` - tests.

## Default genre (one value)

Exactly one genre is active at startup: `DefaultGenre` in `Config/DefaultGame.ini`, section
`[/Script/__N__.__N__Settings]`.

    08_gatunek_genre.bat racing
    01_kompiluj_build.bat

The first command writes `DefaultGenre=racing` and sets `BuiltInInitialFeatureState`: `GenreRacing` = `Active`,
the other `Genre*` plugins = `Registered`. The second rebuilds the game. That is the whole change.
By hand: change `DefaultGenre` in the file (or in the editor: Project Settings > Game) and run `01_kompiluj_build.bat`
(or `python <CCGS>/tools/ue_run.py build`). Both paths sync the `.uplugin` files.

Identifiers: `fps`, `tpp_action`, `rpg`, `strategy`, `racing`, `platformer`, `survival_horror`, `action_adventure`.
Genre test: `python <CCGS>/tools/ue_run.py test --filter Genre.<id>`.
Genre test map: `/Genre<X>/Maps/L_Genre<X>_Test` (for example `03_uruchom_run.bat /GenreRpg/Maps/L_GenreRpg_Test`).
