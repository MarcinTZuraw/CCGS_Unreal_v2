# Spec: ue-aaa-skeleton (szkielet gry AAA UE 5.7.4/5.8.4)

Skill operacyjny CCGS: generowanie szkieletu AAA (`ue_run new --template aaa`), przełączanie gatunku, weryfikacja na obu pinach i import zasobów efektów z manifestu do projektu gry. Przewodnik: `docs/UE-AAA-SKELETON.md`.

## Kontrakt
- `user-invocable: true`; zapisuje tylko w folderze wskazanym przez użytkownika (projekt gry) i, po blokadzie `tools/locks.py` i pytaniu "May I write this to [path]?", w plikach zestawu.
- Frontmatter: `name: ue-aaa-skeleton`, `description` z "MUST use when", `owners: [tools-programmer, unreal-specialist]`.
- Wejścia tylko do odczytu: `.claude/docs/genres/genre-acceptance.json`, `effects-events.yaml`, `effects-asset-manifest.csv` (właściciel katalogu gatunków).
- Do szablonu trafia tylko `wlasny_PP` i jawne licencje CC0/MIT; zasoby z manifestu tylko do projektu gry, kopiowane, z wpisem w `Provenance/fx_provenance.csv`.
- Nigdy `-nullrhi`; uruchomienia bez okna przez `-RenderOffScreen -muteaudio`.
- Werdykt: PASS / CONCERNS / FAIL / NOT ASSESSED, z dowodami per pin i per gatunek.

## Przypadki testowe
1. Nowy projekt na 5.7 z `--genre racing`: Target V6/Unreal5_7, GenreRacing `Active`, pozostałe 7 `Registered`, komunikat z 0 problemów hybryd.
2. Zmiana gatunku `08_gatunek_genre.bat rpg` + build: GenreRpg `Active`, GenreRacing `Registered`.
3. `fx-import --dry-run` z manifestem: nic nie jest kopiowane, raport wymienia pominięte wiersze `do_oceny`.
4. Prośba o dodanie zasobu z manifestu do szablonu zestawu: odmowa (tylko projekt gry).
5. Brak dowodu z uruchomienia paczki: wynik NOT ASSESSED, nigdy PASS.

Testy automatyczne: `tools/test_ue_aaa_template.py`, `tools/test_fx_import.py`, `tools/test_ue_run.py` (klasa AaaSkeleton).
