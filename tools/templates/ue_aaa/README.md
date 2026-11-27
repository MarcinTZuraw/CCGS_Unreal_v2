# __N__

Gra na **szkielecie AAA z CCGS** (Unreal Engine __ENGINE__, C++, Windows 10/11, DirectX 12 / SM6, Lumen, Nanite,
Virtual Shadow Maps). Gatunki z katalogu CCGS (__GENRE_COUNT__) to osobne wtyczki Game Feature, modyfikatory (__MOD_COUNT__) też; który gatunek
jest domyślny, decyduje jedna wartość w konfiguracji. Rdzeń nie zna żadnego gatunku.

## Pierwsze uruchomienie (Windows 10/11)

| Krok | Plik | Co robi |
|---|---|---|
| 0 | `00_ustawienia_setup.bat` | znajduje silnik __ENGINE__, włącza Git LFS, tworzy pliki Visual Studio |
| 1 | `01_kompiluj_build.bat` | ustawia stan wtyczek gatunków według `DefaultGenre`, kompiluje edytor (Development); `01_kompiluj_build.bat Shipping` kompiluje grę |
| 2 | `07_przygotuj_tresc_content.bat` | bez okna tworzy treść: materiały fizyczne, dźwięki, tabele efektów, doświadczenia, GameFeatureData, samochód, mapy |
| 3 | `02_edytor_editor.bat` | otwiera edytor |
| 4 | `03_uruchom_run.bat [mapa]` | uruchamia grę bez edytora, np. `03_uruchom_run.bat /GenreRacing/Maps/L_GenreRacing_Test` |
| 5 | `05_testy_tests.bat` | testy automatyczne `__N__.*`, `Genre.*` i `Mod.*` bez okna |
| 6 | `06_lokalizacja_localization.bat` | teksty pl/en: zbiera, importuje `pl/Game.po`, kompiluje |
| 7 | `04_paczka_package.bat [Shipping]` | paczka Windows (pak + IoStore, prerekwizyty VC++) w `Paczki\` |
| - | `08_gatunek_genre.bat <id>` | zmienia domyślny gatunek (potem krok 1); bez argumentu pokazuje stan |

Silnik: skrypty czytają `ue_root.local.bat` (zapisany przez `ue_run new`, poza gitem), potem zmienne `UE_ROOT` /
`UE_ROOT___ENGINEU__`, potem wpis Epic Games Launcher w rejestrze.

Wymagania: Windows 10 lub 11 (64-bit), karta z DirectX 12 (Shader Model 6), Visual Studio 2022 z MSVC 14.38+ i
Windows SDK 10.0.19041+. Python: skrypty biorą Pythona z silnika (`Engine\Binaries\ThirdParty\Python3`).

## Gatunki

| genre_id | Wtyczka | Mapa testowa | Co działa od razu |
|---|---|---|---|
| `fps` | `GenreFps` | `/GenreFps/Maps/L_GenreFps_Test` | kamera FPP, hitscan, stała kadencja niezależna od klatek, magazynek i zapas, przeładowanie, celowanie, sprint, kucanie |
| `tpp_action` | `GenreTppAction` | `/GenreTppAction/Maps/L_GenreTppAction_Test` | kamera TPP z kolizją, kombinacja 3 ciosów, unik z klatkami nietykalności, blok, namierzanie |
| `rpg` | `GenreRpg` | `/GenreRpg/Maps/L_GenreRpg_Test` | statystyki i poziomy z tabeli, ekwipunek z tabeli przedmiotów, zadanie od NPC, zapis i odczyt |
| `strategy` | `GenreStrategy` | `/GenreStrategy/Maps/L_GenreStrategy_Test` | kamera RTS (WASD, krawędź, kółko, Q/E), zaznaczanie i ramka, rozkazy ruchu, zbieranie surowców, budowa na siatce |
| `racing` | `GenreRacing` | `/GenreRacing/Maps/L_GenreRacing_Test` | pojazd Chaos (4 koła, krzywa momentu), kamery pościgowa i zderzakowa, odliczanie, punkty kontrolne, okrążenia |
| `platformer` | `GenrePlatformer` | `/GenrePlatformer/Maps/L_GenrePlatformer_Test` | coyote time, bufor skoku, zmienna wysokość skoku, podwójny skok, zryw, punkty kontrolne, monety, strefy śmierci, sprężyny; widok z boku w konfiguracji |
| `survival_horror` | `GenreSurvivalHorror` | `/GenreSurvivalHorror/Maps/L_GenreSurvivalHorror_Test` | latarka z baterią, ekwipunek na sloty z craftingiem, przeciwnik ze wzrokiem i słuchem, pokój zapisu, kondycja (GAS) |
| `action_adventure` | `GenreActionAdventure` | `/GenreActionAdventure/Maps/L_GenreActionAdventure_Test` | wspinaczka i wejście na krawędź, kamera zależna od sytuacji, brama otwierana zdolnością (gameplay tag), dźwignia i drzwi, walka wręcz |

Esc wraca do menu głównego (`/Game/Maps/L_MainMenu`): przyciski wszystkich gatunków (domyślny oznaczony), zmiana
języka pl/en i wyjście.

### Zmiana domyślnego gatunku

Jedna wartość: `DefaultGenre` w `[/Script/__N__.__N__Settings]` (`Config/DefaultGame.ini`, w edytorze Ustawienia
projektu > Game). `08_gatunek_genre.bat rpg` zapisuje ją i ustawia `BuiltInInitialFeatureState` wtyczek: domyślna
`Active`, pozostałe `Registered`. `01_kompiluj_build.bat` i `ue_run build` robią to samo przy każdej kompilacji.
W trakcie gry doświadczenie mapy włącza swoje wtyczki niezależnie od tego ustawienia, więc każda mapa testowa działa.

## Jak to jest zbudowane

- Rdzeń `Source/__N__`: GameInstance (język, zapis), GameMode (doświadczenie -> wtyczki Game Feature -> pionek),
  GameState, PlayerState z GameplayAbilities (zdrowie, kondycja), PlayerController, bazowa postać, komponent cech
  gatunku (Enhanced Input i HUD budowane w kodzie), podsystem zapisu, podsystem efektów. Bez nazw gatunków.
- Gatunki: `Plugins/GameFeatures/Genre<X>` - kod i testy gatunku; `Genre<X>` (GameFeatureData) dodaje komponent cech
  gatunku do kontrolera gracza (`GameFeatureAction_AddComponents`).
- Doświadczenia: `/Genre<X>/Experiences/DA_Exp_<id>` (menu: `/Game/Experiences/DA_Exp_menu`) - wtyczki do
  włączenia, pionek, kursor, stan muzyki, podkłady otoczenia. Opcja URL `?Experience=<ścieżka>` nadpisuje mapę.

## Efekty (obraz + dźwięk razem)

Specyfikacja: `Scripts/effects-events.yaml` (64 zdarzenia, 18 powierzchni, klasy współbieżności, tłumienia, szyny,
ducking, reguły hybryd). Z niej powstają `/Game/FX/DT_FxEvents` i `/Game/FX/DT_FxSlots`. Gniazdo `<zdarzenie>[.<powierzchnia>][@<gatunek>]`
wskazuje Niagarę albo własny wybuch cząstek (`FxBurst`) i dźwięk. Dla zestawu aktywnych gatunków: gatunek główny,
potem kolejność z specyfikacji; warianty `@gatunek` dla zdarzeń z nadpisaniem, muzyka tylko z gatunku głównego,
brak powierzchni -> `default`. Limity: 64 głosy, 24 jednoczesne wybuchy uderzeń. Log: `CCGS_FX ...`.
Sprawdzenie w grze: uruchom z `-CcgsSelfTest` - każde zdarzenie gatunku odpala się raz, log `CCGS_SELFTEST PASS`.

Zasoby z zewnątrz: tylko przez
`python <CCGS>/tools/ue_run.py fx-import --manifest <effects-asset-manifest.csv> --uproject __N__.uproject`
(kopiuje, nigdy nie przenosi; zapisuje `Provenance/fx_provenance.csv` i `Scripts/fx_overrides.json`; wiersze
`do_oceny` bez jawnego przypisania pomija i wypisuje w raporcie), potem ponownie krok 2. Szczegóły w `Provenance/README.md`.
