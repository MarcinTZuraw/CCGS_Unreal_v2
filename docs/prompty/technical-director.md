# Prompty agenta `technical-director`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## technical-director-01

- **Skill:** `setup-engine`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `project.yaml`
- **Kontekst:** Dwa w pełni wspierane silniki to Unreal Engine 5.7.4 i Unreal Engine 5.8.4. Projekt wybiera jedną linię w project.yaml. Ścieżki instalacji silnika nie są zapisane w repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko spójność project.yaml, docs/engine-reference/unreal/VERSION.md i skillu setup-engine: jedna wybrana linia 5.7 albo 5.8, oba piny wspierane, brak ścieżki instalacji w repozytorium. Poza zakresem jest zmiana pinu, zapis ścieżki do repozytorium i zatwierdzanie PROJECT_TRUTH.md.
- **Wejście:** project.yaml, docs/engine-reference/unreal/VERSION.md, docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md, tools/ue_engine_path.py i .claude/skills/setup-engine/SKILL.md.
- **Kryterium sukcesu:** Raport cytuje engine.version, oba piny i zakaz ścieżki w repozytorium. Rozjazd między plikami jest listą. Żadna ścieżka instalacji nie zostaje wpisana do pliku repozytorium, a prawda projektu nie jest zatwierdzana.

### Punkty

1. Odczytaj engine.version i komentarze o pinach w project.yaml oraz VERSION.md. Kryterium: wartości są cytowane.
2. Potwierdź, że tools/ue_engine_path.py nie wymaga ścieżki w repozytorium. Kryterium: ten wniosek ma źródło w pliku albo w komentarzu project.yaml.

## technical-director-02

- **Skill:** `architecture-review`
- **Czasownik:** Sporządź
- **Miejsce:** `.claude/skills/architecture-review/SKILL.md`
- **Kontekst:** Tylko dyrekcja edytuje PROJECT_TRUTH.md i production/truth/. Agenci nie zatwierdzają prawdy projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko kryteria przeglądu architektury z skillu architecture-review, bez zatwierdzania PROJECT_TRUTH.md i bez wpisywania wyniku przeglądu jako faktu projektu. Poza zakresem jest zmiana approval.json i ogłaszanie architektury gry za zbudowaną.
- **Wejście:** .claude/skills/architecture-review/SKILL.md, PROJECT_TRUTH.md i production/truth/README.md.
- **Kryterium sukcesu:** Lista kryteriów ma werdykty PASS, CONCERNS, FAIL, NOT ASSESSED. Wynik nie zmienia prawdy projektu ani skrótu. Brak architektury gry w zestawie daje NOT ASSESSED, nie PASS.

### Punkty

1. Wypisz osie przeglądu ze skillu. Kryterium: każda oś ma kryterium.
2. Zapisz zakaz zatwierdzania prawdy projektu tym przeglądem. Kryterium: zakaz jest wprost i approval.json zostaje nietknięty.

## technical-director-03

- **Skill:** `architecture-decision`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/architecture-decision/SKILL.md`
- **Kontekst:** Dziennik, raport i propozycja w luce nie są prawdą, dopóki dyrekcja nie wpisze ich do PROJECT_TRUTH.md i nie zatwierdzi skrótu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko format decyzji architektonicznej z skillu architecture-decision i miejsce jej zapisu, bez przenoszenia decyzji do PROJECT_TRUTH.md. Poza zakresem jest zatwierdzenie skrótu i zmiana pinu silnika tym dokumentem.
- **Wejście:** .claude/skills/architecture-decision/SKILL.md, production/gaps/_TEMPLATE.md i PROJECT_TRUTH.md.
- **Kryterium sukcesu:** Szablon decyzji ma pola skillu i zdanie, że decyzja nie staje się prawdą projektu bez dyrekcji. Ten prompt nie edytuje PROJECT_TRUTH.md ani approval.json.

### Punkty

1. Wypisz pola ADR albo karty decyzji ze skillu. Kryterium: lista pochodzi ze skillu.
2. Oznacz granicę prawdy projektu. Kryterium: w szablonie jest to zdanie i nie zostaje pominięte.

## technical-director-04

- **Skill:** `create-architecture`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/create-architecture/SKILL.md`
- **Kontekst:** Listy wtyczek engine_plugins są puste do decyzji użytkownika. Żadna z mechanik działu rozgrywki nie jest opisana jako zbudowana.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie w skillu create-architecture kroków, które przedstawiałyby wtyczki, GAS, Iris, Python w edytorze albo mechaniki gry jako już zbudowane albo już włączone. Poza zakresem jest rysowanie pełnej architektury gry i dopisywanie faktów.
- **Wejście:** .claude/skills/create-architecture/SKILL.md, project.yaml i PROJECT_TRUTH.md.
- **Kryterium sukcesu:** Każdy krok skillu ma adnotację: wolny przy obecnym stanie / zablokowany pustą listą wtyczek / wymagałby faktu, którego nie ma. Dokument architektury nie powstaje w tym prompcie jako fakt projektu.

### Punkty

1. Wypisz kroki skillu. Kryterium: lista jest kompletna względem pliku.
2. Oznacz kroki sprzeczne z pustymi listami wtyczek albo z niezatwierdzonymi mechanikami. Kryterium: te kroki nie są polecone do wykonania teraz.

## technical-director-05

- **Skill:** `ue-platform-targets`
- **Czasownik:** Porównaj
- **Miejsce:** `.claude/skills/ue-platform-targets/SKILL.md`
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Projekt wybiera jedną linię w project.yaml.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko porównanie wymagań platform i profili urządzeń z skillu ue-platform-targets, w tym zapis o celach Windows ARM64 albo ARM64EC na 5.8, z dokumentacją pinów. Poza zakresem jest dodawanie platformy do projektu, ustawianie AutoSDK i zapis ścieżek SDK do repozytorium.
- **Wejście:** .claude/skills/ue-platform-targets/SKILL.md, docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md i docs/engine-reference/unreal/UE57-58-FEATURE-COVERAGE.md.
- **Kryterium sukcesu:** Tabela platform ma pin i źródło albo NOT SOURCEABLE. Żadna platforma nie zostaje dodana. Ścieżka SDK nie trafia do repozytorium.

### Punkty

1. Wypisz platformy i profile z skillu. Kryterium: każda pozycja ma pin.
2. Oznacz elementy tylko dla 5.8.4, których nie wolno zakładać na linii 5.7. Kryterium: taki element jest oddzielony w tabeli.
