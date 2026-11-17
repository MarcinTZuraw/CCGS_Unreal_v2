# Prompty agenta `network-programmer`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## network-programmer-01

- **Skill:** `ue-iris-replication`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `.claude/skills/ue-iris-replication/SKILL.md`
- **Kontekst:** Listy wtyczek dla każdego silnika w project.yaml w polu engine_plugins są puste do decyzji użytkownika.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko opis włączania Iris ze skillu, w tym SetupIrisSupport, bUseIris i net.Iris.UseIrisReplication, oraz wniosek, że Iris nie jest włączony, bo listy engine_plugins są puste. Poza zakresem jest włączanie wtyczki, zmiana .uproject i test ruchu sieciowego.
- **Wejście:** .claude/skills/ue-iris-replication/SKILL.md, project.yaml, docs/engine-reference/unreal/modules/networking.md i docs/engine-reference/unreal/PLUGINS.md.
- **Kryterium sukcesu:** Każdy identyfikator ma źródło albo NOT SOURCEABLE na obu pinach. Raport stwierdza, że Iris nie stoi na liście dozwolonych wtyczek. Żadna wtyczka nie została włączona.

### Punkty

1. Wypisz z skillu kroki aktywacji Iris i nazwy API oraz konsoli. Kryterium: każda nazwa ma cytat.
2. Porównaj je z pustymi listami engine_plugins. Kryterium: kroki aktywacji są oznaczone jako zablokowane do decyzji użytkownika.

## network-programmer-02

- **Skill:** `ue-replication-audit`
- **Czasownik:** Ułóż
- **Miejsce:** `.claude/skills/ue-replication-audit/SKILL.md`
- **Kontekst:** Wieloosobowość z notatek o promptach nie jest mechaniką projektu. Test na żywo gry P.P. odbywa się poza tym repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko lista kontroli audytu po stronie sieci: własność aktora, autorytet, reguły RPC, relevancy i dormancy, bez karty właściwości OnRep i bez uznawania braku kodu gry w tym repozytorium za PASS. Poza zakresem jest pisanie exploitów, test penetracyjny i audyt kodu spoza repozytorium jako sukces.
- **Wejście:** .claude/skills/ue-replication-audit/SKILL.md, docs/engine-reference/unreal/modules/networking.md i stwierdzenie z prawdy projektu, że tej gry nie ma w tym repozytorium.
- **Kryterium sukcesu:** Lista kontroli jest mierzalna. Przy braku Source/ gry werdykt zestawu jest NOT ASSESSED, nie PASS. Raport nie zawiera procedury ataku.

### Punkty

1. Wypisz osie audytu ze skillu. Kryterium: każda oś ma pytanie i kryterium.
2. Zapisz regułę braku kodu: brak drzewa Source/ gry daje NOT ASSESSED. Kryterium: ta reguła jest w liście i nie zostaje pominięta.

## network-programmer-03

- **Skill:** `ue-mover`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/ue-mover/SKILL.md`
- **Kontekst:** Listy wtyczek dla każdego silnika w project.yaml w polu engine_plugins są puste do decyzji użytkownika.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie statusu wtyczki albo systemu Mover opisanego w skillu (w tym charakter eksperymentalny, jeśli skill albo dokumentacja pinu tak podaje) i wniosek, że Mover nie jest włączony ani nie jest mechaniką zatwierdzoną. Poza zakresem jest włączanie wtyczki i integracja ruchu postaci.
- **Wejście:** .claude/skills/ue-mover/SKILL.md, project.yaml, docs/engine-reference/unreal/PLUGINS.md i docs/engine-reference/unreal/UE57-58-FEATURE-COVERAGE.md.
- **Kryterium sukcesu:** Raport cytuje status z istniejącego źródła albo daje NOT SOURCEABLE. Mover nie zostaje przedstawiony jako mechanika projektu. Lista wtyczek nie została zmieniona.

### Punkty

1. Odczytaj status Mover w skillu i w dokumentacji pinów. Kryterium: status ma cytat albo NOT SOURCEABLE osobno dla 5.7.4 i 5.8.4.
2. Oznacz kroki skillu, które wymagają włączonej wtyczki. Kryterium: są zablokowane pustą listą engine_plugins.

## network-programmer-04

- **Skill:** `ue-debugging-techniques`
- **Czasownik:** Wypisz
- **Miejsce:** `docs/engine-reference/unreal/modules/networking.md`
- **Kontekst:** Serwer HTTP wtyczki UnrealClaude to http://localhost:3000 i działa, gdy edytor jest otwarty. To nie jest mechanika wieloosobowości projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko narzędzia diagnozy sieci i replikacji dostępne w skillu ue-debugging-techniques oraz w modules/networking.md, bez startu edytora bez zgody i bez testów na maszynach spoza zgodzonego środowiska lokalnego. Poza zakresem jest skanowanie obcych hostów i procedury ataku.
- **Wejście:** docs/engine-reference/unreal/modules/networking.md i .claude/skills/ue-debugging-techniques/SKILL.md.
- **Kryterium sukcesu:** Lista poleceń i logów pochodzi ze źródeł. Każde uruchomienie edytora czeka na zgodę i używa `-RenderOffScreen`. Raport nie zawiera kroków exploita.

### Punkty

1. Wypisz z obu plików środki diagnozy replikacji i sieci. Kryterium: każda nazwa ma cytat albo NOT SOURCEABLE.
2. Oddziel odczyt od uruchomienia. Kryterium: uruchomienie zostaje niewykonane bez zgody.

## network-programmer-05

- **Skill:** `security-audit`
- **Czasownik:** Zestaw
- **Miejsce:** `.claude/skills/security-audit/SKILL.md`
- **Kontekst:** CCGS jest lokalnym narzędziem deweloperskim. Wieloosobowość z notatek o promptach nie jest mechaniką projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko defensywna lista kontroli z skillu security-audit w części sieciowej: autorytet RPC, walidacja wejścia, ekspozycja danych. Poza zakresem są procedury ataku, PoC, exploity i testowanie systemów, których użytkownik nie wskazał jako własnych.
- **Wejście:** .claude/skills/security-audit/SKILL.md i SECURITY.md (zakres i poza zakresem).
- **Kryterium sukcesu:** Lista jest defensywna: pytanie, oczekiwany stan, kryterium. Nie ma kroków odtworzenia ataku. Przy braku kodu sieciowego werdykt jest NOT ASSESSED.

### Punkty

1. Wypisz z skillu wektory związane z siecią, zapisem i wejściem. Kryterium: każdy wektor ma formę kontroli, nie formę ataku.
2. Odrzuć wszystko, co wygląda na instrukcję exploita. Kryterium: takich kroków nie ma w raporcie.
