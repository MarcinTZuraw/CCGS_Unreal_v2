# CCGS: część techniczna (audyt 2026-11-27)

Zakres: łańcuch techniczny od pomysłu do spakowanej gry na UE 5.7.4 i 5.8.4, czyli runner `tools/ue_run.py`, testy bezokienkowe, połączenie z edytorem (MCP na 5.8.4, Python na 5.7.4, UnrealClaude, Blender), poprawki testów i higiena repozytorium. Część projektowa jest w `RAPORT.md` w tym folderze.

Oznaczenia ścieżek: `<REPO>` to katalog zestawu CCGS, `<SCRATCH>` to folder roboczy na projekty testowe (ustawiany zmienną `CCGS_SCRATCH_ROOT`), a `<UE_5_7>` i `<UE_5_8>` to katalogi instalacji silnika. Gałąź: `ccgs-aaa-ue574-20261107`. Commity części technicznej: `dbc1ffb`..`15e3841` (nic nie wypchnięto).

## 1. Etapy łańcucha

Projekty testowe: `<SCRATCH>/ccgs_e2e_20261127/CcgsE2E57.uproject` (5.7.4) i `<SCRATCH>/ccgs_e2e58_20261127/CcgsE2E58.uproject` (5.8.4). Oba utworzone poleceniem `ue_run new`. Każdy etap uruchomiono 2026-11-27 rano (Europe/London), a wynik JSON jest obok projektu w plikach `_57_<etap>.json` i `_58_<etap>.json`.

| Etap | Status | Dowód (polecenie + ścieżka) | Bloker | Propozycja | Wymaga właściciela |
|---|---|---|---|---|---|
| Nowy projekt (`new`) | działa | `python tools/ue_run.py new --name CcgsE2E57 --dir <SCRATCH>/ccgs_e2e_20261127 --engine 5.7` i to samo z `5.8`: PASS. Powstają `.uproject`, moduł, Target.cs (V6/Unreal5_7 albo V7/Unreal5_8), aktor C++, test `<Name>.Score.AddTo`, `Config/*.ini` z `L_Start` i `Scripts/ccgs_make_start_level.py` | brak | brak | nie |
| Kompilacja (`build`) | działa | `ue_run build --uproject <...>.uproject`: PASS na 5.7.4 i 5.8.4 (`_57_build.json`, `_58_build.json`) | 5.8 przy pinie zestawu 5.7 dawało ENV_BLOCKED; naprawione w `15e3841` (EngineAssociation projektu ma pierwszeństwo przed `project.yaml`) | brak | nie |
| Blueprint z C++ i mapa startowa (`python`) | działa | `ue_run python --uproject <...> --script Scripts/ccgs_make_start_level.py`: PASS na obu. `Saved/CCGS/start_level_result.json`: `BP_<Name>ScoreActor` skompilowany, `/Game/Maps/L_Start`, `errors: []` | brak | brak | nie |
| Test automatyczny (`test`) | działa | `ue_run test --uproject <...> --filter <Name>.`: PASS, 1/1 na obu (`_57_test.json`, `_58_test.json`) | brak | brak | nie |
| Paczka (`package`) | działa | `ue_run package --uproject <...> --out <archiwum>`: PASS, "BuildCookRun succeeded" na obu (`Saved/CCGS/5.x.4-package-*/uat.log`) | ostrzeżenia o zdublowanych wtyczkach silnika (E1, punkt 4) | przenieść duplikaty poza `Engine/Plugins` | tak |
| Uruchomienie paczki (`launch`) | działa | `ue_run launch --archive <archiwum> --seconds 120`: PASS na obu. Log `CCGS-launch.log` w archiwum: `Load map complete /Game/Maps/L_Start`, 0 linii `Error:`, exit 0. Flagi: `-log -RenderOffScreen -muteaudio -unattended -abslog=...` | brak | brak | nie |
| Zrzut ekranu (`shot`) | działa | `ue_run shot --uproject <...> --map /Game/Maps/L_Start`: PASS, `Saved/Screenshots/WindowsEditor/HighresScreenshot00000.png` na obu. Obraz 5.7.4 obejrzany: oświetlona podłoga, nie czarny kadr | brak | brak | nie |
| MCP edytora 5.8.4 (`mcp`) | działa | `ue_run mcp --port 8123` podaje wpis `http://127.0.0.1:8123/mcp` i flagi edytora. Edytor 5.8.4 z wtyczkami ModelContextProtocol i AllToolsets oraz `-ModelContextProtocolStartServer -ModelContextProtocolPort=8123 -RenderOffScreen -muteaudio` odpowiedział: `initialize` 200 z sesją, `tools/list` zwraca `list_toolsets`, `describe_toolset`, `call_tool`, a `tools/call list_toolsets` 200 (`_58_mcp_tools_list.json`, `_58_mcp_list_toolsets.json`) | wtyczki są Experimental i domyślnie wyłączone | włączać per projekt, port w `project.local.yaml` (`mcp_port_5_8`) | nie |
| Most edytora 5.7.4 | działa | 5.7.4 nie ma wbudowanego MCP; praca w edytorze idzie przez `ue_run python --script` (etap wyżej, PASS) | brak | brak | nie |
| UnrealClaude | częściowo | `Plugins/UnrealClaude` (MIT, zagnieżdżone repo) jest nieśledzone; wpis `unrealclaude` w `.mcp.json`; testy `tools/test_unrealclaude.py` 14/15 (pada tylko na haszu PROJECT_TRUTH) | opcjonalny, nie śledzony w git | zostawić opcjonalny; śledzić tylko z NOTICE i przypiętym commitem | tak |
| Blender MCP | częściowo | `third_party/blender_mcp` (GPL-3.0-or-later) jest nieśledzone; pin w `tools/install_blender_mcp.py`; testy Blendera przechodzą na Windows po poprawce kodowania | GPL-3.0 nie trafia do repo | zostaje opcjonalny i nieśledzony | nie |
| Testy bezokienkowe (`run_tests.py`) | działa | zawsze `-RenderOffScreen -muteaudio`, nigdy `-nullrhi`. RulesError daje FAIL "UBT RulesError: ..." z nazwami duplikatów, ENV_BLOCKED tylko przy błędzie Windows SDK w `build.log`. `tools/test_ue_headless_tests.py` 25/25 | brak | brak | nie |
| Pełny zestaw testów | częściowo | 49 plików, każdy osobno `python -m pytest -q <plik>`: przed 19 nieudanych, po 896 zaliczonych / 5 nieudanych / 43 pominięte. Logi: `<SCRATCH>/ccgs_gra_probna_20261127/desktop_after/` | 5 pozostałych to decyzje właściciela (punkt 6) | punkt 6 | tak |

## 2. Co zmieniono (commity)

| Commit | Zakres |
|---|---|
| `dbc1ffb` | `tools/ue_run.py` i testy: new/build/python/test/package/launch/shot/mcp. Wąskie reguły allow dla `ue_run`, `ue_engine_path` i `run_tests`. W `.mcp.json` wpis `unreal-mcp` = `http://127.0.0.1:${CCGS_UE_MCP_PORT:-8000}/mcp`. `docs/UNREAL-MCP-58.md` |
| `d5cc710` | ue-headless-tests: werdykty RulesError i SDK, flagi renderowania, fixture z prawdziwym logiem |
| `15d9133` | `step.py --verify` bez powłoki (argv, shell=False, 127 gdy program nie wystartował) plus testy |
| `231b049` | 8 paczek W7 (ue-game-bootstrap, ue-gameplay-core, ue-character-locomotion, ue-npc-sector-ai, ue-world-build, ue-vfx-audio-loop, ue-content-ingest, ue-cpp-memory-perf), katalog, routing agentów, wspólna specyfikacja. Polskie frazy w indeksie skilli (W4). Liczniki 548 na 556. README "Nowa gra w 6 krokach" (W5) |
| `4b2305a` | Notka o runnerze w 77 skillach. ue-build-package wskazuje `ue_run`. Pozytywne użycia `-nullrhi` zamienione na `-RenderOffScreen -muteaudio`. W1, B2 (scaffold przez `ue_run new`), B3 |
| `1bc8c61` | D1: devops-engineer jest właścicielem `tools/ue_run.py` zamiast nieistniejącego `tools/ci/`; bramka pre-push używa `tools/perf_csv_check.py` |
| `083470d` | Poprawki testów bez osłabiania asercji: provenance na systemie plików bez rozróżniania wielkości liter, kodowanie UTF-8 i wrapper `.cmd` w testach Blendera, repo_integrity (pomija vendorowane `Plugins/` i `third_party/`, ścieżki runtime, placeholdery NNNN) |
| `81272bd` | Placeholdery zamiast ścieżek osobistych w planie AAA, briefach 1-5 i README fixtures. `ue_cmd_common` bierze folder roboczy z `CCGS_SCRATCH_ROOT` |
| `15e3841` | Poprawka po przebiegu 5.8.4: EngineAssociation projektu ma pierwszeństwo przed pinem zestawu, plus test regresji. `--dir` w ue-game-bootstrap to folder projektu |

Liczby po zmianach: 556 skilli (110 komend slash, 446 skilli wiedzy), 40 agentów. Prompty bez zmian (stan bazowy 206 według `RAPORT.md`).

## 3. Zmiany z migawki 920 zmian (gałąź `ccgs-desktop-niezacommitowane-20261127`, e8e6558)

| Zmiana | Decyzja | Powód |
|---|---|---|
| `step.py` `split_verify_command` (`--verify` bez powłoki) | przyjęta | usuwa wykonanie przez powłokę; dodane testy |
| 8 paczek W7 (stage packs) | przyjęte po adaptacji | `user-invocable: false`, zawężone allowed-tools, `ue_run` i most MCP, zgoda przez `ask.py` dla `engine_plugins`; usunięte odwołania do pustych skilli objętych pytaniem właściciela o treści własne |
| Masowa zamiana godot na unreal | odrzucona | psuła poprawne odwołania historyczne ("parity with the Godot edition") |
| Usunięcie `_wylaczone_agenci` | odrzucone | zasada: niczego nie usuwamy |
| Skille z treściami własnymi właściciela (prefiks objęty pytaniem w punkcie 6) | odrzucone | pytanie czeka na właściciela |
| Usunięcia agentów | odrzucone | 40 agentów zostaje |
| `route_task` | odrzucone | poza zakresem, brak testów |

Puste foldery skilli (25, bez plików; wcześniej szacowano 33) przeniesiono do `<SCRATCH>/ccgs_puste_foldery_skilli_20261127/` z `PRZENIESIONE.csv` i `NOTATKA.txt`: 21 `ue-plugin-family-*`, 3 foldery skilli z treściami własnymi właściciela i `fl-studio-music-pipeline` (pełna lista w `PRZENIESIONE.csv`). Dwa z nich miały tylko pusty podfolder `references`.

## 4. Wtyczki silnika (E1, E2, przeniesienia na 5.7.4)

- **Duplikaty klas ModuleRules na 5.7.4.** Wtyczki AIToolKit, EmergenceCore, TSBC_Plugin_Runtime i TSIF_Plugin_Runtime przeniesiono do `<SCRATCH>/port_wtyczek_20261116/wylaczone_duplikaty_57/` (lista w `PRZENIESIONE.csv`). Bez tego UBT kończył się RulesError.
- **Wtyczki wywracające edytor 5.7.4.** 7 wtyczek przeniesiono do `<SCRATCH>/port_wtyczek_20261116/wylaczone_crash_57/`, każdą z przyczyną z callstacku w `PRZENIESIONE.csv`. W `INSTALLED.csv` mają status ODINSTALOWANO:

  | Wtyczka (folder) | Pliki |
  |---|---|
  | DeltacastMedia | 161 |
  | LiveLinkAugmenta | 80 |
  | MetasoundBranches | 85 |
  | DiscordBridge | 302 |
  | CapyAiSdk | 31 |
  | SavJsonConverter (ConvertTools) | 53 |
  | ModbusRTU | 23 |

  Weryfikacja końcowa: 112 pozostałych przeniesionych wtyczek włączonych w jednym projekcie, edytor startuje i kończy pracę z exit 0. Zostaje niekrytyczny ensure CAIS (GameplayTagsManager.cpp:2229). Skutek uboczny: skill `plugin-converttools-sav-json-inspection` nie ma na 5.7.4 swojej wtyczki.
- **E1: ostrzeżenia paczki o zdublowanych wtyczkach.**
  - 5.7.4: MossPlugin, PlantingSystem, RestartEditor i ScreenFade (kopie w `Engine/Plugins/Marketplace` i `Engine/Plugins/_MarketplaceQuarantine_20260805`).
  - 5.8.4: BlenderEditorControlsPlugin, ScreenFade i NiagaraUIRenderer (kopia Marketplace obok `Engine/Plugins/FX`).
  - Wyłącznie udokumentowane; paczki przechodzą. Wymaga decyzji właściciela.
- **E2: linie "Condition failed".** Pochodzą z samego silnika: pojawiają się na pustym projekcie z wyłączonym Fab (6 linii na 5.7, 15 na 5.8; `<SCRATCH>/port_wtyczek_20261116/test_57_po_duplikatach/e2_pusty` i `e2_bez_fab`). Nie stoi za nimi żadna wtyczka, więc żadnej nie przeniesiono. W logach uruchomienia spakowanych gier z tego audytu jest 0 takich linii.

## 5. Incydent: zabłąkane foldery 161/, 302/, 80/, 85/ w drzewie zestawu

- **Co się stało.** 2026-11-27 o 07:32 w katalogu głównym `<REPO>` pojawiły się nieśledzone foldery `161`, `302`, `80` i `85`.
- **Przyczyna.** Błąd w skrypcie PowerShell przenoszącym wtyczki 5.7: zmienne `$d` (liczba plików) i `$D` (folder docelowy) to w PowerShell ta sama zmienna, bo wielkość liter nie ma znaczenia. Po pierwszej wtyczce cel zamienił się w liczbę, więc robocopy przenosił kolejne wtyczki do folderów względnych w bieżącym katalogu.
- **Zawartość:**

  | Folder | Wtyczka | Pliki |
  |---|---|---|
  | `161/` | LiveLinkAugmenta | 80 |
  | `80/` | MetasoundBranches | 85 |
  | `85/` | DiscordBridge | 302 |
  | `302/` | CapyAiSdk | 31 |

  Ten sam błąd umieścił ModbusRTU (23 pliki) w `test_57_po_duplikatach/c_exit/ModbusRTU`, czyli poza `Plugins/`, więc edytor jej nie ładował.
- **Naprawa (nic nie usunięto).** Wszystkie pięć wtyczek przeniesiono `robocopy /MOVE` do `<SCRATCH>/port_wtyczek_20261116/wylaczone_crash_57/`. Puste foldery `161`, `302`, `80` i `85` przeniesiono do `<SCRATCH>/port_wtyczek_20261116/zablakane_foldery_desktop_20261127/` razem z `NOTATKA.txt` i plikiem `c_exit_PRZENIESIONE_bledny_zapis.csv`.
- **Kompletność sprawdzona 2026-11-27 rano.** `wylaczone_crash_57` zawiera 7 wtyczek, a liczby plików zgadzają się z `PRZENIESIONE.csv`. Każda ma swój `.uplugin` (ConvertTools zawiera wtyczkę SavJsonConverter). Cztery zabłąkane foldery mają po 0 elementów. W `<REPO>` nie ma już `161/`, `302/`, `80/` ani `85/`; `git status` pokazuje tylko znane nieśledzone `Plugins/`, `third_party/`, `production/memory/notes/` i `production/questions/`.

## 6. Decyzje właściciela (dokładne polecenia)

| Sprawa | Polecenie / działanie | Wymaga właściciela |
|---|---|---|
| Hasz PROJECT_TRUTH (3 testy: governance x2, unrealclaude x1) | po przeczytaniu `PROJECT_TRUTH.md`: `python tools/team.py truth approve --by <właściciel>`. Agenci tego nie zatwierdzają | tak |
| Autorzy w historii git (test_history_authors_stay_impersonal) | bez przepisywania historii (Donchitos zostaje). Albo akceptacja wyjątku w teście, albo nowa tożsamość dla przyszłych commitów: `git config user.name "<studio>"` i `git config user.email "<studio-mail>"` | tak |
| Pytanie o treści własne właściciela (53 trafienia nazwy projektu w `Hygiene.test_no_personal_paths_projects_or_drives`) | decyzja, czy te treści zostają w produkcie (wtedy wpisać pliki do wyjątków testu), czy idą do osobnego katalogu | tak |
| Folder roboczy dla narzędzi walidacji | jednorazowo `setx CCGS_SCRATCH_ROOT <SCRATCH>` (domyślnie neutralne `C:\_SCRATCH_AI`) | tak |
| Windows SDK | zostawić pin 19041 w `%APPDATA%\Unreal Engine\UnrealBuildTool\BuildConfiguration.xml` (oba silniki budują) albo naprawić niekompletne SDK 10.0.26100 przez Instalator Visual Studio (Modyfikuj, Windows 11 SDK 10.0.26100) | tak |
| Duplikaty wtyczek (E1) | przenieść jedną z kopii poza `Engine/Plugins`, np. do folderu w `<SCRATCH>`: na 5.7.4 MossPlugin, PlantingSystem, RestartEditor i ScreenFade; na 5.8.4 BlenderEditorControlsPlugin, ScreenFade i NiagaraUIRenderer | tak |
| Wtyczka Blendera w `<UE_5_8>` | bez zmian, decyzja właściciela | tak |
| UnrealClaude w repo | śledzić tylko z `THIRD_PARTY_NOTICES` i przypiętym commitem (MIT); obecnie opcjonalny i nieśledzony | tak |
| Wypchnięcie commitów | `git push origin ccgs-aaa-ue574-20261107` dopiero po przeglądzie | tak |
