# PLAN ROZWOJU CCGS for UE → UE 5.7.4 (kierunek AAA)

> Zlecenie użytkownika (wlascicielu, 2026-11-07): „zapisz sobie to wszystko w pliku w CCGS i wykonuj wszystkie czynności po kolei”.
> Dla implementera: każdy etap ma własny brief w `docs/plans/aaa-ue574/task-N-brief.md`. Nie trzeba czytać historii czatu.
> Status planu (aktualizacja 2026-11-07 08:31 UTC+1, zegar PC): wszystkie 5 obszarów ma dostarczone programy i instrukcje. Etapy 1/2: diagnostyka i sprawdzanie metadanych, bez quality/compilation PASS. Etap 3: ocena dostarczonego CSV w jawnym zakresie, bez aktywnych budżetów. Etap 4: `--assets` zweryfikowane CLI na fixtures (PASS/FAIL/NOT ASSESSED), werdykt prawny NOT ASSESSED. Etap 5: eksperymentalna biblioteka importu statycznego fixture, ręczny opt-in, runtime UE 5.7.4/Windows NIEZWERYFIKOWANY. Pełny etap 5 OTWARTY. Luki UE/PerfReportTool/progów/quality PASS w etapach 1–3 pozostają OTWARTE. Całość AAA NIE jest ukończona. Podsumowanie dla użytkownika: `docs/plans/aaa-ue574/WYNIK_WDROZENIA.md`.

## 0. Stan bazowy (2026-11-07, ~04:55 GMT)
- Repo: `C:\Users\marci\Desktop\CCGS_Unreal_v2`, gałąź `main`, HEAD `be8993bbc5a1f016bc770b2846ce06272d284526`.
- Working tree jest BARDZO brudny: 574 wpisy w `git status`. Prawie cały `tools/`, skille `ue-*`, `ci.yml` i `docs/THIRD_PARTY_INVENTORY.md` są NIEŚLEDZONE (`??`). `project.yaml`, `.gitignore`, `validate-assets.sh`, `perf-profile`, `smoke-check` i `setup-engine/.../5.5-project-yaml.md` są zmodyfikowane (`M`). To praca użytkownika, nie wolno jej ruszać.
- Migawki: `D:\_SCRATCH_AI\CCGS_AAA_20261107\BASELINE_HEAD.txt`, `BASELINE_GIT_STATUS.txt`, `BASELINE_MANIFEST.json` (SHA256 + rozmiar + mtime 16 plików, które etapy mogą dotknąć).
- Python na PC: 3.14.6 (`python`; launchera `py` brak).
- Locki: `production/locks/` zawiera tylko `.gitkeep` (brak aktywnych blokad w chwili zapisu).

## 1. Izolacja — decyzja (ZAKTUALIZOWANA 2026-11-07 06:15 UTC+1; zastępuje wersję z ~04:55 GMT)
**Historia:** pierwotnie planowano kopię roboczą na `D:\_SCRATCH_AI\CCGS_AAA_20261107\work\`. Ten wariant jest WYCOFANY. Zapis do `D:\...\work\tools\` oraz odczyt kopii na D: i nagłówków UE w `C:\Program Files` zostały odrzucone przez kontrolę dostępu. Tych operacji nie ponawiamy żadną inną drogą. Żadnych nowych operacji na D: i żadnych testów na PC w katalogach tymczasowych C:. Migawki `BASELINE_*` zapisane wcześniej na D: zostają jako zapis historyczny i nie są już częścią przepływu.
**Uwaga dla briefów:** wszystkie wzmianki o pracy w `D:\_SCRATCH_AI\...\work\`, fixtures i logach na D: w `task-1…5-brief.md` są NIEAKTUALNE. Obowiązuje ta sekcja.

**Obecny model:**
1. Nowe skrypty i testy powstają i są testowane wyłącznie w odizolowanym środowisku wykonania (Linux), bez kopiowania repo użytkownika. Etap 1: katalog roboczy wykonania `/workspace/ccgs-aaa-stage1`. Udostępniamy tylko nasz nowy kod, nie wysyłamy plików użytkownika.
2. Po niezależnym przeglądzie ukończone pliki trafiają wyłącznie do tego folderu: `C:\Users\marci\Desktop\CCGS_Unreal_v2`. To nie jest przeniesienie na D: i nie poszerza zatwierdzonych lokalizacji.
3. Domyślnie publikujemy tylko NOWE pliki (np. `tools/ue_data_validation.py` i jego test). Istniejące pliki i skille użytkownika (status `M`/`??`) zostają NIEZMIENIONE, dopóki nie ma potwierdzonej ochrony oryginału z pkt 1a.
4. Zakazy bez zmian: żadnego `git add -A`, reset, stash, clean ani checkout plików. Żadnych commitów bez osobnej prośby. Bez GitHub/chmury i bez uruchamiania CI. Pliki `.bak`, `VERSION` i `framework.version` zostają nietknięte.
5. Locki: przed zapisem `python tools/locks.py acquire <path> --owner tools-programmer --task aaa-ue574-<etap> --ttl 30`, po zapisie `release`. Uwaga z `--help`: bez tożsamości wywołującego (`CCGS_AGENT`) guard działa tylko doradczo.

### 1a. Ochrona oryginałów lokalnym Gitem (PROPOZYCJA — nic jeszcze nie wykonano)
Stan repo przy aktualizacji: gałąź `main`, HEAD `be8993bbc5a1f016bc770b2846ce06272d284526`, 574 wpisy w `git status` (stan z ~04:55 GMT; przed publikacją zmierzyć ponownie).
Przed pierwszą zmianą ISTNIEJĄCEGO pliku (nie dotyczy nowych plików):
1. Zapisz do rejestru (pkt 5): `git branch --show-current`, `git rev-parse HEAD`, `git status --porcelain=v1 --untracked-files=all | Measure-Object` oraz status konkretnego pliku.
2. Migawka oryginału bez commitu: `git hash-object -w --no-filters -- <plik>`. Zapisuje dokładne bajty jako blob w lokalnej bazie obiektów repo w CCGS. Nie zmienia indeksu ani HEAD. Wypisany SHA-1 bloba wpisz do rejestru razem z SHA256 pliku.
3. Przywrócenie konkretnego pliku: `git cat-file blob <sha> > <plik>`. Uruchamiać z Git Bash lub `cmd /c`, NIE przez przekierowanie PowerShell (zmienia kodowanie bajtów). Kontrola: SHA256 po przywróceniu = SHA256 z rejestru.
4. Ograniczenie: blob niepodpięty pod commit to obiekt nieosiągalny i może zostać usunięty przez `git gc`/`git prune` (domyślne okno `gc.pruneExpire` to ok. 2 tygodnie). Dlatego migawka jest ochroną krótkoterminową: przywrócenie trzeba zweryfikować zaraz po publikacji, a przed `git gc` sprawdzić rejestr.
5. Opcjonalna izolacja gałęzią (NIE tworzymy teraz): `git switch -c aaa-ue574` zachowuje drzewo robocze, indeks i pliki nieśledzone, nie przesuwa `main` i nie wymaga commitu cudzej pracy. Ryzyko: zmienia aktywną gałąź dla każdego, kto pracuje w tym folderze (np. inny agent lub edytor), a każdy commit musi mieć jawną listę plików. Powrót: `git switch main` (przy tym samym drzewie roboczym). Utworzenie gałęzi tylko na osobne zlecenie.
6. Jeśli migawki z kroku 2 nie da się wykonać zatwierdzonymi narzędziami w tej ścieżce, istniejące pliki użytkownika pozostają niezmienione, a publikujemy wyłącznie nowe pliki po przeglądzie. Zmiany w istniejących skillach (`ue-asset-pipeline`, `smoke-check` itd.) czekają wtedy jako opis proponowanego diffu.

**Ocena bezpieczeństwa względem starego planu:** publikacja nowych plików do folderu CCGS nie nadpisuje pracy użytkownika i nie wymaga D:. Zmiana istniejących plików jest bezpieczna tylko z migawką z 1a i kontrolą SHA256 tuż przed zapisem (jeśli plik zmienił się od odczytu: STOP).

## 2. Wynik audytu (poprawiony — tylko te fakty są podstawą)
Istnieje:
- `.github/workflows/ci.yml` w. 55–84: `RunUAT BuildCookRun` oraz `Automation RunTests Project -nullrhi` z wyjściem przy kodzie ≠0. Tego CI NIE uruchamiamy (chmura); lokalne odpowiedniki są w `scripts/test-run.sh:250` i `setup-engine/references/5.5-project-yaml.md:381–413`.
- `tools/agent_mech.py:125` `BUDGETS` czyta `performance.target_framerate|frame_budget_ms|draw_call_limit|memory_ceiling_mb`. Te klucze używają też `perf-profile`, `gate-check`, `team-polish` i `scripts/migrate-v1-config.sh`. W `project.yaml` brak sekcji `performance:`.
- `tools/third_party_check.py`: licencje i inwentarz tylko dla `Plugins/*` i `Source/ThirdParty/*`; kod 0/1/2.
- `step.py:178–182` i `team.py:459` wczytują agentów dokładnie jako `.claude/agents/<nazwa>.md`, więc te narzędzia nie biorą `.bak`. Loader hosta Claude Code: niezweryfikowany.
Luki (w przeszukanym zakresie `tools`, `.claude`, `.github`, `CCGS Skill Testing Framework`, `scripts`):
- G1 (globalna): brak `-run=DataValidation` i jakiejkolwiek bramki walidacji `.uasset`.
- G2 (globalna): brak osobnego raportu kompilacji Blueprintów/ABP (BuildCookRun kompiluje przy cooku, ale nie daje czytelnego raportu BP).
- L3 (lokalna): `validate-assets.sh` w. 84–109 sprawdza dla `Content/` tylko JSON w `Data/`. To hook PostToolUse, który z natury nie blokuje.
- L4 (lokalna): proweniencja nie obejmuje `Content/` ani `SourceArt/`.
- L5 (częściowa): budżety są w kodzie, ale brak wartości i brak pomiaru CSV (`csvprofile` = 0 trafień).
- L6: Interchange nie występuje w żadnym skillu.
Niespójność do wyjaśnienia (nie błąd): `VERSION`=1.2.0, a `project.yaml framework.version`=1.1.3.

## 3. Reguły wspólne (obowiązują każdy etap)
- R1 TDD: najpierw test, który się wywala z oczekiwanego powodu, potem minimalna implementacja, potem zielony. Wynik RED i GREEN (polecenie, kod wyjścia, ostatnie linie) zapisz w rejestrze (pkt 5).
- R2 Werdykty: `PASS` / `FAIL` / `NOT ASSESSED - <powód>`. Brak danych, brak UE i brak kolumny to NIGDY PASS. Kody wyjścia nowych narzędzi: 0 PASS, 1 FAIL, 2 błąd użycia, 3 NOT ASSESSED.
- R3 Bez wymyślonego API UE: każda nazwa commandletu, flagi, klasy Pythona `unreal.*`, kolumny CSV i formatu logu musi pochodzić z instalacji 5.7.4 (grep w `Engine/Source`, `-help`, realny log z fixture) albo z oficjalnej dokumentacji. Inaczej: `BLOKADA: <test>` w rejestrze.
- R4 Fixtures: tylko syntetyczne pliki tekstowe w `tools/fixtures/aaa_ue574/` oraz izolowany projekt `D:\_SCRATCH_AI\CCGS_AAA_20261107\fixture_uproject\`. Testy negatywne NIGDY na `ABP_ExampleHero` ani na zasobach P.P.
- R5 Uruchomienie UE: tylko na fixture, w tle, z logiem pod `D:\_SCRATCH_AI\...\logs\`. `-NullRHI` i tryb bez okna NIE gwarantują braku zapisów (DDC, `Saved/`, `Intermediate/`, możliwe resave), więc fixture traktujemy jako jednorazowy.
- R6 Wydajność: żadnych progów ogłaszanych jako zatwierdzone AAA. Wartości przykładowe tylko w nieaktywnym profilu opt-in. Aktywne wartości wpisuje wyłącznie użytkownik.
- R7 `VERSION` i `framework.version`: bez zmian. Ewentualny etap porządkowy po ustaleniu kontraktu w `.claude/docs/effects-map.md`.
- R8 Przegląd: po każdym etapie niezależny przegląd (inny wykonawca niż autor kodu) ma checklistę z briefu. Na końcu przegląd końcowy wszystkich etapów i publikacji.

## 4. Etapy (kolejność obowiązkowa: 1 → 2 → 3 → 4 → 5 → przegląd końcowy)
| # | Etap | Brief | Główne pliki | Wymaga UE 5.7.4 | Status |
|---|------|-------|--------------|-----------------|--------|
| 1 | Walidacja zasobów UE (DataValidation) — narzędzie CLI/parser | `docs/plans/aaa-ue574/task-1-brief.md` | `tools/ue_data_validation.py` + test — DOSTARCZONE 06:35 UTC+1 (zmiany w skillach dopiero po 1a, nie wykonane) | tak (log z fixture) | OTWARTY |
| 1b | Reguły walidacji projektu: nazewnictwo, brakujący materiał, przypisanie szkieletu (validatory C++/BP, `UEditorValidatorBase`) | ta sama sekcja briefu 1 („Akceptacja”) | dostarczone: `tools/mesh_metadata.py`, `tools/ue_metadata_export.py` + testy, `docs/mesh-metadata-v1.md` (checker metadanych dostarczonych z zewnątrz, to nie atest UE); validatory C++/BP w UE: niezrobione | tak (nagłówki UE 5.7.4 + kompilacja) | rdzeń jednostkowy ZATWIERDZONY; integracja BLOKADA |
| 2 | Osobny raport kompilacji BP/ABP | `task-2-brief.md` | nowy `tools/ue_bp_compile_report.py` + test; `ue-build-package/SKILL.md` | tak (nazwa commandletu + log) | DOSTARCZONA diagnostyka (UE runtime niezweryfikowany); integracja OTWARTA/BLOKADA; patch skilla niewdrożony |
| 3 | Konfiguracja i pomiary budżetów | `task-3-brief.md` | `project.yaml` (opt-in, nieaktywny), nowy `tools/perf_csv_check.py` + test; `ue-insights-profile`, `perf-profile` | tak (realny CSV) | DOSTARCZONY checker CSV w ograniczonym zakresie (UE niezweryfikowany, brak aktywnych limitów); UE/PerfReportTool/budżety OTWARTE; 3 patche niewdrożone |
| 4 | Proweniencja Content/SourceArt | `task-4-brief.md` | `tools/third_party_check.py` (+ tryb `--assets`), `tools/test_third_party_check.py`, nowy `docs/ASSET_PROVENANCE.csv` | nie | DOSTARCZONY (checker + dispatch `--assets` + akapit skilla zweryfikowane CLI na PC; legacy testy jednostkowe na PC nieuruchomione) |
| 5 | Powtarzalny import z walidacją | `task-5-brief.md` | nowy `tools/ue_import_manifest.py` + test; nowy skill `.claude/skills/ue-import-interchange/SKILL.md` | tak (API Interchange w Pythonie) | DOSTARCZONY jako eksperymentalna biblioteka statycznego fixture + planner/adapter read-only (ręczny opt-in); planner CLI zweryfikowany na PC; import w UE NIEWYKONANY; pełny etap OTWARTY (skeletal/wagi/LOD/materiały/rzeczywista idempotencja) |

Uwaga: etap 4 da się zrobić w całości bez UE. Etapy 1, 2, 3 i 5 mają część czysto Pythonową (parsery, kody wyjścia, kontrakty), którą testujemy na syntetycznych danych. Ich parsery logu i CSV trzeba jednak skalibrować na realnym wyjściu z fixture. Do tego czasu odpowiednie testy integracyjne mają status BLOKADA.

## 5. Rejestr wyników (uzupełnia implementer i recenzent)
| Czas ze strefą | Etap | Krok | Polecenie | Kod | Wynik (PASS/FAIL/NOT ASSESSED/BLOKADA) | Dowód (ścieżka logu) | Kto |
|---|---|---|---|---|---|---|---|
| 2026-11-07 ~04:55 GMT | 0 | baza | git rev-parse/status, manifest SHA256 | 0 | PASS (migawka zapisana) | D:\_SCRATCH_AI\CCGS_AAA_20261107\BASELINE_* | wykonanie |
| 2026-11-07 (UTC+1) | 1 | testy jednostkowe | zestaw testów etapu 1 w środowisku wykonania Linux (`/workspace/ccgs-aaa-stage1`) | 0 | 33 testy zaliczone. To NIE oznacza ukończenia etapu | środowisko wykonania | wykonanie |
| 2026-11-07 (UTC+1) | 1 | przegląd | niezależny przegląd kodu etapu 1 | — | FAIL: wykryto 2 błędy, poprawki w toku; etap OTWARTY, kod niedostarczony do CCGS | raport przeglądu | przegląd |
| 2026-11-07 (UTC+1) | 1 | smoke silnika | `-run=DataValidation` na osobnym projekcie testowym na D: | 0 | Kod wyjścia 0. To NIE jest werdykt jakości PASS (brak własnych validatorów projektu i przypadku negatywnego) | log na D: (historyczny) | wykonanie |
| 2026-11-07 (UTC+1) | 1 | Windows/runtime | testy narzędzia na Windows i kalibracja parsera na prawdziwym logu | — | BLOKADA: zapis do `D:\...\work\tools\` odrzucony; brak testów na PC | — | wykonanie |
| 2026-11-07 (UTC+1) | 1b | validatory projektu | odczyt nagłówka `EditorValidatorBase.h` w `C:\Program Files\...` | — | BLOKADA: odczyt odrzucony; reguły naming/material/skeleton nie zaimplementowane | — | wykonanie |
| 2026-11-07 06:15 (UTC+1) | — | plan | aktualizacja planu: izolacja wykonania, 1a, 1b, rejestr | 0 | zapisano (SHA przed zapisem zgodny z wersją autorską) | ten plik | wykonanie |
| 2026-11-07 ~06:30 UTC+1 | 1/1b | przegląd końcowy kodu | niezależne przeglądy etapu 1 i 1b | — | Critical 0, Important 0 (otwarte); zatwierdzone jako prototyp diagnostyczny z jawnymi ograniczeniami, nie gotowa bramka | raporty przeglądów w środowisku wykonania | przegląd |
| 2026-11-07 ~06:30 UTC+1 | 1/1b | testy jednostkowe | `python3 -m unittest discover -s tools -p 'test_*.py'` (Linux, symulowany UE) | 0 | 80 testów zaliczonych (0,229 s). Nie uruchamiane na PC | środowisko wykonania | wykonanie |
| 2026-11-07 ~06:33 UTC+1 | — | izolacja | `git switch -c ccgs-aaa-ue574-20261107` z `main` @ `be8993bb…` | 0 | nowa lokalna gałąź; HEAD bez zmian; liczba wpisów `git status` i jego skrót SHA256 identyczne przed i po; bez commitów | git CLI | wykonanie |
| 2026-11-07 ~06:35 UTC+1 | 1/1b | publikacja | kopiowanie 14 NOWYCH plików (6 .py, 1 doc, 7 fixtures) do CCGS; wcześniej brak kolizji, locki założone i zwolnione | 0 | SHA256 14/14 zgodne z manifestem; żaden istniejący plik ani skill nie zmieniony; patche i wewnętrzne raporty nieopublikowane | Get-FileHash | wykonanie |
| 2026-11-07 ~06:36 UTC+1 | 1 | PC --help | `python -B tools/ue_data_validation.py --help` (PYTHONDONTWRITEBYTECODE=1), wyjście ucięte przez `Select -First` | -1 | pomoc wyświetlona, brak `__pycache__`; przyczyna kodu -1 wtedy niepotwierdzona. To NIE są testy jednostkowe ani zatwierdzenie UE | konsola | wykonanie |
| 2026-11-07 ~06:36 UTC+1 | 1/1b | runtime | integracja UE/Windows, własne validatory pozytywne/negatywne | — | BLOKADA (bez zmian) | — | wykonanie |
| 2026-11-07 ~06:40 UTC+1 | 1 | PC --help (powtórka) | to samo polecenie bez potoku i bez cięcia wyjścia | 0 | `$LASTEXITCODE`=0, pełna pomoc. To NIE są testy jednostkowe ani zatwierdzenie UE | konsola | wykonanie |
| 2026-11-07 ~06:40 UTC+1 | 1 | git check-ignore | `git check-ignore -v -- tools/fixtures/aaa_ue574/dv_smoke_excerpt.log` | 0 | ignorowany przez `.gitignore:121:*.log`; wyjaśnia różnicę 14 plików / 13 wpisów; `.gitignore` bez zmian, bez force-add | git CLI | wykonanie |
| 2026-11-07 ~06:40 UTC+1 | 2 | start | kod raportu BP/ABP i testy w środowisku wykonania | — | W TOKU; do CCGS nic nie dostarczono | — | wykonanie |
| 2026-11-07 ~06:35 UTC+1 | 2 | przegląd | niezależny przegląd etapu 2 | — | APPROVED WITH LIMITATIONS; Critical 0, Important 0; diagnostyka, nie bramka jakości; patch skilla tylko jako propozycja | raport przeglądu w środowisku wykonania | przegląd |
| 2026-11-07 ~06:35 UTC+1 | 2 | testy jednostkowe | pełny zestaw w środowisku wykonania (Linux, symulowany UE) | 0 | 105 testów zaliczonych; nie uruchamiane na PC | środowisko wykonania | wykonanie |
| 2026-11-07 06:37:45 UTC+1 | 2 | migawka | `git hash-object -w --no-filters` dla `tools/ue_data_validation.py` (SHA256 zgodny z manifestem etapu 1); kontrola bajtów przez `git cat-file blob`; `git update-ref` tylko do tworzenia | 0 | blob `53278b69…3597` (12733 B, SHA256 `7ec5113b…350f`) przypięty pod `refs/ccgs-backups/aaa-ue574-stage2/ue_data_validation.py`; HEAD, indeks i gałąź bez zmian | git CLI | wykonanie |
| 2026-11-07 ~06:38 UTC+1 | 2 | publikacja | 9 nowych plików + 1 refaktor naszego pliku z etapu 1 (`ue_data_validation.py`); przed zapisem brak kolizji; locki założone i zwolnione | 0 | SHA256 10/10 zgodne z manifestem etapu 2. Patch `ue-build-package` NIEWDROŻONY (przegląd: tylko propozycja). Inne skille bez zmian | Get-FileHash | wykonanie |
| 2026-11-07 ~06:38 UTC+1 | 2 | PC --help | `python -B` z `--help` dla `ue_bp_compile_report.py` i `ue_data_validation.py` (PYTHONDONTWRITEBYTECODE=1, bez potoku) | 0/0 | pełna pomoc; brak nowych plików w `__pycache__` (istniejący katalog użytkownika bez zmian). To NIE są testy na PC ani w UE | konsola | wykonanie |
| 2026-11-07 ~06:38 UTC+1 | 3 | start | kod i testy pomiarów w środowisku wykonania | — | W TOKU; budżety do kalibracji; nic nie dostarczono | — | wykonanie |
| 2026-11-07 ~06:50 UTC+1 | 3 | przegląd | niezależny przegląd etapu 3 | — | APPROVED WITH LIMITATIONS; Critical 0, Important 0; Minor M1 (brak pliku profilu daje kod 2 zamiast udokumentowanego 3, nadal fail-closed); 3 patche tylko jako propozycje | raport przeglądu w środowisku wykonania | przegląd |
| 2026-11-07 ~06:50 UTC+1 | 3 | testy jednostkowe | pełny zestaw w środowisku wykonania (Linux) | 0 | 137 testów zaliczonych; nie uruchamiane na PC | środowisko wykonania | wykonanie |
| 2026-11-07 06:53:24–06:53:56 UTC+1 | 3 | publikacja | 9 NOWYCH plików (`perf_csv_check.py`, test, `tools/PERF_CSV_CHECK.md`, 6 fixtures); przed zapisem brak kolizji; locki założone i zwolnione; istniejące moduły bez zmian | 0 | SHA256 9/9 zgodne z manifestem; patche `perf-profile`, `project.yaml` i `ue-insights-profile` NIEWDROŻONE | Get-FileHash | wykonanie |
| 2026-11-07 06:53:56 UTC+1 | 3 | PC --help | `python -B tools/perf_csv_check.py --help` (PYTHONDONTWRITEBYTECODE=1, bez potoku) | 0 | pełna pomoc; liczba plików w `tools/__pycache__` bez zmian (24). To NIE są testy na PC ani w UE | konsola | wykonanie |
| 2026-11-07 ~06:54 UTC+1 | 4 | start | checker proweniencji zasobów w środowisku wykonania | — | W TOKU; nic nie dostarczono | — | wykonanie |
| 2026-11-07 ~07:28 UTC+1 | 4 | przegląd | niezależny przegląd etapu 4 | — | rdzeń i dokumentacja zatwierdzone; Critical/Important/Minor 0; 195 testów zaliczonych (Linux) | raport przeglądu w środowisku wykonania | przegląd |
| 2026-11-07 07:32:29 UTC+1 | 4 | publikacja | 15 NOWYCH plików (`asset_provenance.py`, 2 testy, `tools/ASSET_PROVENANCE.md`, nagłówkowy `docs/ASSET_PROVENANCE.csv`, `PROVENANCE_FIXTURES.md`, 9 syntetycznych fixtures); przed zapisem brak kolizji; locki | 0 | SHA256 15/15 zgodne z manifestem; 31 plików z etapów 1–3 bez zmian | Get-FileHash | wykonanie |
| 2026-11-07 07:33 UTC+1 | 4 | linia bazowa legacy | `third_party_check.py` bez `--assets`: 3 fixtures, `--root` bez wartości, `--help`, `--assets-other` | 0/0/0/2/0/0 | zapisane przed zmianą (tylko odczyt) | konsola | wykonanie |
| 2026-11-07 07:34:07 UTC+1 | 4 | migawki | `git hash-object -w --no-filters`, odczyt kontrolny `cat-file`, `update-ref` tylko do tworzenia | 0 | `third_party_check.py` blob `33c9e7fd…` → `refs/ccgs-backups/aaa-ue574-stage4/third_party_check.py`; `ue-asset-pipeline/SKILL.md` blob `bfe70c11…` → `refs/ccgs-backups/aaa-ue574-stage4/ue-asset-pipeline.SKILL.md`; SHA256 zgodne | git CLI | wykonanie |
| 2026-11-07 07:34 UTC+1 | 4 | patch dispatch | `git apply --check` + `git apply` (bez indeksu) dla `tools/third_party_check.py` | 0 | SHA `EB8BBA6E…` → `F3933685…`; HEAD i indeks bez zmian | git CLI | wykonanie |
| 2026-11-07 07:34:32 UTC+1 | 4 | CLI po zmianie | te same 6 poleceń legacy; `--assets` na good/unregistered/empty; `--assets` bez `--root`; `asset_provenance.py` dla porównania; `--help` | legacy 0/0/0/2/0/0 (identyczne); `--assets` 0/1/3/2 = standalone 0/1/3 | PASS integracji CLI na stałych fixtures; brak nowego `__pycache__`; legacy testy jednostkowe na PC NIEuruchomione (wymagałyby zapisów do temp) | konsola | wykonanie |
| 2026-11-07 07:34:55 UTC+1 | 4 | patch skilla | `git apply --check` + `git apply` dla `.claude/skills/ue-asset-pipeline/SKILL.md` (akapit Provenance) | 0 | SHA `09A37489…` → `CEF13D63…`; sekcja `## Provenance` przed `## Output` | git CLI | wykonanie |
| 2026-11-07 ~07:35 UTC+1 | 5 | start | kod i testy w środowisku wykonania | — | W TOKU; nic nie dostarczono | — | wykonanie |
| 2026-11-07 08:00:21 UTC+1 | 1–3 | integracja dokumentacji | guardy: 6 modułów etapów 1–3 na PC SHA256 = hashe review z boxa; cele SKILL/project.yaml/README odczytane bajtowo; locki | 0 | zgodne 6/6; HEAD/indeks bez zmian | Get-FileHash | wykonanie |
| 2026-11-07 08:00:56–58 UTC+1 | 1–3 | migawki + apply | create-only `refs/ccgs-backups/aaa-ue574-integration/*` (7 blobów, odczyt kontrolny OK); `git apply --check`/`apply` patchy 01–05 (5 SKILL.md), 06 (`project.yaml`), 07 (README M1) | 0 | 01–05 tylko wstawki, frontmatter/provenance/enforce bez zmian; 06/07 zamieniły LF na CRLF przez systemowe `core.autocrlf=true`, więc wycofano je z blobów | git CLI | wykonanie |
| 2026-11-07 08:01:33 UTC+1 | 1–3 | ponowne apply 06/07 | `git -c core.autocrlf=false apply` | 0 | `project.yaml`: tylko komentarze (po usunięciu wstawki = oryginał), LF zachowane; README: korekta sekcji 1b wg M1; nowe patche w `docs/plans/aaa-ue574/integration-patches/` | git CLI | wykonanie |
| 2026-11-07 08:27:46 UTC+1 | 5/5b | publikacja | locki; 33 NOWE pliki (5 narzędzi, 6 testów, 2 kontrakty `tools/UE_*.md`, 2 rejestry źródeł publicznych w `docs/`, skill `ue-import-interchange`, 17 syntetycznych fixtures `import.synthetic`); przed zapisem kolizje 0/33 | 0 | SHA256 33/33 zgodne z manifestem; README i pliki etapów 1–4 nienadpisane | Get-FileHash | wykonanie |
| 2026-11-07 08:29:17 UTC+1 | 5/5b | CLI tylko do odczytu | `ue_import_manifest.py --help`/`diff` same/changed/`validate`/`plan`; `asset_provenance.py` na `import.synthetic` | 0/0/1/0/3/0 | `plan` = NOT ASSESSED („stale/foreign ledger context”: fixture zawiera ścieżkę z boxa); nie zmieniano źródeł ani hashy; brak nowego `__pycache__`; UE niewywołane | konsola | wykonanie |
| 2026-11-07 08:31 UTC+1 | wszystkie | podsumowanie | dodano `docs/plans/aaa-ue574/WYNIK_WDROZENIA.md` | — | dokument dla użytkownika | — | wykonanie |

## 5a. Bilans końcowy: funkcje sprawdzone vs blokady (2026-11-07 08:31 UTC+1)

| Obszar | Sprawdzone (dowód) | Blokada / OTWARTE |
|---|---|---|
| 1 DataValidation | `run --dry-run`/`parse` przygotowanie i parser; testy Linux | brak rejestracji validatora i przebiegu UE; brak kalibracji; nigdy quality PASS |
| 1b metadane | `check-metadata` na danych syntetycznych (supplied-metadata-only) | brak prawdziwego eksportu z UE |
| 2 BP/ABP | parser diagnostyczny, testy Linux | brak CompileAllBlueprints w UE; brak listy skompilowanych assetów; brak compilation PASS |
| 3 Perf CSV | checker próbki z jawnym profilem; testy Linux | brak zatwierdzonych budżetów, realnego CSV i PerfReportTool; przykład wyłączony |
| 4 Proweniencja | CLI na PC: `--assets` 0/1/3 na fixtures; dotychczasowe działanie bez zmian | rejestr projektu pusty; werdykt prawny NOT ASSESSED; testy jednostkowe na PC nieuruchomione |
| 5 Import | planner CLI na PC (`diff` 0/1, `validate` 0, `plan` 3 NOT ASSESSED); 313 testów Linux z atrapą UE | brak importu w UE 5.7.4/Windows; skeletal/wagi/LOD/materiały/idempotencja niezweryfikowane |
| Integracja skilli | 5 skilli + komentarze w `project.yaml`, tylko dodane akapity; akapit Provenance zachowany | brak nowych bramek; dokumentacja ≠ działająca integracja runtime |

## 6. Przegląd końcowy (po etapie 5)
- Wszystkie testy nowych narzędzi zielone w środowisku wykonania, a istniejące testy `tools/test_*.py` (bez wgl) nie gorsze niż przed etapem 1. Linia bazowa istniejących testów: zmierzyć w etapie 1, krok 0.
- Każdy opublikowany plik ma wpis: SHA256 przed i po. Dla zmienionych istniejących plików także SHA-1 migawki z 1a i test przywrócenia.
- Brak zmian poza listą z manifestu i nowymi plikami etapów. Brak zmian w `VERSION`, `.bak`, D:, E:, I:, P.P.
- Lista BLOKAD z konkretnym testem, który ich wymaga.
