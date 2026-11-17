# Prompty agenta `qa-tester`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## qa-tester-01

- **Skill:** `smoke-check`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/smoke-check/SKILL.md`
- **Kontekst:** Nieudany punkt startuje od nowa. Następny punkt czeka. Zmiana czeka na potwierdzenie.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko bramka dymna z skillu smoke-check: co wchodzi w zestaw krytyczny, kiedy build nie jest gotowy do QA, i że uruchomienie czeka na zgodę. Poza zakresem jest start zestawu bez zgody i uznanie pustego zestawu za PASS.
- **Wejście:** .claude/skills/smoke-check/SKILL.md i .claude/skills/ue-headless-tests/SKILL.md jako sposób uruchomienia, bez startu silnika.
- **Kryterium sukcesu:** Lista kroków bramki ma warunek niegotowości. Pusty zestaw nie jest PASS. Start bez zgody nie następuje. W opisie jest `-RenderOffScreen`, nie `-nullrhi`.

### Punkty

1. Wypisz z skillu kroki bramki i warunek negatywny. Kryterium: warunek niegotowości jest cytowany.
2. Oznacz uruchomienie jako czekające na zgodę. Kryterium: ten przebieg nie startuje edytora.

## qa-tester-02

- **Skill:** `bug-report`
- **Czasownik:** Ułóż
- **Miejsce:** `.claude/skills/bug-report/SKILL.md`
- **Kontekst:** WuGieL opisuje defekt i podaje dokładnie cztery propozycje naprawy, ale tester QA zostaje przy zgłoszeniu błędu działu jakości. Propozycja nie jest łatą i nie jest faktem.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko szablon zgłoszenia z skillu bug-report: kroki, pin silnika 5.7.4 albo 5.8.4, log, oczekiwany stan, stan stwierdzony. Poza zakresem jest wpisywanie fikcyjnego defektu jako faktu projektu i edycja kodu.
- **Wejście:** .claude/skills/bug-report/SKILL.md i docs/TASK-CARD.md, jeśli dotyczy pól zgłoszenia.
- **Kryterium sukcesu:** Szablon ma pola mierzalne i pole pinu. Żadne pole nie jest wypełnione wymyślonym defektem. Szablon nie zmienia PROJECT_TRUTH.md.

### Punkty

1. Wypisz wymagane pola skillu. Kryterium: każde pole ma opis, czym je wypełnić.
2. Dodaj pole pinu silnika i pole załącznika logu. Kryterium: zgłoszenie bez pinu jest niekompletne, nie „done”.

## qa-tester-03

- **Skill:** `ue-headless-tests`
- **Czasownik:** Potwierdź
- **Miejsce:** `.claude/skills/ue-headless-tests/SKILL.md`
- **Kontekst:** Auto-approve zostaje wyłączone. Skrypty pytają użytkownika.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko potwierdzenie, że uruchomienie testów bezokienkowych czeka na zgodę, że każda linia silnika dostaje osobny werdykt JSON i że start używa `-RenderOffScreen`, nigdy `-nullrhi`. Poza zakresem jest start edytora i zmiana runnera w kopii Desktop.
- **Wejście:** .claude/skills/ue-headless-tests/SKILL.md i .claude/skills/ue-headless-tests/scripts/run_tests.py, bez wykonania runnera wobec projektu gry.
- **Kryterium sukcesu:** Werdykt cytuje zgodę, jeden JSON na pin oraz zakaz `-nullrhi`. Runner nie został uruchomiony wobec uproject gry.

### Punkty

1. Odczytaj w skillu format werdyktu. Kryterium: jest jeden wynik na 5.7.4 i jeden na 5.8.4, albo wyraźny warunek, gdy pin nie był odpalany.
2. Potwierdź flagę `-RenderOffScreen` i zakaz `-nullrhi` także na 5.8.4. Kryterium: rozjazd skryptu z zasadą jest oznaczony, nie ukryty.

## qa-tester-04

- **Skill:** `test-helpers`
- **Czasownik:** Zestaw
- **Miejsce:** `.claude/skills/test-helpers/SKILL.md`
- **Kontekst:** Agent C++ nie edytuje design/narrative/. Tester nie naprawia kodu źródłowego pod pozorem pomocy testowej.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko pomocnicze komendy, fikstury i ograniczenia z skillu test-helpers, których tester może użyć bez edycji Source/, Content/ i design/narrative/. Poza zakresem jest zmiana kodu gry i kasowanie fikstur.
- **Wejście:** .claude/skills/test-helpers/SKILL.md, production/team/boundaries.json i production/team/protected-paths.txt.
- **Kryterium sukcesu:** Lista pomocy jest oddzielona od edycji źródeł. Każda pomoc, która zapisywałaby plik, czeka na zgodę i na blokadę. Nic nie zostało skasowane.

### Punkty

1. Wypisz narzędzia i fikstury ze skillu. Kryterium: każda pozycja ma cytat.
2. Oznacz te, które wychodzą poza uprawnienia testera. Kryterium: są zakazane w tym prompcie.

## qa-tester-05

- **Skill:** `regression-suite`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/regression-suite/SKILL.md`
- **Kontekst:** Dział jakości odpowiada za regresję i stabilność. Brak zestawu nie jest sukcesem.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie, czego skill regression-suite wymaga, a czego nie ma jeszcze w drzewie production/qa albo w repozytorium zestawu, i zapisanie tego jako luki, nie jako PASS. Poza zakresem jest wymyślanie przypadków regresji gry P.P. i uruchamianie pustego zestawu jako sukcesu.
- **Wejście:** .claude/skills/regression-suite/SKILL.md oraz odczyt, czy w production/qa leżą jakieś pliki zestawu.
- **Kryterium sukcesu:** Raport stwierdza stan katalogu production/qa i nie uznaje braku zestawu za PASS. Propozycja luki nie zostaje wpisana do PROJECT_TRUTH.md.

### Punkty

1. Wypisz wymagane artefakty skillu. Kryterium: lista pochodzi ze skillu.
2. Porównaj je z zawartością production/qa. Kryterium: brak plików daje lukę albo NOT ASSESSED, nie PASS.
