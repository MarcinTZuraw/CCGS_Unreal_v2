# Etap 4 — Proweniencja i licencje Content/ i SourceArt/
> Część planu `PLAN_ROZWOJU_AAA_UE_5_7_4.md` (katalog główny CCGS). Obowiązują reguły R1–R8 i izolacja z pkt 1 planu: pracuj w `D:\_SCRATCH_AI\CCGS_AAA_20261107\work\`, synchronizuj na pulpit tylko przy zgodnym SHA z `BASELINE_MANIFEST.json`, bez git add/commit/reset/stash, bez `tools/wgl.py`, bez E:/I:/P.P./local bridge/ProPostacie. Werdykty i kody wyjścia: 0 PASS, 1 FAIL, 2 błąd użycia, 3 NOT ASSESSED. Każdy brak danych = BLOKADA konkretnego testu, nigdy PASS.

## Fakty
`tools/third_party_check.py` (66 linii) sprawdza tylko `Plugins/*` i `Source/ThirdParty/*`. Tego zachowania NIE zmieniamy. Dodajemy osobny tryb. Dla CCGS obowiązuje zasada użytkownika: zasoby Daz offline są dopuszczone pod kontrolą Interactive Licence. Zakazu z ProPostacie NIE przenosimy.

## Pliki
- Zmień: `tools/third_party_check.py` (nowa flaga `--assets`), `tools/test_third_party_check.py` (nowe testy; istniejące muszą przejść bez zmian).
- Utwórz: `docs/ASSET_PROVENANCE.csv` (sam nagłówek, bez wymyślonych wpisów), skill-odsyłacz w `.claude/skills/ue-asset-pipeline/SKILL.md` (sekcja Provenance).

## Kontrakt manifestu `docs/ASSET_PROVENANCE.csv` (UTF-8, przecinki)
Kolumny: `path_prefix,source,licence,licence_ref,interactive_licence,notes`
- `path_prefix`: względny, z ukośnikami `/`, np. `Content/Characters/Goliat/`. Wygrywa najdłuższy pasujący prefiks.
- `licence`: wymagana, niepusta (np. `own`, `CC0`, `Daz-Standard`, `Daz-Interactive`).
- `licence_ref`: ścieżka do pliku licencji/faktury albo URL. Wymagana, gdy licence ≠ `own`.
- `interactive_licence`: `yes`/`no`. Gdy `source` zawiera `Daz`, musi być `yes`, inaczej FAIL (zgodnie z zasadą CCGS).

## Zachowanie `--assets`
Skanuje `Content/**/*.uasset`, `Content/**/*.umap` oraz wszystkie pliki w `SourceArt/**`. Każdy plik bez pasującego prefiksu to naruszenie. Wiersz z błędem kontraktu to naruszenie. Brak `Content/` i `SourceArt/` = OK (nic do sprawdzenia). Brak manifestu przy istniejących zasobach = naruszenie. Kody 0/1/2 jak dotąd. Tylko stdlib.

## Testy (RED, potem GREEN; tymczasowe katalogi przez `tempfile`)
1. Zasób bez wpisu daje 1. 2. Zasób z wpisem `own` daje 0. 3. `licence` ≠ own bez `licence_ref` daje 1. 4. `source=Daz` z `interactive_licence=no` daje 1. 5. Najdłuższy prefiks wygrywa. 6. Brak manifestu przy zasobach daje 1. 7. Bez flagi `--assets` zachowanie identyczne jak przed etapem (stare testy zielone).

## Akceptacja
Wszystko bez UE. Uruchomienie na prawdziwych katalogach P.P. tylko na osobne zlecenie i tylko do odczytu (raport). Wpisów licencji nie wymyślamy: wypełnia je użytkownik.
