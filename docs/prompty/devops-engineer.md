# Prompty agenta `devops-engineer`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## devops-engineer-01

- **Skill:** `ue-headless-tests`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `.claude/skills/ue-headless-tests/scripts/run_tests.py`
- **Kontekst:** Zapis skillu headless mówi, że -nullrhi wywala edytor 5.7.4 komunikatem Null assigned to TNotNull, nawet na pustym projekcie.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko flagi w skrypcie run_tests.py i w skillu ue-headless-tests: czy obie linie 5.7.4 i 5.8.4 dostają `-RenderOffScreen`, czy gdziekolwiek zostaje `-nullrhi`, oraz czy przy teście dźwięku pojawia się `-nosound` zamiast `-muteaudio`. Poza zakresem jest uruchomienie edytora, zmiana skryptu w repozytorium Desktop i używanie `-nullrhi` „dla próby”.
- **Wejście:** Plik run_tests.py, .claude/skills/ue-headless-tests/SKILL.md i tools/test_ue_headless_tests.py. Silnik nie startuje.
- **Kryterium sukcesu:** Raport cytuje każdą linię z `-nullrhi`, `-RenderOffScreen`, `-nosound` i `-muteaudio`. Dla 5.7.4 i 5.8.4 podaje, czy flaga jest zgodna z zasadą. Rozjazd jest oznaczony jako dotyczy, nie jest cicho poprawiany w tym prompcie w kopii Desktop.

### Punkty

1. Wyszukaj w skrypcie i w skillu flagi `-nullrhi` oraz `-RenderOffScreen`. Kryterium: każda obecność ma ścieżkę i numer linii albo cytat.
2. Sprawdź gałąź 5.8 bez `--render`. Kryterium: jeśli skrypt nadal wybiera `-nullrhi`, werdykt jest CONCERNS albo FAIL względem zasady, nie PASS.
3. Sprawdź `-nosound` i `-muteaudio`. Kryterium: przy teście dźwięku brak `-muteaudio` albo obecność `-nosound` jest oznaczona.

## devops-engineer-02

- **Skill:** `toolchain-check`
- **Czasownik:** Sporządź
- **Miejsce:** `production/toolchain.json`
- **Kontekst:** Ścieżki instalacji silnika nie są zapisane w repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko odczyt konfiguracji toolchainu i raport braków: nieprzypisane kategorie, niepotwierdzone logowania, agenci bez programu. Poza zakresem jest instalacja programów, potwierdzanie logowania za użytkownika i wpisywanie ścieżek silnika do repozytorium.
- **Wejście:** production/toolchain.json, docs/TOOLCHAIN.md, tools/toolchain.py i skill toolchain-check. Wpisy z poza repozytorium nie są zgadywane.
- **Kryterium sukcesu:** Raport ma listę kategorii z werdyktem komplet / brak / NOT ASSESSED. Żaden instalator nie został uruchomiony. Ścieżka silnika nie trafia do pliku w repozytorium.

### Punkty

1. Odczytaj production/toolchain.json i porównaj z kategoriami opisanymi w docs/TOOLCHAIN.md. Kryterium: każda kategoria ma werdykt i źródło.
2. Oznacz wpisy, których nie da się potwierdzić bez logowania albo bez maszyny użytkownika. Kryterium: taki wpis jest NOT ASSESSED, nie FAIL z domysłu.

## devops-engineer-03

- **Skill:** `ue-build-package`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/ue-build-package/SKILL.md`
- **Kontekst:** Skrypty i kompilacja Live Coding pytają użytkownika. Auto-approve zostaje wyłączone.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko spis komend UBT, UAT BuildCookRun, pakowania pak/IoStore i incremental cook z skillu, z punktami w których start czeka na zgodę na skrypt, osobno dla pinu 5.7.4 i 5.8.4. Poza zakresem jest uruchomienie budowania, cooka, pakowania i Live Coding.
- **Wejście:** Skill ue-build-package, tools/ue_engine_path.py i project.yaml (linia silnika, bez ścieżki instalacji).
- **Kryterium sukcesu:** Lista komend jest przypisana do pinu. Przy każdej komendzie jest jasne: czeka na zgodę albo jest tylko odczytem. Żadna komenda budująca nie została wykonana.

### Punkty

1. Wypisz z skillu kroki build, cook i package. Kryterium: każdy krok ma nazwę narzędzia (UBT albo UAT) i pin.
2. Oznacz kroki, które uruchamiają proces silnika albo Live Coding. Kryterium: te kroki mają warunek zgody i w tym prompcie pozostają niewykonane.
3. Dodaj flagi bezokienkowe, jeśli skill opisuje start edytora albo commandletu. Kryterium: w opisie jest `-RenderOffScreen`, a nie `-nullrhi`.

## devops-engineer-04

- **Skill:** `safe-delete`
- **Czasownik:** Potwierdź
- **Miejsce:** `.claude/skills/safe-delete/SKILL.md`
- **Kontekst:** Alarm kasowania nie jest wykonywany.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko procedura skillu safe-delete: przeniesienie do _DO_USUNIECIA/ z manifestem, bez trwałego usunięcia i bez kosza. Poza zakresem jest kasowanie plików, opróżnianie katalogu i wykonywanie kroku, na który nie ma zgody.
- **Wejście:** Skill safe-delete oraz informacja, czy katalog _DO_USUNIECIA/ w ogóle istnieje w kopii roboczej. Ten prompt nic z niego nie usuwa.
- **Kryterium sukcesu:** Werdykt potwierdza, że skill przenosi zamiast kasować, a trwałe usunięcie zostaje wyłącznie po stronie użytkownika. W tym przebiegu nie usunięto żadnego pliku.

### Punkty

1. Odczytaj z skillu ścieżkę docelową i wymóg manifestu. Kryterium: cytat zawiera _DO_USUNIECIA/ i manifest.
2. Wypisz, co skill zostawia użytkownikowi (kosz, trwałe usunięcie). Kryterium: te kroki są oznaczone jako zakazane dla agenta.
3. Zatrzymaj się przed każdym przeniesieniem, jeśli nie było zgody. Kryterium: brak zgody zostaje brakiem zmiany na dysku.

## devops-engineer-05

- **Skill:** `ue-source-control`
- **Czasownik:** Sprawdź
- **Miejsce:** `.gitignore`
- **Kontekst:** Binariów nie ma w tym repozytorium zestawu, a kopia 1:1 nie leży w tym repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko odczyt .gitignore i .gitattributes pod kątem reguł Git LFS, ignorowania binariów Unreal i typowych katalogów silnika opisanych w skillu ue-source-control. Poza zakresem jest zmiana hooków, push, commit i konfiguracja Perforce.
- **Wejście:** .gitignore, .gitattributes i .claude/skills/ue-source-control/SKILL.md.
- **Kryterium sukcesu:** Raport zestawia reguły oczekiwane przez skill z liniami, które już są w obu plikach. Braki są listą, nie cichą edycją. Żaden commit ani push nie powstał.

### Punkty

1. Wypisz z skillu wymagane wzorce ignore i LFS. Kryterium: lista pochodzi ze skillu.
2. Porównaj je z .gitignore i .gitattributes. Kryterium: każdy wzorzec ma status jest / brak / nie dotyczy.
