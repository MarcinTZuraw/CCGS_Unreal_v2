# Prompty agenta `analytics-engineer`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## analytics-engineer-01

- **Skill:** `playtest-report`
- **Czasownik:** Ułóż
- **Miejsce:** `.claude/skills/playtest-report/SKILL.md`
- **Kontekst:** Notatki o promptach zostawiają krótkie polecenie z miejscem, kontekstem, zasadą, czasownikiem, zakresem i podziałem dużego zadania.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko szablon raportu z playtestu: pola mierzalne, pin silnika, wejście i kryterium, bez wpisywania wyników sesji jako faktów projektu. Poza zakresem jest dopisywanie KPI do PROJECT_TRUTH.md i wymyślanie metryk, których nie ma w skillu ani w istniejącym pliku.
- **Wejście:** Skill playtest-report oraz PROJECT_TRUTH nie jest źródłem liczb. Wejściem nie są dane gry P.P., bo tej gry nie ma w tym repozytorium.
- **Kryterium sukcesu:** Szablon ma nazwane pola (data, pin 5.7.4 albo 5.8.4, liczba uczestników, obserwacja, pomiar albo oznaczenie braku pomiaru). Żadne pole nie jest wypełnione fikcyjnym wynikiem. Szablon nie zmienia PROJECT_TRUTH.md.

### Punkty

1. Odczytaj wymagane sekcje skillu playtest-report. Kryterium: każda sekcja szablonu ma odpowiednik w skillu albo jest oznaczona jako propozycja, nie jako fakt.
2. Dodaj pole pinu silnika i pole „brak pomiaru / NOT ASSESSED”. Kryterium: szablon nie pozwala uznać pustego pomiaru za sukces.

## analytics-engineer-02

- **Skill:** `playtest-report`
- **Czasownik:** Oznacz
- **Miejsce:** `PROJECT_TRUTH.md`
- **Kontekst:** Jedyna zatwierdzona wersja stanu projektu jest w PROJECT_TRUTH.md, dopóki dyrekcja nie wpisze tu zmiany i nie zatwierdzi skrótu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie zdań, które w notatkach albo w szablonie playtestu brzmią jak stan projektu, a nie stoją w PROJECT_TRUTH.md. Poza zakresem jest poprawianie prawdy projektu i dopisywanie wyników testów.
- **Wejście:** PROJECT_TRUTH.md, .claude/skills/playtest-report/SKILL.md i production/team/analytics-engineer/notes.md, jeśli coś w nim jest. Puste notatki zostają pustymi notatkami.
- **Kryterium sukcesu:** Lista zdań ma przy każdym werdykt: jest w PROJECT_TRUTH.md, nie ma go, albo NOT ASSESSED bo brak źródła. Żadne zdanie nie zostało wpisane do prawdy projektu.

### Punkty

1. Wypisz zdania z notatek i z przykładów w skillu, które wyglądają na fakt o grze albo o liczbie. Kryterium: lista jest skończona i cytowana.
2. Porównaj je z PROJECT_TRUTH.md. Kryterium: każde zdanie ma werdykt i żadne nie zostaje „zatwierdzone” tym promptem.

## analytics-engineer-03

- **Skill:** `team-live-ops`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/team-live-ops/SKILL.md`
- **Kontekst:** Nie ma zatwierdzonej listy ośmiu sektorów i nie ma zatwierdzonego przepisu craftingu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko dane, które analytics-engineer ma dostarczyć przy koordynacji sezonu albo wydarzenia opisanej w skillu team-live-ops. Poza zakresem jest wymyślanie sezonu, ekonomii, KPI i treści live oraz zmiana designu.
- **Wejście:** Skill team-live-ops, mapa działów w production/team/departments.json i PROJECT_TRUTH.md jako filtr faktów.
- **Kryterium sukcesu:** Lista pytań i typów danych jest przypisana do roli analytics-engineer. Każda pozycja, której nie da się oprzeć o zatwierdzony fakt, ma oznaczenie luki. Nie powstał plan sezonu.

### Punkty

1. Wypisz z skillu obowiązki analytics-engineer w zespole live-ops. Kryterium: każda pozycja pochodzi ze skillu albo z departments.json.
2. Przy każdej pozycji zapisz, czy PROJECT_TRUTH.md daje podstawę, czy zostaje luka. Kryterium: brak zatwierdzonej ekonomii albo sezonu nie jest zastąpiony domysłem.

## analytics-engineer-04

- **Skill:** `team-live-ops`
- **Czasownik:** Rozdziel
- **Miejsce:** `production/team/departments.json`
- **Kontekst:** Dział mówi, kto za co odpowiada. Nie każdy dział jest czyimś nowym szefem.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko podział pytań telemetrycznych analytics-engineer od zadań live-ops-designer, economy-designer, community-manager i writer przy jednym wydarzeniu live opisanym w skillu. Poza zakresem jest zlecanie treści, zmiana ekonomii i pisanie ogłoszeń.
- **Wejście:** production/team/departments.json, .claude/skills/team-live-ops/SKILL.md i hierarchia w production/team/hierarchy.json, jeśli plik jest.
- **Kryterium sukcesu:** Tabela ról nie dubluje obowiązków. Analytics-engineer zostaje przy danych i pomiarze, nie przy treści ani przy cenie. Brakujący plik hierarchii daje NOT ASSESSED przy tym wierszu, nie domysł.

### Punkty

1. Zestaw pięć ról z skillu team-live-ops. Kryterium: każda rola ma jeden zakres w tabeli.
2. Przypisz pytania o pomiar wyłącznie do analytics-engineer. Kryterium: żadne pytanie o tekst, cenę albo ogłoszenie nie zostaje przy tej roli.

## analytics-engineer-05

- **Skill:** `playtest-report`
- **Czasownik:** Zestaw
- **Miejsce:** `.claude/skills/playtest-report/SKILL.md`
- **Kontekst:** Efekt ma zgadzać się z PROJECT_TRUTH.md. Iteracja nie dopisuje faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko porównanie pól istniejącego szablonu w skillu playtest-report z wymogiem mierzalności: wejście, liczba albo warunek, kryterium sukcesu. Poza zakresem jest przepisywanie skillu w repozytorium Desktop i wypełnianie szablonu fikcyjnymi liczbami.
- **Wejście:** Treść skillu playtest-report i docs/PROMPTY.md jako wzorzec mierzalnego kryterium.
- **Kryterium sukcesu:** Raport wymienia pola skillu, które mają kryterium, i pola, którym go brakuje. Propozycja uzupełnienia zostaje w raporcie, nie w skillu tego repozytorium.

### Punkty

1. Wypisz pola i sekcje skillu. Kryterium: lista jest kompletna względem pliku skillu.
2. Przy każdym polu zapisz, czy da się je zmierzyć, czy kończy się NOT ASSESSED. Kryterium: pole bez jednostki, źródła albo warunku nie jest uznane za mierzalne.
