# Prompty agenta `ue-replication-specialist`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## ue-replication-specialist-01

- **Skill:** `ue-replication-audit`
- **Czasownik:** Sporządź
- **Miejsce:** `.claude/skills/ue-replication-audit/SKILL.md`
- **Kontekst:** Tej gry nie ma w tym repozytorium. Test na żywo odbywa się na tamtym komputerze. Ten plik nie dostaje z tej gry sektorów ani assetów.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko karta kontroli właściwości replikowanych z skillu ue-replication-audit: DOREPLIFETIME albo odpowiednik na pinie, funkcje OnRep, warunki replikacji i typ właściwości, bez osi RPC i relevancy rozpisanych osobno i bez uznawania braku kodu gry za PASS. Poza zakresem są exploity, włączanie Iris i kopiowanie gry P.P. do tego repozytorium.
- **Wejście:** .claude/skills/ue-replication-audit/SKILL.md, docs/engine-reference/unreal/modules/networking.md i PROJECT_TRUTH.md.
- **Kryterium sukcesu:** Lista kontroli jest mierzalna. Zbiorczy werdykt przy braku Source/ gry jest NOT ASSESSED. Raport nie zawiera procedury ataku i nie włącza wtyczek.

### Punkty

1. Wypisz osie audytu ze skillu. Kryterium: każda oś ma pytanie i kryterium.
2. Zapisz regułę braku kodu gry w zestawie. Kryterium: nie zostaje pominięta i nie daje PASS.

## ue-replication-specialist-02

- **Skill:** `ue-replication-audit`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/ue-replication-audit/SKILL.md`
- **Kontekst:** Listy wtyczek dla każdego silnika w project.yaml w polu engine_plugins są puste do decyzji użytkownika.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie w skillu ue-replication-audit miejsc, które zakładają włączone Iris, push model albo inny warunek sieciowy niewpisany na listę wtyczek. Poza zakresem jest włączanie Iris i zmiana .uproject.
- **Wejście:** .claude/skills/ue-replication-audit/SKILL.md, .claude/skills/ue-iris-replication/SKILL.md i project.yaml.
- **Kryterium sukcesu:** Każdy krok zależny od Iris albo od niezatwierdzonej wtyczki jest oznaczony jako zablokowany. Lista engine_plugins nie została zmieniona.

### Punkty

1. Wyszukaj w skillu wzmianki o Iris, push model i wymaganych wtyczkach. Kryterium: każde trafienie ma cytat.
2. Przypisz im status zablokowany przy pustej liście. Kryterium: żaden taki krok nie jest polecony do wykonania teraz.

## ue-replication-specialist-03

- **Skill:** `ue-iris-replication`
- **Czasownik:** Porównaj
- **Miejsce:** `docs/engine-reference/unreal/modules/networking.md`
- **Kontekst:** Skill Iris podaje status Beta na 5.7 i gotowość produkcyjną dla licencjobiorców według notatek 5.8. Listy wtyczek projektu są puste.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko porównanie statusu Iris na pinie 5.7.4 i na pinie 5.8.4 w skillu ue-iris-replication oraz w modules/networking.md, bez włączania wtyczki. Poza zakresem jest SetupIrisSupport w projekcie i test ruchu.
- **Wejście:** docs/engine-reference/unreal/modules/networking.md, .claude/skills/ue-iris-replication/SKILL.md, docs/engine-reference/unreal/PLUGINS.md i docs/engine-reference/unreal/UE57-58-FEATURE-COVERAGE.md.
- **Kryterium sukcesu:** Tabela statusu ma źródło albo NOT SOURCEABLE dla obu pinów. Wniosek nie włącza Iris. Rozjazd między skillem a dokumentacją jest listą.

### Punkty

1. Wypisz twierdzenia o statusie Iris z każdego źródła. Kryterium: każde ma pin i cytat.
2. Zatrzymaj się przed krokami aktywacji. Kryterium: te kroki są zablokowane pustą listą wtyczek.

## ue-replication-specialist-04

- **Skill:** `ue-iris-replication`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `.claude/skills/ue-iris-replication/SKILL.md`
- **Kontekst:** API albo zmienna konsoli, której nie da się potwierdzić w dokumentacji pinu albo w nagłówkach silnika, zostaje NOT SOURCEABLE i nie pochodzi z pamięci.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko weryfikacja identyfikatorów SetupIrisSupport, bUseIris i net.Iris.UseIrisReplication w dokumentacji zestawu i, po zgodzie, w nagłówkach silnika. Poza zakresem jest włączanie Iris, zgadywanie flag i zapis ścieżki silnika do repozytorium.
- **Wejście:** .claude/skills/ue-iris-replication/SKILL.md, docs/engine-reference/unreal/modules/networking.md i tools/ue_engine_path.py, bez startu edytora.
- **Kryterium sukcesu:** Każdy z trzech identyfikatorów ma POTWIERDZONY albo NOT SOURCEABLE na 5.7.4 i na 5.8.4. Brak zgody na odczyt nagłówków nie jest zastąpiony pamięcią. Iris nie zostaje włączony.

### Punkty

1. Szukaj trzech identyfikatorów w dokumentacji zestawu. Kryterium: każde wyszukanie ma wynik znaleziono albo nie znaleziono.
2. Jeśli dokumentacji nie starcza i nie ma zgody na nagłówki, zapisz NOT ASSESSED albo NOT SOURCEABLE. Kryterium: nie pojawia się pewny werdykt z pamięci.

## ue-replication-specialist-05

- **Skill:** `ue-replication-audit`
- **Czasownik:** Wypisz
- **Miejsce:** `PROJECT_TRUTH.md`
- **Kontekst:** P.P. to ta gra. Leży tylko na komputerze użytkownika. Tego projektu nie ma w tym repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko zasada werdyktu audytu replikacji, gdy w repozytorium zestawu nie ma Source/ ani Content/ tej gry: jak zapisać NOT ASSESSED i czego nie przenosić z komputera użytkownika. Poza zakresem jest kopiowanie gry P.P. do tego repozytorium i audyt na żywo udający PASS.
- **Wejście:** PROJECT_TRUTH.md, docs/PROMPTY.md i .claude/skills/ue-replication-audit/SKILL.md.
- **Kryterium sukcesu:** Tekst zasady jest jednoznaczny: brak drzewa gry w zestawie daje NOT ASSESSED. Prompt nie kopiuje plików P.P. i nie ogłasza audytu za zdany.

### Punkty

1. Zacytuj zdania o miejscu gry z PROJECT_TRUTH.md. Kryterium: cytat nie zawiera danych z poza zestawu.
2. Zapisz formę werdyktu audytu przy braku kodu. Kryterium: jest NOT ASSESSED i nie PASS.
