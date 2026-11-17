# Prompty agenta `lead-programmer`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## lead-programmer-01

- **Skill:** `story-done`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `.claude/skills/story-done/SKILL.md`
- **Kontekst:** Jedyna zatwierdzona wersja stanu projektu jest w PROJECT_TRUTH.md, dopóki dyrekcja nie wpisze tu zmiany i nie zatwierdzi skrótu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko procedura zamykania historyjki w skillu story-done: kryteria akceptacji, odchylenia, przegląd kodu i zmiana statusu. Poza zakresem jest uznanie historyjki za skończoną, edycja PROJECT_TRUTH.md i scalanie zmian.
- **Wejście:** Skill story-done, docs/TASK-CARD.md jeśli plik jest, oraz informacja, czy w production/tasks/ leży konkretna karta. Brak karty daje NOT ASSESSED, nie PASS.
- **Kryterium sukcesu:** Raport potwierdza, że status „done” czeka na spełnione kryteria i na przegląd. Ten prompt nie zamyka historyjki i nie zmienia prawdy projektu.

### Punkty

1. Wypisz kroki skillu w kolejności. Kryterium: każdy krok ma warunek przejścia.
2. Oznacz, co się dzieje przy braku karty albo przy braku kryteriów. Kryterium: wtedy werdykt jest NOT ASSESSED albo zatrzymanie, nie zamknięcie.

## lead-programmer-02

- **Skill:** `code-review`
- **Czasownik:** Ułóż
- **Miejsce:** `.claude/skills/code-review/SKILL.md`
- **Kontekst:** Zmiana czeka na potwierdzenie. Krok przeglądu jest przed zapisem, nie po nim.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko lista kontroli przeglądu C++ i narzędzi z skillu code-review: konwencje, testowalność, piny API 5.7.4 i 5.8.4, brak wymyślonych nazw. Poza zakresem jest samo scalenie, zatwierdzenie prawdy projektu i przegląd kodu gry P.P. spoza repozytorium jako PASS.
- **Wejście:** .claude/skills/code-review/SKILL.md, .claude/skills/ue-cpp-conventions/SKILL.md i docs/PROMPTY.md.
- **Kryterium sukcesu:** Lista kontroli jest skończona i mierzalna. Każdy punkt ma kryterium PASS, CONCERNS, FAIL albo NOT ASSESSED. Lista nie zostaje użyta do scalenia w tym prompcie.

### Punkty

1. Wypisz osie przeglądu ze skillu. Kryterium: każda oś ma cytat.
2. Dodaj punkt o kotwicach API i zakazie wymyślonych nazw. Kryterium: punkt odwołuje się do pinów 5.7.4 i 5.8.4.

## lead-programmer-03

- **Skill:** `ue-cpp-conventions`
- **Czasownik:** Porównaj
- **Miejsce:** `.claude/skills/ue-cpp-conventions/SKILL.md`
- **Kontekst:** Pakiet UE5_CPP_PROGRAMMER ładuje procedurę, gdy zadanie jej dotyczy. Nie dopisuje faktu. Piny zostają Unreal Engine 5.7.4 i 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko porównanie konwencji UCLASS, UPROPERTY, UFUNCTION i wskaźników bezpiecznych dla GC ze skillu z dokumentacją pinów. Poza zakresem jest przepisywanie kodu gry i zmiana konwencji nazewnictwa w project.yaml.
- **Wejście:** .claude/skills/ue-cpp-conventions/SKILL.md, .claude/skills/ue5-cpp-programmer/SKILL.md i docs/engine-reference/unreal/VERSION.md.
- **Kryterium sukcesu:** Rozjazdy są listą z cytatami. Brak potwierdzenia w źródle pinu daje NOT SOURCEABLE. Żaden plik źródłowy projektu nie został zmieniony.

### Punkty

1. Wypisz reguły makr refleksji ze skillu konwencji. Kryterium: każda reguła ma cytat.
2. Oznacz reguły, których nie potwierdza dokumentacja pinu. Kryterium: nie są polecane do egzekwowania jako fakt silnika.

## lead-programmer-04

- **Skill:** `tech-debt`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/tech-debt/SKILL.md`
- **Kontekst:** Dziennik, raport trzech poziomów, czat i propozycja w luce nie są prawdą, dopóki dyrekcja nie wpisze ich do PROJECT_TRUTH.md i nie zatwierdzi skrótu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko sposób oznaczania długu technicznego według skillu tech-debt, bez wpisywania go do PROJECT_TRUTH.md. Poza zakresem jest zatwierdzanie prawdy projektu, kasowanie kodu i ciche „sprzątanie” bez zgody.
- **Wejście:** .claude/skills/tech-debt/SKILL.md, production/gaps/_TEMPLATE.md i PROJECT_TRUTH.md jako granica faktu.
- **Kryterium sukcesu:** Procedura zapisuje dług jako lukę albo wpis skillu, nie jako nowy fakt w PROJECT_TRUTH.md. Ten prompt nie edytuje prawdy projektu i nic nie kasuje.

### Punkty

1. Wypisz pola, których skill wymaga przy zapisie długu. Kryterium: lista pochodzi ze skillu.
2. Potwierdź, że taki zapis nie zmienia PROJECT_TRUTH.md. Kryterium: w raporcie jest ten zakaz i wskazanie luki albo dziennika jako miejsca roboczego.

## lead-programmer-05

- **Skill:** `ue5-cpp-programmer`
- **Czasownik:** Potwierdź
- **Miejsce:** `docs/PROMPTY.md`
- **Kontekst:** Skrypty i kompilacja Live Coding pytają użytkownika. Auto-approve zostaje wyłączone.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko potwierdzenie, że procedura UE5_CPP_PROGRAMMER i zapis w docs/PROMPTY.md wstrzymują kompilację C++ do wyboru linii silnika 5.7.4 albo 5.8.4 oraz do zgody na skrypt. Poza zakresem jest uruchomienie UBT, Live Coding i przenoszenie Blueprintu.
- **Wejście:** docs/PROMPTY.md, .claude/skills/ue5-cpp-programmer/SKILL.md i PROJECT_TRUTH.md.
- **Kryterium sukcesu:** Werdykt cytuje wstrzymanie kompilacji i wyłączone auto-approve. W tym przebiegu nie uruchomiono budowania.

### Punkty

1. Zestaw zdania o zgodzie na skrypt z PROMPTY.md i z prawdy projektu. Kryterium: oba źródła są cytowane.
2. Oznacz w skillu kroki, które uruchomiłyby kompilację. Kryterium: te kroki zostają niewykonane bez zgody.
