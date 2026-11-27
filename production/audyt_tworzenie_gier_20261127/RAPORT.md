# CCGS jako system tworzący gry: braki i poprawki (audyt 2026-11-27)

Zakres tej części: strona projektowa (od pomysłu przez GDD do backlogu, przekazania między agentami, spójność hierarchy.json i catalog.yaml, stan między sesjami, onboarding, komendy, agenci właściciele skilli Grok Bota) oraz test dymny łańcucha UE 5.7.4. Część techniczna (5.7.4 po poprawkach, 5.8.4, połączenie z edytorem) jest w pliku części technicznej w tym folderze (CZESC_*_TECHNICZNA.md), jeśli już powstał.

Drzewo: `ccgs-aaa-ue574-20261107`, baza `92a46fb` (548 skilli, 40 agentów, 206 promptów).

## 1. Etapy: kto jest właścicielem, co je pokrywa, czy da się je wykonać

| Etap | Właściciel | Pokrycie | Wykonywalne | Test dymny 5.7.4 |
|---|---|---|---|---|
| Pomysł → koncept | creative-director, game-designer | `/start`, `/brainstorm`, genre-* (9) | T (dokumenty) | nie dotyczy |
| GDD / systemy | game-designer, systems-designer | `/map-systems`, `/design-system`, `/quick-design`, `/review-all-gdds` | T (szablony) | nie dotyczy |
| Backlog / zadania | producer | `/create-epics`, `/create-stories`, `/sprint-plan`, `tools/team.py task` | T | `team.py validate` = 0 błędów |
| Bootstrap projektu UE | technical-director, unreal-specialist | `/setup-engine` (krok 7.5 tylko Godot) | N (B2, technika) | projekt założony ręcznie; `ue_engine_path.py` = CONSISTENT |
| C++ + UBT | gameplay-/engine-programmer | `ue-cpp-*`, `ue-build-package` | T (Build.bat prozą, runner) | PASS 2026-11-27 po B1 (Build.bat SmokeGameEditor, kod 0; `logs/10_build_editor_go.log`); wcześniej FAIL (W1, B1) |
| Blueprinty | ue-blueprint-specialist | `ue-bp-*`, `ue-editor-bridge-574` | częściowo (Python, brak gotowego skryptu: S1) | PASS: `BP_SmokeActor` z klasy C++ utworzony i skompilowany przez `-ExecutePythonScript` (`logs/20_editor_python_bp_map.log`) |
| Import zasobów | technical-artist, tools-programmer | `ue-import-interchange`, `tools/ue_fixture_import.py` | T | nie testowano w tym przebiegu |
| Poziom / świat | level-designer, world-builder | `ue-world-*`, `ue-pcg-*` | częściowo (Python) | PASS: mapa `/Game/Maps/SmokeMap` z BP, PlayerStart i światłem zapisana tym samym skryptem |
| UI / audio / AI | ue-umg-specialist; audio-director; ai-programmer | `ue-umg-*`, `ue-audio-*`, `ue-behavior-trees`, `ue-cpp-state-trees` | prozą | nie testowano w tym przebiegu |
| Testy automatyczne | qa-lead | `ue-automation-tests`, `ue-headless-tests` | T | PASS 1/1 `Project.Smoke.AddScore` przez `run_tests.py` (z `--no-build` i z własnym buildem runnera); diagnoza SDK nadal błędna przy nieudanym buildzie (W2) |
| Build / package | devops-engineer, release-manager | `ue-build-*` (12) | prozą (RunUAT) | PASS: BuildCookRun Win64 Development, BUILD SUCCESSFUL, 0 błędów, 4 ostrzeżenia środowiska (E1); gra z paczki wczytała `SmokeMap`, 0 linii `Error:` |
| QA / wydanie | qa-lead, release-manager, producer | `/qa-plan`, `/release-checklist`, `/team-release` | T | specjalista Unreal dodany (W3) |
| „Zobacz grę” (Visual/UI) | qa-tester | `.claude/docs/run-and-observe.md` | N dla Unreal (B3, technika) | nie dotyczy |

5.8.4: przejście od początku do końca zakończone wynikiem PASS (według części technicznej).

Co działa (sprawdzone skryptem statycznym): 40 agentów i 548 skilli nie mają osieroconych właścicieli, każdy agent ma co najmniej jeden skill, a `hierarchy.json` i `catalog.yaml` nie mają błędnych odwołań. Wszystkie 42 komendy z `workflow-catalog.yaml` i wszystkie 18 hooków istnieją. Bramki `step.py`, `gate_precheck.py` i `team.py validate` przechodzą. 191 skilli z paczek Grok Bota jest w drzewie, a ich 35 agentów właścicieli istnieje, każdy z kartą roli, przełożonym, recenzentem i polem „Hands to”.

## 2. Braki i stan poprawek

### BLOKUJĄCE

- **B1. Środowisko 5.7.4: zdublowane moduły wtyczek dawały RulesError w każdym projekcie C++.** POPRAWIONE w części technicznej: przeniesiono 4 wtyczki (AIToolKit, EmergenceCore, TSBC_Plugin_Runtime, TSIF_Plugin_Runtime) i pusty projekt C++ buduje się teraz na 5.7.4. Dowód sprzed poprawki: `<SCRATCH>\ccgs_test_gry_20261127\logs\01_build_editor_proba2.log`.
- **B2. CCGS nie zakłada projektu Unreal** (krok 7.5 w `setup-engine` obsługuje tylko Godota). Technika: w toku w części technicznej.
- **B3. W `run-and-observe.md` nie ma wiersza Unreal**, więc historie wizualne i UI nie mogą się zamknąć. Technika: w toku w części technicznej.
- **B4. Narracja była przyspawana do kanonu P.P.** POPRAWIONE (ten commit):
  - writer, narrative-director, world-builder, creative-director, technical-director i security-engineer dostały przed regułą kanonu akapit „Canon scope (P.P. vs a new game)”. Reguła działa tylko wtedy, gdy plik kanonu P.P. istnieje w `design/narrative/`. W innej grze kanonem jest `design/narrative/canon.md`, a reguła „bez źródła nie ma zdania” obowiązuje wobec niego. Zapisy chroniące P.P. zostały bez zmian.
  - Skill straży lore P.P. (`.claude/skills/*-lore-guard`): dodany krok 0 (zakres tylko P.P.), opis zawężony do projektu P.P., skrypt guard.py bez zmian.
  - Nowy szablon kanonu dla nowej gry: `.claude/docs/templates/narrative-canon.md`.
  - Na końcu pliku kanonu P.P. dodany znacznik `kit: exclude` (komentarz HTML). Treść kanonu nie została zmieniona; plik po prostu nie trafia do szablonu wydania.
- **B5. Toolchain blokował agentów od zasobów.** POPRAWIONE częściowo (ten commit). Przez `tools/toolchain.py assign` podpięto tylko programy, których plik wykonywalny sprawdziłem na tym PC:

  | Kategoria | Program | Licencja | Agenci |
  |---|---|---|---|
  | texturing, ui-art | Krita 5.3.4 | free | art-director, technical-artist / ux-designer, ue-umg-specialist |
  | animation | Cascadeur 2026.2.3 | unknown (plan nieznany) | technical-artist, art-director |
  | audio, music | FL Studio 2026 | unknown (edycja nieznana) | sound-designer, audio-director |
  | video | OBS Studio | free | community-manager, art-director |
  | version-control | Git 2.56.0 | free | devops-engineer, release-manager |
  | other | ComfyUI (lokalny folder) | free | technical-artist, sound-designer, art-director |

  modeling i concept-art (Blender 5.2) zostały bez zmian. **vfx zostaje NIEPODPIĘTE**, bo na PC nie ma programu VFX poza edytorem (nie wymyślano). Ścieżki zapisano bez liter dysków (`%ProgramFiles%\...`). **Żadna kategoria nie jest jeszcze `ready`**: logowanie i potwierdzenie (`python tools/toolchain.py login-confirm --id <kategoria>` albo `/toolchain-setup`) należą do producenta lub właściciela. Do tego czasu agenci od zasobów nadal dostają kod 3. Test `test_shipped_registry_is_the_template_plus_blender` dopuszcza teraz kategorie ze statusem `assigned`, bez potwierdzonego logowania i ze ścieżką bez litery dysku.

### WAŻNE

- **W1.** Wzorzec Target.cs w `ue-cpp-module-build-system` działa tylko na 5.8 (`CS0117 V7 / Unreal5_8` na 5.7.4). Technika.
- **W2.** `run_tests.py` przypisuje RulesError brakowi Windows SDK, stosuje wymóg SDK 22621 także do 5.7 i nie dodaje `-muteaudio`. Technika.
- **W3.** `team-release` i `team-polish` miały specjalistę silnika tylko dla Godota. POPRAWIONE (ten commit): dodani `unreal-specialist` (zgodność wersji silnika, log BuildCookRun, `ue-build-package-validate`, w polish profilowanie przez `ue-insights-headless-capture` i `ue-perf-regression-compare`) oraz `ue-replication-specialist`.
- **W4.** Routing skilli nie rozumie poleceń po polsku. Technika.
- **W5.** Onboarding z README (klon upstreamu, przykład z Godotem, brak `project.local.yaml`). Technika i dokumentacja.
- **W6.** Szablon dziedziczył luki samego CCGS. POPRAWIONE (ten commit):
  - GAP-002…006 (open, dotyczą integracji CCGS) mają `kit: exclude`, a `tools/build_release.py` pomija pliki .md ze znacznikiem `kit: exclude`.
  - GAP-001 (zamknięta decyzja o wersji silnika, z linkiem w PROJECT_TRUTH; wymaga jej `test_governance`) zostaje w szablonie.
  - `tools/team-init.py` już wcześniej kopiował do nowego projektu tylko `production/gaps/_TEMPLATE.md`.
  - Nowy test `test_kit_exclude_files_not_in_template` w `tools/test_release.py`.
  - Zostaje do decyzji: `PROJECT_TRUTH.md` w szablonie nadal opisuje stan P.P. (skrót należy do właściciela).
- **W7.** 6 pakietów etapów z gałęzi zaparkowanej: przywraca je część techniczna (zgoda udzielona).

### DROBNE

- **D1.** Odwołania do nieistniejącego `tools/ci/`. Technika.
- **D2.** `/accessibility-review` w `ue-audio-subtitles` zamienione na `/ux-review`. POPRAWIONE (ten commit). Druga pozycja (`/design-systems` w UPGRADING.md) okazała się fałszywym alarmem: to opis historycznej zmiany nazwy na `/map-systems`, więc zostaje bez zmian.
- **D3.** Nierówne obciążenie właścicieli (gameplay-programmer 169 skilli, wugiel 1). Do rozważenia przy następnym porządku katalogu.
- **D4.** Uprawnienia do budowania UE. Technika, w toku.
- **D5.** Na Pulpicie są 33 puste foldery skilli (pozostałość po zaparkowanych zmianach, bez plików). Nie ruszano ich. To one powodują 3 nieudane testy w `tools/test_repo_integrity.py` (Frontmatter::test_skills, Catalog::test_catalog_matches_disk, Catalog::test_counters_in_framework_docs), bo test liczy 581 folderów zamiast 548 skilli.

## 3. Do wprowadzenia w części technicznej (łańcuch 5.7.4)

| # | Plik / miejsce | Zmiana | Test |
|---|---|---|---|
| B2 | `.claude/skills/setup-engine/references/7.5-scaffold.md`, `.claude/docs/workflow-catalog.yaml` | sekcja Unreal (`.uproject`, `Source/<Name>`, Target.cs zależnie od wersji: 5.7 V6/Unreal5_7, 5.8 V7/Unreal5_8, `Config/DefaultEngine.ini`, `project.local.yaml`), artefakt `*.uproject` | nowy test scaffoldu + Build.bat z kodem 0 |
| B3 | `.claude/docs/run-and-observe.md` | wiersz i sekcja Unreal: zrzut ekranu headless (`-game -RenderOffScreen -muteaudio`, HighResShot), kopia do `production/qa/evidence/` | PNG z mapy testowej |
| W1 | `.claude/skills/ue-cpp-module-build-system/SKILL.md`, `tools/ue_api_anchor_check.py` | wariant Target.cs dla 5.7, kontrola elementów enumów | Build.bat 5.7 i 5.8 |
| W2 | `.claude/skills/ue-headless-tests/scripts/run_tests.py` | rozpoznawanie RulesError, SDK zależnie od wersji, `-muteaudio` | fikstura z RulesError w `tools/test_ue_headless_tests.py` |
| W4 | `tools/skill_index_build.py` + przebudowa catalog | polskie słowa kluczowe dla około 40 skilli przepływu | 6 polskich zapytań z trafieniem |
| W5 | `README_UNREAL_EDITION.md`, `README.md` | „Nowa gra w 6 krokach” | `tools/test_repo_integrity.py` |
| D1 | `.claude/agents/devops-engineer.md`, `.claude/docs/hooks-reference/pre-push-test-gate.md` | odwołanie do `tools/ci/` | `tools/test_repo_integrity.py` |

Gotowy wzorzec plików projektu i test: `<SCRATCH>\ccgs_test_gry_20261127\SmokeGame` (aktor `ASmokeActor`, test `Project.Smoke.AddScore`, `GameDefaultMap=/Game/Maps/SmokeMap`).

## 4. Test dymny 5.7.4: wynik (ponowienie 2026-11-27, 07:39–07:52 UTC)

Środowisko: 5.7.4, wtyczki silnika po porządku w części technicznej (11 przeniesionych: 4 duplikaty i 7 wywracających edytor; pozostałe 112 się ładują). Projekt gry: `<SCRATCH>\ccgs_test_gry_20261127\SmokeGame`. `tools/ue_run.py` nie było jeszcze w drzewie, więc każdy krok szedł ścieżką opisaną w skillach (`ue-build-package`, `ue-headless-tests`, `-ExecutePythonScript` według skilli `ue-*-python-*`). Flagi: `-RenderOffScreen -muteaudio`, bez `-nullrhi` i `-nosound` (wyjątek: runner sam nie dodaje `-muteaudio`, W2). Logi w `<SCRATCH>\ccgs_test_gry_20261127\logs`.

| Krok | Wynik | Dowód |
|---|---|---|
| Założenie projektu | brak narzędzia w CCGS (B2; folder `ue-game-bootstrap` pusty, W7); projekt zrobiony ręcznie według wzorca; `ue_engine_path.py` = CONSISTENT | `00_ue_engine_path.txt` |
| Kompilacja C++ (Build.bat SmokeGameEditor Win64 Development) | **PASS**, kod 0, 224 s, próba 1 | `10_build_editor_go.log` |
| Blueprint + mapa (edytor, `-ExecutePythonScript`) | **PASS**, próba 1: `BP_SmokeActor` (rodzic `ASmokeActor`) skompilowany i zapisany, mapa `SmokeMap` zapisana, kod 0. Skrypt trzeba było napisać od zera (S1). Przy starcie edytora 6 linii `LogAutomationTest: Error: Condition failed` przed wczytaniem projektu (E2) | `20_editor_python_bp_map.log`, `SmokeGame/Saved/Smoke/bp_map_result.json` |
| Test automatyczny (`run_tests.py --engine 5.7 --mode automation --filter Project.Smoke`) | **PASS** 1/1, próba 1 z `--no-build`; kontrolnie także z buildem runnera: PASS 1/1 | `30_run_tests_automation_go.log`, `31_run_tests_with_build.log` |
| Paczka (RunUAT BuildCookRun Win64 Development, `-pak -iostore -archive -map=/Game/Maps/SmokeMap`) | **PASS**, BUILD SUCCESSFUL, kod 0, 0 błędów, 4 ostrzeżenia o zdublowanych wtyczkach Marketplace (E1), 4 min 37 s | `40_package_win64_dev.log` |
| Uruchomienie gry z paczki (`-log -RenderOffScreen -muteaudio`, 45 s, potem zamknięcie) | **PASS**: `LoadMap /Game/Maps/SmokeMap` zakończone, 0 linii `Error:`; brak narzędzia CCGS do tego kroku (S2) | `50_packaged_run.log` |

Braki ujawnione w tym przebiegu:

- **W2 (potwierdzone, technika).** `run_tests.py`, `one_engine()`: warunek `SDK_BLOCK_RE.search(btext) or (sdk and not sdk.get("meets_required"))` zwraca ENV_BLOCKED „Windows SDK” przy każdym nieudanym buildzie, bo na tym PC `meets_required` jest False (wymagany 10.0.22621.0, kompletny 10.0.19041.0, niekompletny 10.0.26100.0), a build 5.7.4 mimo to przechodzi. Poprawka: ENV_BLOCKED tylko przy trafieniu `SDK_BLOCK_RE`; dane SDK dołączać jako kontekst; RulesError dawać jako FAIL z powodem „UBT RulesError”. `automation_cmd()` dodaje `-muteaudio`. Test: fikstura logu z RulesError i z błędem SDK w `tools/test_ue_headless_tests.py`.
- **S1 (technika, z W7).** Brak gotowego skryptu „Blueprint z klasy C++ + mapa startowa” w CCGS. Wzorzec działający na 5.7.4: `SmokeGame/Scripts/smoke_bp_map.py` (BlueprintFactory z `parent_class`, `BlueprintEditorLibrary.compile_blueprint`, `LevelEditorSubsystem.new_level` / `save_current_level`, `EditorActorSubsystem.spawn_actor_from_class`, na końcu `SystemLibrary.quit_editor`). Proponowane miejsce: pakiet `ue-game-bootstrap` (W7) albo etap `editor-python` w `tools/ue_run.py`.
- **S2 (technika).** `ue-build-package` wymaga dowodu „gra z paczki doszła do pierwszej mapy bez `Error:`”, ale nie podaje komendy ani narzędzia. Poprawka: etap `run` w `tools/ue_run.py` (exe z `-log -RenderOffScreen -muteaudio -abslog=<log>`, limit czasu, zamknięcie procesu, sprawdzenie `LoadMap ... complete` i braku `Error:`) oraz jedna linia komendy w skillu.
- **E1 (środowisko, technika).** Zdublowane wtyczki Marketplace w silniku 5.7: MossPlugin, PlantingSystem, RestartEditor, ScreenFade (kopie w `Engine/Plugins/Marketplace` i `_MarketplaceQuarantine_20260805`). Nie blokują, tylko ostrzeżenia przy cookowaniu.
- **E2 (silnik/środowisko, technika).** 6 linii `LogAutomationTest: Error: Condition failed` przy starcie edytora, zaraz po wczytaniu wtyczek (FabLauncher), przed projektem. Nie wpływa na wyniki; do sprawdzenia, która wtyczka silnika je wypisuje.

## 5. Znane 22 nieudane testy (nie badano ponownie)

Osobiste ścieżki, litery dysków i nazwy projektów w plikach; autor upstreamu w historii; skrót PROJECT_TRUTH; brak `third_party/blender_mcp`; brak `Plugins/UnrealClaude`; przypięcie wersji blender-mcp; ustawienie Blendera 5.2; 4 testy niewdrożonych propozycji dispatchu; test wielkości liter na Windows.

## 6. Do decyzji właściciela

1. Logowanie i potwierdzenie programów w toolchain (10 kategorii czeka na logowanie) oraz wybór programu do vfx.
2. Licencje Cascadeur i FL Studio (wpisane jako `unknown`).
3. `PROJECT_TRUTH.md` w szablonie opisuje P.P.; ewentualna zmiana wymaga nowego skrótu.
4. Zostają bez zmian: Windows SDK i wtyczka Blendera w 5.8.

## 7. Testy po zmianach

- Zestaw powiązany (skill contract, właściciele, agent skills, repo integrity, release, team, toolchain, unrealclaude, governance, gate precheck): przed zmianami 9 nieudanych, 253 zaliczone, 1 pominięty. Po zmianach 9 nieudanych (te same, z grupy znanych), 254 zaliczone (doszedł nowy test W6), 1 pominięty.
- `python tools/team.py validate`: 0 błędów. `python tools/toolchain.py validate`: 0 błędów.
- Walidator promptów: 100 promptów sparsowanych, 100 podpiętych do żywych skilli, 0 par powyżej 0,85. Jedyny błąd to brak pliku indeksu, którego wymaga format stagingu, a nie repo.
- Pełny zestaw nie był uruchamiany, bo w tym czasie na PC uruchamiany był edytor 5.7.4.
