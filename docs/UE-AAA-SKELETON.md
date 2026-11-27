# Szkielet gry AAA dla UE 5.7.4 i 5.8.4

Szablon C++ w `tools/templates/ue_aaa`, renderowany przez `tools/ue_aaa_template.py`. Jedno polecenie tworzy kompletny projekt gry z gatunkami z katalogu (`.claude/docs/genres/genres.json`) jako wtyczkami GameFeature, modyfikatorami (`Mod*`), plikami startowymi dla Windows 10/11, tekstami pl/en i warstwą efektów sterowaną danymi. Skill: `.claude/skills/ue-aaa-skeleton/SKILL.md`.

## Szybki start

```
python tools/ue_run.py genres
python tools/ue_run.py new --template aaa --name MojaGra --engine 5.7 --dir <folder poza zestawem> --genre fps [--mod coop]... [--preset <id>]
python tools/ue_run.py build  --uproject <folder>/MojaGra.uproject
python tools/ue_run.py python --uproject <folder>/MojaGra.uproject --script Scripts/ccgs_aaa_setup.py
python tools/ue_run.py python --uproject <folder>/MojaGra.uproject --script Scripts/ccgs_verify_content.py
python tools/ue_run.py test   --uproject <folder>/MojaGra.uproject --filter "MojaGra.+Genre.+Mod."
python tools/ue_run.py package --uproject <folder>/MojaGra.uproject --out <folder>/Archive
python tools/ue_run.py launch --archive <folder>/Archive --map /GenreFps/Maps/L_GenreFps_Test --selftest
```

`--engine 5.8` daje projekt dla UE 5.8.4 (Target V7/Unreal5_8). W samym projekcie te same kroki wykonują pliki `00_...bat` do `08_gatunek_genre.bat` (opis w `README.md` i `README_START.md` projektu).

## Gatunki

| genre_id | Wtyczka | Mapa testowa | Testy |
|---|---|---|---|
| fps | GenreFps | /GenreFps/Maps/L_GenreFps_Test | Genre.fps.* |
| tpp_action | GenreTppAction | /GenreTppAction/Maps/L_GenreTppAction_Test | Genre.tpp_action.* |
| rpg | GenreRpg | /GenreRpg/Maps/L_GenreRpg_Test | Genre.rpg.* |
| strategy | GenreStrategy | /GenreStrategy/Maps/L_GenreStrategy_Test | Genre.strategy.* |
| racing | GenreRacing | /GenreRacing/Maps/L_GenreRacing_Test | Genre.racing.* |
| platformer | GenrePlatformer | /GenrePlatformer/Maps/L_GenrePlatformer_Test | Genre.platformer.* |
| survival_horror | GenreSurvivalHorror | /GenreSurvivalHorror/Maps/L_GenreSurvivalHorror_Test | Genre.survival_horror.* |
| action_adventure | GenreActionAdventure | /GenreActionAdventure/Maps/L_GenreActionAdventure_Test | Genre.action_adventure.* |

Tabela pokazuje osiem gatunków napisanych ręcznie w szablonie. Wtyczki są generowane z danych: każdy wpis katalogu (`genres.json` + `genre-acceptance.json`, `"kind": "genre"` albo brak `kind`) dostaje wtyczkę `Genre<PascalId>`. Gatunek bez ręcznej wtyczki dostaje szkielet techniczny z `tools/ue_aaa_scaffold.py`: akcje wejścia z kryteriów (klawiatura/mysz + pad), klucze HUD, pionek na postaci rdzenia, testy `Genre.<id>.Smoke` i `Genre.<id>.Input`, README z linią `readme_line` z katalogu (`genre_id: <id>`) i listą otwartych kryteriów; prefiks testów z `automation_test_prefix`. Mechanik gatunku generator nie wymyśla - to kolejne zadania według kryteriów odbioru.

`python tools/ue_run.py genres` wypisuje katalog i wtyczki (ręczna/generowana, liczba kryteriów, czy gatunek jest w `effects-events.yaml`) i kończy się FAIL, gdy wpis nie ma kryteriów odbioru. `--scaffold-into <folder>` zapisuje wygenerowane wtyczki do przejrzenia (nigdy nie nadpisuje). Test `tools/test_ue_aaa_template.py` (Catalogue) nie przechodzi, gdy gatunek lub modyfikator katalogu nie ma wtyczki albo kryteriów.

## Modyfikatory i presety

- Modyfikator (np. otwarty świat, gra sieciowa, kooperacja) to wpis z `"kind": "modifier"` albo pod kluczem modyfikatorów katalogu. Każdy dostaje wtyczkę `Mod<PascalId>` z linią `modifier_id: <id>`, komponentem dodawanym do kontrolera gracza rdzenia i testami `Mod.<id>.Smoke`, `Mod.<id>.Combine` (łączy się z każdym gatunkiem).
- Aktywne modyfikatory: linie `+ActiveModifiers=<id>` w `Config/DefaultGame.ini`; zmiana: `python Scripts/ccgs_genre.py mod add|remove <id>`, potem build. GameMode włącza je obok wtyczki gatunku każdego doświadczenia.
- Preset katalogu (`presets` w `genres.json`, np. `online_shooter`, `battle_royale`, `moba_online`, `coop_shooter`, `coop_survival`, `open_world_rpg`, `open_world_action_adventure`, `roguelite_coop`, `mmo_lite`) ustawia przy generowaniu: gatunek główny (`main_genre`, albo przez `--genre` jedną z `main_genre_alternatives` - inny gatunek jest odrzucany), gatunki dodatkowe (`other_genres` → `+OtherGenres=`, wtyczki `Active`) i modyfikatory (`+ActiveModifiers=`). Lista: `python tools/ue_run.py genres`.

Gatunek domyślny to jedna wartość: `DefaultGenre` w `Config/DefaultGame.ini`. `Scripts/ccgs_genre.py sync` (uruchamiany przez build) ustawia jego wtyczkę na `Active`, pozostałe na `Registered`. Zmiana: `08_gatunek_genre.bat <id>` albo `python Scripts/ccgs_genre.py set <id>`, potem build. Kryteria odbioru każdego gatunku: `.claude/docs/genres/genre-acceptance.json`.

## Efekty (VFX/SFX)

- Źródło: `.claude/docs/genres/effects-events.yaml` (liczba zdarzeń i powierzchni wynika z pliku; kolejność z `genre_order`/`modifier_order`; reguły hybryd). Przepisy dźwięku i VFX są przypisane do kategorii zdarzenia, więc każde zdarzenie ma domyślny efekt `wlasny_PP`. Szablon kopiuje plik do `Scripts/` projektu i buduje z niego `DT_FxEvents` i `DT_FxSlots`.
- `U<Nazwa>FxSubsystem` rozstrzyga zdarzenie dla aktywnego zestawu gatunków (pierwszeństwo: gatunek główny, potem kolejność z katalogu); muzyka bierze tylko gatunek główny. Przy generowaniu sprawdzane są zestawy według `hybrid_rules.verification`: wszystkie zestawy 1-3 identyfikatorów (gatunki + modyfikatory, co najmniej jeden gatunek, każdy gatunek jako główny) oraz losowa próbka większych zestawów ze stałym ziarnem; wariant dostarcza tylko aktywny gatunek, który zna zdarzenie.
- Domyślne zasoby są własne (`wlasny_PP`): proceduralne dźwięki WAV i proceduralne efekty cząsteczkowe; zapis w `Provenance/fx_provenance.csv`.

## Import zasobów z manifestu

```
python tools/ue_run.py fx-import --manifest .claude/docs/genres/effects-asset-manifest.csv --uproject <folder>/MojaGra.uproject --dry-run
python tools/ue_run.py fx-import --manifest .claude/docs/genres/effects-asset-manifest.csv --uproject <folder>/MojaGra.uproject
```

- Tylko kopiowanie, tylko do projektu gry (projekt wewnątrz zestawu jest odrzucany); pliki źródłowe zostają nietknięte.
- Wiersze `licencja_nieznana` są pomijane; `.uasset` nowszy niż silnik projektu jest pomijany.
- Wiersze `do_oceny` są pomijane, chyba że kolumny `zdarzenie` (i `powierzchnia` dla zdarzeń zależnych od powierzchni) jawnie wskazują slot; lista pominiętych jest w `Saved/CCGS/fx_import_report.json`.
- Wynik: `Scripts/fx_overrides.json` (nadpisania slotów) i dopisane wiersze w `Provenance/fx_provenance.csv`. Potem ponownie `Scripts/ccgs_aaa_setup.py`.

## Zasada licencji zestawu

Do szablonu CCGS trafia tylko `wlasny_PP` i jawnie redystrybuowalne licencje CC0/MIT (przez LFS). Wszystko inne z biblioteki zasobów jest kopiowane wyłącznie do wygenerowanych projektów gier, przez skrypt importu, z zapisem pochodzenia. Bramka `Scripts/ccgs_licence_check.py --config Shipping` blokuje paczkę Shipping z zasobem o niedozwolonej licencji.

## Testy

- `python tools/test_ue_aaa_template.py` - kompletność katalogu (wtyczka i kryteria dla każdego wpisu), katalog syntetyczny (nowy gatunek, modyfikatory, preset), kryteria AC-C01..C14 sprawdzalne bez silnika, wejścia, HUD, nazwy testów, mapy, tabele efektów, przepis dźwięku i VFX dla każdego zdarzenia, weryfikacja hybryd, presety, przełącznik gatunku, tłumaczenia, higiena.
- `python tools/test_fx_import.py` - reguły importu na danych testowych.
- `python tools/test_ue_run.py` - polecenia runnera (klasa AaaSkeleton).
- W silniku: testy automatyczne `Genre.<id>.*` i `Mod.<id>.*`, `Scripts/ccgs_verify_content.py`, `launch --selftest`.

## Znane luki

- Efekty cząsteczkowe to proceduralny zamiennik w C++ (bez assetów Niagara); prawdziwe systemy Niagara przychodzą z importu.
- Samochód wyścigowy jest proceduralnym modelem glTF importowanym w `ccgs_aaa_setup.py`.
- Gatunki generowane mają tylko szkielet techniczny; testy projektowe wymienione w kryteriach są w README wtyczki jako otwarte.
- Gatunki spoza `effects-events.yaml` używają tylko zdarzeń bazowych, dopóki właściciel katalogu nie dopisze ich zdarzeń.
