# Wynik wdrożenia: usprawnienia CCGS dla UE 5.7.4

Stan na 2026-11-07, 08:30 (UTC+1). Repozytorium: gałąź `ccgs-aaa-ue574-20261107`, bez commitów.

**Najważniejsze:** w repo są narzędzia diagnostyczne i kontrolne oraz opisy ich użycia w lokalnych skillach. Nie są to certyfikaty jakości AAA, wydajności, poprawności prawnej ani działania w UE. Żadne narzędzie nie zostało uruchomione razem z Unreal Engine na tym komputerze. Brak danych zawsze oznacza `NOT ASSESSED`, nigdy PASS.

## Co jest dostępne

| Obszar | Narzędzie (start: `python -B <plik> --help`) | Co faktycznie robi | Czego NIE robi |
|---|---|---|---|
| 1. Walidacja assetów | `tools/ue_data_validation.py` (`run --dry-run`, `parse --log`, `check-metadata`) | Przygotowuje polecenie commandletu DataValidation, parsuje gotowy log, sprawdza dostarczone metadane meshy (nazwy, sloty materiałów, referencja szkieletu) w zakresie `/Game/CCGSTest` | Nie daje PASS jakości assetów; validator nie jest zarejestrowany w UE; brak kalibracji na prawdziwym projekcie |
| 1b. Eksport metadanych | `tools/ue_metadata_export.py` (adapter do uruchomienia wewnątrz edytora UE, nie samodzielne CLI), `tools/mesh_metadata.py` | Odczyt metadanych bez zmiany assetów | Prawdziwy eksport z UE niewykonany |
| 2. Kompilacja BP/ABP | `tools/ue_bp_compile_report.py` (`parse --log --json`, `run --dry-run --json`) | Diagnostyka logu kompilacji | Nigdy nie zwraca „kompilacja PASS”; liczba rekordów ≠ liczba skompilowanych assetów |
| 3. Wydajność (CSV) | `tools/perf_csv_check.py --csv … --profile …` | Ocena dostarczonej próbki CSV wobec jawnego profilu | Brak zatwierdzonych budżetów projektu; przykładowy profil jest wyłączony; brak integracji z PerfReportTool |
| 4. Pochodzenie assetów | `tools/asset_provenance.py --root …` lub `tools/third_party_check.py --root … --assets` | Inwentarz `Content/` i `SourceArt/` wobec `docs/ASSET_PROVENANCE.csv` i dowodów | Werdykt prawny zawsze `NOT ASSESSED`; rejestr projektu jest pusty (tylko nagłówek) |
| 5. Import (Interchange) | `tools/ue_import_manifest.py` (`validate`, `plan`, `diff`); biblioteka `tools/ue_fixture_import.py` i `tools/ue_interchange_adapter.py` (wywoływane z edytora, bez własnego CLI) | Planowanie i porównanie deklaracji importu; eksperymentalny importer wyłącznie dla izolowanego statycznego fixture (jeden mesh glTF, jeden materiał) | Nie importuje meshy szkieletowych, wag, rigów, ABP, animacji ani LOD; nie uruchamia UE; działanie w UE 5.7.4/Windows niezweryfikowane |

Opisy użycia są w: `tools/*.md` (kontrakty narzędzi), skillach `.claude/skills/ue-asset-pipeline`, `smoke-check`, `ue-build-package`, `perf-profile`, `ue-insights-profile`, nowym `ue-import-interchange` oraz w komentarzu w `project.yaml`. Wszystkie te dodatki są opcjonalne i nie tworzą nowych bramek build/release.

## Sprawdzone na tym komputerze (tylko CLI na syntetycznych danych testowych)

- `third_party_check.py --assets`: good → 0 PASS (techniczny), unregistered → 1 FAIL, empty → 3 NOT ASSESSED. Działanie bez flagi jest takie samo jak wcześniej.
- `ue_import_manifest.py`:
  - `--help` → 0;
  - `diff` identycznych list → 0, zmienionych → 1;
  - `validate` → 0 („DECLARATIONS PREPARED”, nic nie wykonano);
  - `plan` → 3 NOT ASSESSED. Dane testowe zawierają ścieżkę i czas z innego środowiska, więc wynik jest zgodny z oczekiwaniem. Nie jest to błąd ani PASS.
- Testy jednostkowe (313) przechodzą w środowisku Linux z atrapą UE. Na tym komputerze nie były uruchamiane i nie stanowią certyfikatu Windows/UE.

## Pozostałe kroki akceptacji i warunki wykonania

Prace techniczne są już objęte zleceniem. Niewykonane testy UE pozostają otwarte z powodu obecnych ograniczeń dostępu do osobnego środowiska testowego; nie zastępujemy ich uruchomieniem na żywym projekcie. Wartości budżetów wymagają zatwierdzenia, a rejestr licencji — potwierdzonych źródeł i dowodów.

1. Izolowany projekt testowy UE 5.7.4: zarejestrować validator i wykonać pozytywny i negatywny przebieg DataValidation, z kalibracją liczby sprawdzonych assetów.
2. Prawdziwy przebieg CompileAllBlueprints na projekcie testowym (nie na `ABP_ExampleHero`) i porównanie z diagnostyką.
3. Ustalić i zatwierdzić budżety wydajności (FPS, ms, draw calle, pamięć) oraz mapowanie kolumn CSV z rzeczywistego eksportu.
4. Wypełnić `docs/ASSET_PROVENANCE.csv` prawdziwymi wpisami i dowodami licencji. Ocenę prawną wykonuje człowiek.
5. Import: na jednorazowym fixture w UE sprawdzić pierwszy import, powtórkę bez zmian (NOOP), kontrolowany reimport i zachowanie po błędzie. Dopiero potem rozważyć meshe szkieletowe i LOD.

Pełny etap 5 i pełne wdrożenie AAA pozostają **NIEUKOŃCZONE**.
