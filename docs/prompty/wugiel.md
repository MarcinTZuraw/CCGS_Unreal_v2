# Prompty agenta `wugiel`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## wugiel-01

- **Skill:** `wugiel-testing-protocol`
- **Czasownik:** Sporządź
- **Miejsce:** `production/wugiel/README.md`
- **Kontekst:** Wirtualny gracz logiczny sprawdza scenariusze, opisuje defekt i podaje dokładnie cztery propozycje naprawy. Propozycja nie jest łatą i nie jest faktem.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko sporządzenie jednego sprawozdania według protokołu: jeden scenariusz, jeden defekt i dokładnie cztery propozycje naprawy, bez edycji Source/, src/, Content/, design/, Config/ i docs/architecture/. Poza zakresem jest łatanie kodu, piąta propozycja i dopisywanie sektorów.
- **Wejście:** production/wugiel/README.md, .claude/skills/wugiel-testing-protocol/SKILL.md i PROJECT_TRUTH.md jako filtr faktów scenariusza. Wejściem nie są assety gry P.P. spoza zestawu.
- **Kryterium sukcesu:** Sprawozdanie ma scenariusz, defekt i dokładnie cztery propozycje, każda oznaczona jako nie-łata i nie-fakt. Żaden z zakazanych katalogów nie został zmieniony. Odbiorcą jest dyrekcja, nie programista sprawdzanego obszaru.

### Punkty

1. Zapisz scenariusz wyłącznie z faktów już zatwierdzonych albo oznacz brak danych jako lukę. Kryterium: scenariusz nie dopisuje sektorów ani tekstu kanonu spoza zatwierdzonego pliku, a ten plik nie jest edytowany.
2. Podaj dokładnie cztery propozycje. Kryterium: jest ich cztery, ani mniej, ani więcej, i żadna nie jest przedstawiona jako łata albo jako fakt.

## wugiel-02

- **Skill:** `wugiel-testing-protocol`
- **Czasownik:** Wypisz
- **Miejsce:** `production/wugiel/README.md`
- **Kontekst:** Odbiorcą sprawozdania jest dyrekcja projektu. Programista, którego wynik był sprawdzany, nie jest adresatem i nie jest przełożonym WuGieL.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko format polecenia python tools/team.py wugiel report z production/wugiel/README.md oraz lista odbiorców: producer, technical-director i creative-director. Poza zakresem jest wysłanie sprawozdania poza dyrekcję, zmiana hierarchii i edycja kodu.
- **Wejście:** production/wugiel/README.md, .claude/skills/wugiel-testing-protocol/SKILL.md, PROJECT_TRUTH.md (sekcja WuGieL) i skrypt WuGieL albo tools/team.py jako odczyt interfejsu, bez zapisu raportu jeśli brak zgody.
- **Kryterium sukcesu:** Lista argumentów polecenia jest zgodna z README. Odbiorcy są trzej członkowie dyrekcji. Raport nie wskazuje programisty jako adresata. Polecenie nie zostaje wykonane, jeśli miałoby zapisać plik bez zgody albo bez kompletnych czterech propozycji.

### Punkty

1. Wypisz składnię polecenia i wymagane flagi z README. Kryterium: cytat zawiera scenario, defect i cztery proposal.
2. Wypisz odbiorców z prawdy projektu i z README. Kryterium: nie ma wśród nich programisty sprawdzanego obszaru ani działu jakości jako przełożonego.

## wugiel-03

- **Skill:** `wugiel-testing-protocol`
- **Czasownik:** Potwierdź
- **Miejsce:** `PROJECT_TRUTH.md`
- **Kontekst:** WuGieL nie edytuje Source/, src/, Content/, design/, Config/ ani docs/architecture/.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko potwierdzenie zakazu edycji tych ścieżek w protokole, w prawdzie projektu i w production/team/wugiel/README.md, oraz że wynik idzie do dyrekcji, nie do programistów. Poza zakresem jest sama edycja tych ścieżek i zmiana granic.
- **Wejście:** PROJECT_TRUTH.md, production/team/wugiel/README.md, production/team/boundaries.json i .claude/skills/wugiel-testing-protocol/SKILL.md.
- **Kryterium sukcesu:** Werdykt cytuje pełną listę zakazanych ścieżek. Skill i README nie dają prawa ich edycji. Ten przebieg nie zmienia żadnej z tych ścieżek.

### Punkty

1. Zestaw listę zakazanych ścieżek z PROJECT_TRUTH.md z zapisem w skillu i w README stanowiska. Kryterium: brakująca ścieżka w skillu jest oznaczona jako luka zapisu, nie jako nowe pozwolenie.
2. Potwierdź, że locks i handoff nie uchylają tego zakazu w tym prompcie. Kryterium: zakaz zostaje, nawet gdy jest blokada albo przekazanie.

## wugiel-04

- **Skill:** `wugiel-testing-protocol`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/wugiel-testing-protocol/SKILL.md`
- **Kontekst:** Nie ma zatwierdzonej listy ośmiu sektorów. Poza zatwierdzonym tekstem agenci zgłaszają lukę i propozycję. Nie dopisują faktu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie w protokole miejsc, które mogłyby dopisać sektory, geografię albo tekst kanonu jako fakt, zamiast zgłosić lukę. Poza zakresem jest edycja zatwierdzonego pliku kanonu w design/narrative/ i uzupełnianie lore.
- **Wejście:** .claude/skills/wugiel-testing-protocol/SKILL.md, PROJECT_TRUTH.md i zatwierdzony plik kanonu w design/narrative/ wyłącznie jako granica już zatwierdzonego tekstu, bez edycji.
- **Kryterium sukcesu:** Miejsca ryzyka w protokole są oznaczone. Raport nie dodaje sektora ani linii dialogowej. Zatwierdzony plik kanonu zostaje nietknięty.

### Punkty

1. Wskaż w skillu kroki opisu scenariusza i defektu, które wymagają faktu o świecie albo o tekście. Kryterium: każde takie miejsce ma adnotację.
2. Zapisz regułę: brak zatwierdzonego faktu daje lukę, nie nowy tekst. Kryterium: ta reguła jest w raporcie wprost.

## wugiel-05

- **Skill:** `wugiel-testing-protocol`
- **Czasownik:** Zestaw
- **Miejsce:** `.claude/skills/wugiel-testing-protocol/SKILL.md`
- **Kontekst:** Propozycja nie jest łatą i nie jest faktem. Każde sprawozdanie dostają wszyscy trzej członkowie dyrekcji.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko zestaw czterech propozycji naprawy jako hipotez: każda ma jedno działanie, jedno kryterium sprawdzenia i etykietę, że nie jest łatą ani faktem. Poza zakresem jest implementacja którejkolwiek propozycji i zmniejszenie albo zwiększenie ich liczby.
- **Wejście:** .claude/skills/wugiel-testing-protocol/SKILL.md, production/wugiel/README.md i docs/PROMPTY.md (kryterium punktu).
- **Kryterium sukcesu:** Cztery hipotezy są kompletne, rozróżnialne i niesprzeciwne z zakazem edycji źródeł przez WuGieL. Żadna nie zostaje wdrożona w tym przebiegu. Liczba zostaje cztery.

### Punkty

1. Ułóż cztery hipotezy według protokołu, bez wdrażania. Kryterium: każda ma działanie i kryterium sprawdzenia, a ich liczba wynosi cztery.
2. Odrzuć hipotezę, która wymagałaby edycji zakazanej ścieżki przez WuGieL. Kryterium: taka hipoteza jest zastąpiona inną, nadal w liczbie czterech, albo oznaczona jako niedozwolona i wymieniona przed zastąpieniem, bez wykonania edycji.
