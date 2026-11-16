# Etap 3 — Konfiguracja i pomiary budżetów wydajności
> Część planu `PLAN_ROZWOJU_AAA_UE_5_7_4.md` (katalog główny CCGS). Obowiązują reguły R1–R8 i izolacja z pkt 1 planu: pracuj w `D:\_SCRATCH_AI\CCGS_AAA_20261107\work\`, synchronizuj na pulpit tylko przy zgodnym SHA z `BASELINE_MANIFEST.json`, bez git add/commit/reset/stash, bez `tools/wgl.py`, bez E:/I:/P.P./local bridge/ProPostacie. Werdykty i kody wyjścia: 0 PASS, 1 FAIL, 2 błąd użycia, 3 NOT ASSESSED. Każdy brak danych = BLOKADA konkretnego testu, nigdy PASS.

## Fakty
`tools/agent_mech.py:125` już czyta `performance.target_framerate|frame_budget_ms|draw_call_limit|memory_ceiling_mb`. Brakuje wartości w `project.yaml` (który ma status `M`, czyli zmiany użytkownika: edytuj tylko przy zgodnym SHA) oraz pomiaru CSV.

## Pliki
- Zmień: `project.yaml`. Dodaj NIEAKTYWNY, skomentowany blok przykładu `# performance_profile_example (opt-in, NIEZATWIERDZONE): ...` dla RTX 3060 12 GB / i7-7700K / 32 GB RAM, z adnotacją „wartości do zatwierdzenia przez użytkownika”. NIE dodawaj aktywnej sekcji `performance:`. Sprawdź najpierw w `.claude/docs/effects-map.md` (w. 137, 1550–1600, 2408), czy komentarz albo nowy klucz nie łamie kontraktu (`yaml-helper.sh`, `agent_mech.py`).
- Utwórz: `tools/perf_csv_check.py`, `tools/test_perf_csv_check.py`, `tools/fixtures/aaa_ue574/perf_*.csv`.
- Zmień: `.claude/skills/ue-insights-profile/SKILL.md` (krok CSV), `.claude/skills/perf-profile/SKILL.md` (status M: tylko przy zgodnym SHA).

## Interfejs
`python tools/perf_csv_check.py --csv <plik> [--project-yaml project.yaml] [--map <kolumna_csv>=<klucz_budżetu>]...`
- Budżety bierze z aktywnej sekcji `performance:` (te same 4 klucze, ten sam kierunek min/max co `agent_mech.BUDGETS`; zaimportuj stałą, nie kopiuj).
- Brak sekcji albo klucza daje `NOT ASSESSED - no budget` dla tego wskaźnika (kod 3, gdy żadnego nie oceniono).
- Brak kolumny w CSV daje NOT ASSESSED dla wskaźnika. Mapowanie kolumna→budżet wynika z realnego CSV (krok 2); nazw kolumn nie zgadujemy.
- Statystyka: raportuj średnią, p95 i max per wskaźnik. Werdykt liczy się z p95 (to propozycja do zatwierdzenia; zapisz to w skillu).

## Kroki
1. RED/GREEN na syntetycznym CSV z jawnie nazwanymi kolumnami testowymi i `--map`: brak budżetu daje 3; przekroczenie daje 1; mieszczenie się daje 0; brak kolumny daje NOT ASSESSED.
2. Kalibracja (wymaga UE): build Development fixture'u z etapu 1, uruchomiony z CSV Profiler (`CsvProfile Start/Stop` albo flaga startowa; flagi sprawdź w instalacji). Realne nazwy kolumn wpisz do skilla i domyślnego mapowania. Bez UE: BLOKADA.
3. Skille: procedura pomiaru, gdzie leży CSV (`Saved/Profiling/CSV`, sprawdzić w instalacji) i PerfReportTool (ścieżkę sprawdzić w instalacji).

## Źródła
CSV: główna oficjalna strona EN nie została znaleziona (404). Użyj snippetu Epic https://dev.epicgames.com/community/snippets/9gGE/unreal-engine-add-a-custom-csv-stat oraz weryfikacji w instalacji. Insights: istniejący skill `ue-insights-profile`.

## Akceptacja
Testy zielone. Bez aktywnych progów w `project.yaml`, dopóki użytkownik ich nie wpisze. Wynik na sprzęcie użytkownika = NOT ASSESSED, dopóki nie ma realnego CSV z buildu Development lub Test (PIE się nie liczy).
