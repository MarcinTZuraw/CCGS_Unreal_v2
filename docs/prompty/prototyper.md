# Prompty agenta `prototyper`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## prototyper-01

- **Skill:** `prototype`
- **Czasownik:** Ułóż
- **Miejsce:** `.claude/skills/prototype/SKILL.md`
- **Kontekst:** Jeden prompt nie obejmuje całego projektu. Zapis o promptach zostawia krótkie polecenie, iterację i precyzyjny zakres.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko brief jednego pytania do prototypu wyrzucanego, z wynikiem PROCEED, PIVOT, KILL albo NOT ASSESSED, bez GDD, bez całego projektu i bez zasobów gry P.P. Poza zakresem jest budowa Content/, pakiet z notatek (postać, kolizje, niebo z jednej sceny) i dopisywanie faktu do PROJECT_TRUTH.md.
- **Wejście:** .claude/skills/prototype/SKILL.md, docs/PROMPTY.md i PROJECT_TRUTH.md jako filtr tego, czego nie wolno udawać zatwierdzonym.
- **Kryterium sukcesu:** Brief ma jedno pytanie, jedno miejsce, kryterium werdyktu i zakaz rozszerzania zakresu. Nie powstał GDD ani asset. Werdykt prototypu nie wchodzi do prawdy projektu.

### Punkty

1. Zapisz jedno pytanie i kryterium PROCEED, PIVOT, KILL albo NOT ASSESSED. Kryterium: jest tylko jedno pytanie i mierzalne wyjście.
2. Wypisz, czego brief nie robi, zgodnie z docs/PROMPTY.md. Kryterium: w briefie jest zatrzymanie poza zakresem.

## prototyper-02

- **Skill:** `wf-prototype-fast`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/wf-prototype-fast/SKILL.md`
- **Kontekst:** Obraz zostaje w Blenderze 5.2. OpenRouter zostaje poza zestawem. Generowanie siatek, tekstur i efektów na GPU albo w chmurze nie wchodzi z notatek o promptach.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko zakres szarego pudełka, debug HUD i kryterium keep, kill albo retune opisane w skillu wf-prototype-fast, bez tworzenia Content/ i bez generowania assetów. Poza zakresem jest godzina faktycznej budowy bez zgody, chmura i pakiet sklepowy.
- **Wejście:** .claude/skills/wf-prototype-fast/SKILL.md, docs/PROMPTY.md i PROJECT_TRUTH.md (OpenRouter poza zestawem).
- **Kryterium sukcesu:** Lista kroków mieści się w jednym pytaniu i szarym pudełku. Brak zgody na budowę zostaje brakiem budowy. OpenRouter nie pojawia się jako narzędzie.

### Punkty

1. Wypisz kroki skillu od briefu do decyzji keep, kill albo retune. Kryterium: każdy krok ma wynik.
2. Oznacz kroki, które tworzyłyby asset albo wołałyby chmurę. Kryterium: te kroki są poza zakresem i niewykonane.

## prototyper-03

- **Skill:** `vertical-slice`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/vertical-slice/SKILL.md`
- **Kontekst:** Nie ma zatwierdzonej listy ośmiu sektorów i nie ma zatwierdzonego przepisu craftingu. GDD nie jest w tym momencie zlecony.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie w skillu vertical-slice wejść, których projekt jeszcze nie ma (zatwierdzone sektory, crafting, pełna pętla jako fakt), i wniosek NOT ASSESSED zamiast planu produkcji. Poza zakresem jest budowa wycinka, pisanie GDD i dopisywanie sektorów.
- **Wejście:** .claude/skills/vertical-slice/SKILL.md i PROJECT_TRUTH.md.
- **Kryterium sukcesu:** Każde wymagane wejście skillu ma status jest w prawdzie projektu / brak / nie zatwierdzone. Końcowy werdykt planowania jest NOT ASSESSED. Nie powstał plan produkcji ani GDD.

### Punkty

1. Wypisz z skillu warunki wejścia do wycinka pionowego. Kryterium: lista pochodzi ze skillu.
2. Porównaj je z PROJECT_TRUTH.md. Kryterium: brak sektora albo craftingu nie jest zastąpiony propozycją udającą fakt.

## prototyper-04

- **Skill:** `wf-game-jam`
- **Czasownik:** Porównaj
- **Miejsce:** `.claude/skills/wf-game-jam/SKILL.md`
- **Kontekst:** Jeden prompt nie obejmuje całego projektu. Iteracja zmienia jeden czasownik albo jeden zakres.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko różnica między procedurą jama w skillu wf-game-jam a prototypem koncepcyjnym w skillu prototype: cel, czas, artefakt, werdykt. Poza zakresem jest start jama, publikacja i budowa gry.
- **Wejście:** .claude/skills/wf-game-jam/SKILL.md i .claude/skills/prototype/SKILL.md.
- **Kryterium sukcesu:** Tabela różnic ma cztery osie i cytaty z obu skilli. Ten prompt nie rozpoczyna jama i nie tworzy repozytorium gry.

### Punkty

1. Wypisz cel, ograniczenie czasu, artefakt i werdykt z obu skilli. Kryterium: każda komórka ma źródło.
2. Wskaż, który skill pasuje do jednego pytania koncepcyjnego, a który do ograniczonego czasu wydarzenia. Kryterium: wniosek nie uruchamia żadnego z trybów.

## prototyper-05

- **Skill:** `prototype`
- **Czasownik:** Potwierdź
- **Miejsce:** `PROJECT_TRUTH.md`
- **Kontekst:** P.P. to ta gra. Leży tylko na komputerze użytkownika. Tego projektu nie ma w tym repozytorium. Prompt nie dopisuje sektorów, tekstu ani assetów tej gry.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko potwierdzenie granicy: prototyp z skillu prototype nie dopisuje faktów do PROJECT_TRUTH.md i nie używa assetów gry P.P. leżącej poza tym repozytorium. Poza zakresem jest kopiowanie treści z poza zestawu i test na żywo w tym repozytorium udający stan P.P.
- **Wejście:** PROJECT_TRUTH.md, docs/PROMPTY.md i .claude/skills/prototype/SKILL.md.
- **Kryterium sukcesu:** Werdykt cytuje zakaz dopisywania faktu i zakaz wciągania assetów P.P. Ten przebieg nie kopiuje plików spoza repozytorium zestawu.

### Punkty

1. Zestaw zdania graniczne z PROJECT_TRUTH.md i z PROMPTY.md. Kryterium: oba zakazy są cytowane.
2. Oznacz w skillu prototype miejsca, które mogłyby zapisać wynik jako fakt projektu. Kryterium: te miejsca mają adnotację, że wynik prototypu nie wchodzi do prawdy projektu.
