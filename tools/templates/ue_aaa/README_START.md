# __N__ - start

1. `00_ustawienia_setup.bat` - silnik __ENGINE__, Git LFS, pliki Visual Studio.
2. `01_kompiluj_build.bat` - kompilacja edytora (najpierw ustawia wtyczki gatunków według `DefaultGenre`).
3. `07_przygotuj_tresc_content.bat` - treść szkieletu: dźwięki, tabele efektów, doświadczenia, GameFeatureData, mapy.
4. `03_uruchom_run.bat` - gra (menu główne); `05_testy_tests.bat` - testy.

## Domyślny gatunek (jedna wartość)

Aktywny od startu jest dokładnie jeden gatunek: `DefaultGenre` w `Config/DefaultGame.ini`, sekcja
`[/Script/__N__.__N__Settings]`.

    08_gatunek_genre.bat racing
    01_kompiluj_build.bat

Pierwsze polecenie zapisuje `DefaultGenre=racing` i ustawia `BuiltInInitialFeatureState`: `GenreRacing` = `Active`,
pozostałe wtyczki `Genre*` = `Registered`. Drugie przebudowuje grę. To wszystko - nic więcej nie trzeba zmieniać.
Ręcznie: zmień `DefaultGenre` w pliku (albo w edytorze: Ustawienia projektu > Game) i uruchom `01_kompiluj_build.bat`
(albo `python <CCGS>/tools/ue_run.py build`) - obie drogi same synchronizują pliki `.uplugin`.

Identyfikatory: `fps`, `tpp_action`, `rpg`, `strategy`, `racing`, `platformer`, `survival_horror`, `action_adventure`.
Test gatunku: `python <CCGS>/tools/ue_run.py test --filter Genre.<id>`.
Mapa testowa gatunku: `/Genre<X>/Maps/L_Genre<X>_Test` (np. `03_uruchom_run.bat /GenreRpg/Maps/L_GenreRpg_Test`).
