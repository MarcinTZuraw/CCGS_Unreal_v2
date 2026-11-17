# Prompty agenta `qa-lead`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## qa-lead-01

- **Skill:** `ue-headless-tests`
- **Czasownik:** Zestaw
- **Miejsce:** `tools/test_ue_headless_tests.py`
- **Kontekst:** Auto-approve zostaje wyłączone. Skrypty i kompilacja pytają użytkownika.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko słownik werdyktów w tools/test_ue_headless_tests.py i w skillu ue-headless-tests: PASS, FAIL, CRASH, TIMEOUT, NO_TESTS, oraz reguła, że zestaw samych testów pominiętych to NO_TESTS, nie PASS. Poza zakresem jest start edytora i zmiana skryptu w kopii Desktop.
- **Wejście:** tools/test_ue_headless_tests.py, .claude/skills/ue-headless-tests/SKILL.md i fikstury w .claude/skills/ue-headless-tests/tests/fixtures, bez uruchamiania silnika.
- **Kryterium sukcesu:** Tabela werdyktów zgadza się z testami jednostkowymi w tools/test_ue_headless_tests.py, w tym all_skipped jako NO_TESTS. Raport nie startuje UnrealEditor. Flagi startu, jeśli wymienione, mają `-RenderOffScreen`, nie `-nullrhi`.

### Punkty

1. Wypisz przypadki z testu jednostkowego i oczekiwane werdykty. Kryterium: każdy przypadek ma cytat asercji.
2. Potwierdź regułę all_skipped i cut_off. Kryterium: żaden z tych przypadków nie jest opisany jako PASS.

## qa-lead-02

- **Skill:** `ue-automation-tests`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/ue-automation-tests/SKILL.md`
- **Kontekst:** Bramki i testy automatyczne ładują procedurę, gdy zadanie jej dotyczy. Nie dopisują faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko typy testów z skillu ue-automation-tests: Automation Spec, test prosty, CQTest, Functional i Gauntlet, oraz powiązanie z kryterium historyjki. Poza zakresem jest uruchomienie zestawu bez zgody i pisanie testu, który udaje mechanikę niezatwierdzoną w PROJECT_TRUTH.md.
- **Wejście:** .claude/skills/ue-automation-tests/SKILL.md, docs/engine-reference/unreal/VERSION.md i docs/TASK-CARD.md.
- **Kryterium sukcesu:** Lista typów ma prawdziwe nazwy ram i warunek dowodu. Uruchomienie zostaje niewykonane bez zgody. W opisie startu jest `-RenderOffScreen`, nie `-nullrhi`.

### Punkty

1. Wypisz typy testów i kiedy skill każe ich użyć. Kryterium: każdy typ ma cytat.
2. Przypisz typ do kryterium akceptacji historyjki, bez wymyślania historyjki. Kryterium: brak karty daje przykład powiązania, nie fakt o grze.

## qa-lead-03

- **Skill:** `test-flakiness`
- **Czasownik:** Ułóż
- **Miejsce:** `.claude/skills/test-flakiness/SKILL.md`
- **Kontekst:** Nieudany punkt startuje od nowa. Następny punkt czeka. Błąd jest odczytany, naprawiony i zapisany w notatce zespołu dopiero gdy naprawa jest w zakresie.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko procedura rozpoznania testu niestabilnego i kwarantanny z skillu test-flakiness, oparta o logi, które już są. Poza zakresem jest oznaczanie nieistniejących testów, zmiana CI bez zgody i kasowanie logów.
- **Wejście:** .claude/skills/test-flakiness/SKILL.md. Wejściem są istniejące logi, jeśli użytkownik je wskaże; brak logów daje NOT ASSESSED.
- **Kryterium sukcesu:** Procedura ma próg, krok kwarantanny i warunek braku logów. Ten przebieg nic nie oznacza w CI, gdy logów nie ma.

### Punkty

1. Wypisz z skillu sposób liczenia niestabilności i rekomendację kwarantanny. Kryterium: próg pochodzi ze skillu, nie z domysłu.
2. Zapisz werdykt przy braku logów. Kryterium: jest NOT ASSESSED, nie FAIL i nie kwarantanna pustego zestawu.

## qa-lead-04

- **Skill:** `soak-test`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/soak-test/SKILL.md`
- **Kontekst:** Liczba wymaga istniejącego pomiaru. Brak zatwierdzonego budżetu nie jest uzupełniany domyślnymi 60 klatkami.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko oznaczenie wymaganych wejść skillu soak-test (build, czas, metryki, pin silnika) zanim werdykt będzie inny niż NOT ASSESSED. Poza zakresem jest uruchomienie soak bez zgody i ustalanie budżetu.
- **Wejście:** .claude/skills/soak-test/SKILL.md i tools/PERF_CSV_CHECK.md.
- **Kryterium sukcesu:** Lista wejść jest kompletna względem skillu. Brak któregokolwiek wymaganego wejścia daje NOT ASSESSED. Uruchomienie nie nastąpiło.

### Punkty

1. Wypisz wejścia i minimalny czas albo warunek ze skillu. Kryterium: każda pozycja ma cytat.
2. Oznacz, które wejścia dziś nie istnieją w repozytorium zestawu. Kryterium: te braki blokują werdykt PASS.

## qa-lead-05

- **Skill:** `qa-plan`
- **Czasownik:** Sporządź
- **Miejsce:** `.claude/skills/qa-plan/SKILL.md`
- **Kontekst:** Dział jakości prowadzi testy, błędy, regresję i stabilność. Test na żywo gry P.P. odbywa się poza tym repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko szkielet planu QA dla obu pinów 5.7.4 i 5.8.4 według skillu qa-plan, bez uruchamiania testów na żywo P.P. i bez wpisywania planu jako faktu do PROJECT_TRUTH.md. Poza zakresem jest start edytora i zatwierdzanie prawdy projektu.
- **Wejście:** .claude/skills/qa-plan/SKILL.md, production/team/departments.json i PROJECT_TRUTH.md.
- **Kryterium sukcesu:** Szkielet ma sekcje na oba piny, bramkę dymną, regresję, soak i warunek zgody na skrypt. Nie zawiera scenariuszy, które wymagają assetów P.P. Plan nie zostaje wpisany do prawdy projektu.

### Punkty

1. Wypisz sekcje wymagane przez skill. Kryterium: każda sekcja ma właściciela roli QA.
2. Dodaj wstrzymanie testów bezokienkowych do zgody i do flagi `-RenderOffScreen`. Kryterium: te warunki są w szkielecie.
