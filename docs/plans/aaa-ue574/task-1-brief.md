# Etap 1 — Walidacja zasobów UE (Data Validation)
> Część planu `PLAN_ROZWOJU_AAA_UE_5_7_4.md` (katalog główny CCGS). Obowiązują reguły R1–R8 i izolacja z pkt 1 planu: pracuj w `D:\_SCRATCH_AI\CCGS_AAA_20261107\work\`, synchronizuj na pulpit tylko przy zgodnym SHA z `BASELINE_MANIFEST.json`, bez git add/commit/reset/stash, bez `tools/wgl.py`, bez E:/I:/P.P./local bridge/ProPostacie. Werdykty i kody wyjścia: 0 PASS, 1 FAIL, 2 błąd użycia, 3 NOT ASSESSED. Każdy brak danych = BLOKADA konkretnego testu, nigdy PASS.

## Cel
Lokalna bramka, która uruchamia oficjalny commandlet Data Validation na wskazanym `.uproject` i zamienia jego log na werdykt PASS/FAIL/NOT ASSESSED. Dzisiaj takiej bramki nie ma w żadnym narzędziu, skrypcie ani w CI (luka G1).

## Źródła
- Data Validation (UE 5.7, oficjalna; EN zwraca 404, wersja zh-cn działa): https://dev.epicgames.com/documentation/zh-cn/unreal-engine/data-validation-in-unreal-engine. Commandlet: `UnrealEditor-Cmd.exe <PROJECT>.uproject -run=DataValidation`. Domyślnie działają tylko reguły C++. Validatory C++/BP są wykrywane przy starcie edytora, a Python wymaga `AddValidator`.
- API: https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/DataValidation/UEditorValidatorBase

## Pliki
- Utwórz: `tools/ue_data_validation.py`, `tools/test_ue_data_validation.py`, `tools/fixtures/aaa_ue574/dv_*.log` (z realnego logu, patrz krok 3).
- Zmień: `.claude/skills/ue-asset-pipeline/SKILL.md` (krok 4 „Validation” odsyła do narzędzia; w. 29 i 37), `.claude/skills/smoke-check/SKILL.md` (opcjonalny krok DataValidation, jeśli `UE_ROOT` się rozwiązuje).
- Nie zmieniaj: `ci.yml` (chmura), `validate-assets.sh` (hook PostToolUse nie blokuje; zostaje bez zmian, ewentualnie tylko komentarz z odsyłaczem, po review).

## Interfejs
`python tools/ue_data_validation.py run --uproject <ścieżka> [--ue-root <dir>] [--log-dir <dir>] [--dry-run]`
`python tools/ue_data_validation.py parse --log <plik>`
- `--dry-run` wypisuje dokładną linię poleceń i niczego nie uruchamia (kod 0).
- Silnik: `--ue-root`, potem `UE_ROOT`, potem `engine.path` z project.yaml. Bez silnika: kod 3 i `NOT ASSESSED - no engine`. Ścieżki silnika nie zgadujemy.
- `run` nie startuje, jeśli ścieżka `--uproject` nie leży pod `D:\_SCRATCH_AI` i nie podano `--allow-project <ścieżka>`. To chroni żywe projekty.
- `parse`: FAIL, gdy log zawiera wzorce błędów walidacji ustalone w kroku 3. NOT ASSESSED, gdy log nie ma znacznika zakończenia commandletu (też z kroku 3). Inaczej PASS.

## Kroki
0. Linia bazowa: w kopii D: uruchom istniejące testy `tools/test_*.py` (bez `test_wgl.py`) tak, jak każdy plik uruchamia się sam (sprawdź jego stopkę `__main__`). Zapisz wynik w rejestrze.
1. RED: testy CLI bez UE: `--dry-run` buduje poprawną komendę z `-run=DataValidation`; brak silnika daje kod 3; projekt poza D:\_SCRATCH_AI bez `--allow-project` daje kod 2. Uruchom, potwierdź FAIL (brak modułu).
2. GREEN: zaimplementuj tylko powyższe (stdlib, UTF-8, styl jak `third_party_check.py`).
3. Kalibracja (wymaga UE 5.7.4): w `D:\_SCRATCH_AI\CCGS_AAA_20261107\fixture_uproject` utwórz pusty projekt (C++ lub BP) z włączonym pluginem Data Validation. Uruchom commandlet w tle, log zapisz do `...\logs`. Ze wzorca realnego logu skopiuj fragmenty do `dv_pass.log`. Następnie dodaj do fixture JEDEN celowo wadliwy zasób testowy (np. validator BP/C++ z `AssetFails` dla klasy testowej) i zapisz `dv_fail.log`. Bez UE: BLOKADA testów parse.
4. RED/GREEN parse: `dv_pass.log` daje 0, `dv_fail.log` daje 1, ucięty log daje 3.
5. Skille: dopisz polecenia narzędzia. Wartości „verified” tylko z kroku 3.
6. Review niezależne, potem synchronizacja zgodnie z planem pkt 1.

## Akceptacja
- Testy jednostkowe zielone w kopii D:. Istniejące testy nie gorsze niż w linii bazowej.
- Na fixture: czysty projekt = PASS, projekt z wadliwym zasobem = FAIL. Logi w D:\...\logs.
- Validatory projektowe (nazwy, brakujący materiał, szkielet) to OSOBNE zadanie C++ po tym etapie. Nagłówki w instalacji 5.7.4 (`Engine/Plugins/Editor/DataValidation/.../EditorValidatorBase.h`) trzeba najpierw zweryfikować.

## Checklista recenzenta
Komenda zgodna ze źródłem; brak PASS przy braku danych; ochrona żywych projektów działa; żadnego wymyślonego formatu logu; zmiany tylko w wymienionych plikach.
