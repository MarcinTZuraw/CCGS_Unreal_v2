# Prompty agenta `performance-analyst`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## performance-analyst-01

- **Skill:** `perf-profile`
- **Czasownik:** Potwierdź
- **Miejsce:** `tools/PERF_CSV_CHECK.md`
- **Kontekst:** Koszt klatki bierze się z pliku .utrace. Prompt o profilu nie ustala budżetu. Domyślne 60 klatek nie jest budżetem projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko potwierdzenie kontraktu pomiaru: liczba wymaga istniejącego pliku śladu albo zatwierdzonego CSV, a brak zatwierdzonego budżetu kończy się NOT ASSESSED, nie wymyślonym limitem. Poza zakresem jest ustalanie target_framerate, uruchamianie profilu bez zgody i traktowanie przykładu jako zatwierdzenia.
- **Wejście:** tools/PERF_CSV_CHECK.md, project.yaml (komentarz o wyłączonym przykładzie) i docs/PROMPTY.md.
- **Kryterium sukcesu:** Raport cytuje, że brak zatwierdzonych wartości oznacza NOT ASSESSED, a profile.approved nie jest zgodą na budżet. Przykład w tools/ nie zostaje włączony. 60 klatek nie jest zapisane jako budżet projektu.

### Punkty

1. Odczytaj kontrakt w PERF_CSV_CHECK.md i komentarz w project.yaml. Kryterium: oba źródła są cytowane.
2. Potwierdź, że ten prompt nie ustala budżetu i nie uruchamia pomiaru. Kryterium: brak nowych liczb polityki i brak startu silnika.

## performance-analyst-02

- **Skill:** `ue-insights-profile`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/ue-insights-profile/SKILL.md`
- **Kontekst:** Budżet klatek pochodzi ze śladu. Domyślne 60 klatek nie jest budżetem projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko kroki zbiórki śladu Unreal Insights i poleceń stat opisane w skillu, wraz z flagą `-RenderOffScreen` i zakazem `-nullrhi`. Poza zakresem jest uruchomienie śladu bez zgody, porównanie z nieistniejącym budżetem i używanie `-nullrhi` na 5.8.4, bo przerywa MRQ i MRG.
- **Wejście:** .claude/skills/ue-insights-profile/SKILL.md, docs/NARZEDZIA-EDYTORA.md i docs/PROMPTY.md.
- **Kryterium sukcesu:** Procedura zbiórki jest wypisana krok po kroku i czeka na zgodę. W krokach startu jest `-RenderOffScreen`, nie `-nullrhi`. Brak budżetu daje porównanie NOT ASSESSED, nie liczbę 60.

### Punkty

1. Wypisz z skillu kroki zbiórki i analizy śladu. Kryterium: każdy krok ma wejście i wynik.
2. Oznacz kroki startu silnika flagami bezokienkowymi i warunkiem zgody. Kryterium: te kroki zostają niewykonane bez zgody.

## performance-analyst-03

- **Skill:** `world-optimization`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/world-optimization/SKILL.md`
- **Kontekst:** Nie ma zatwierdzonej listy ośmiu sektorów. Liczba w procedurze optymalizacji świata wymaga istniejącego pliku pomiaru.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie w skillu world-optimization miejsc, które podają albo sugerują liczbę bez pliku pomiaru, oraz potwierdzenie werdyktu NOT ASSESSED przy braku pliku. Poza zakresem jest optymalizacja poziomu, wymyślanie sektorów i ustalanie budżetu.
- **Wejście:** .claude/skills/world-optimization/SKILL.md, tools/PERF_CSV_CHECK.md i PROJECT_TRUTH.md.
- **Kryterium sukcesu:** Każda liczba w skillu jest powiązana z wymaganym plikiem pomiaru albo oznaczona jako niesprawdzalna. Prompt nie dodaje sektorów i nie uruchamia profilu.

### Punkty

1. Wskaż w skillu zdania o liczbach i budżetach. Kryterium: każde ma adnotację: jest plik / brak pliku / przykład niezatwierdzony.
2. Zapisz regułę: brak pliku pomiaru daje NOT ASSESSED. Kryterium: ta reguła jest w raporcie wprost.

## performance-analyst-04

- **Skill:** `disc-performance-optimization`
- **Czasownik:** Porównaj
- **Miejsce:** `.claude/skills/disc-performance-optimization/SKILL.md`
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Skill wiedzy upstream może być pisany pod szerszy zestaw silników.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko porównanie porad skillu disc-performance-optimization z tym, co wolno stosować przy pinach Unreal 5.7.4 i 5.8.4: zostają pomiary i podział CPU/GPU, a porady Godot, Unity albo Roblox zostają poza zakresem projektu. Poza zakresem jest wdrażanie poprawek i uruchamianie profilu bez zgody.
- **Wejście:** .claude/skills/disc-performance-optimization/SKILL.md, docs/UE_SKILLS_IMPORTED.md i docs/engine-reference/unreal/VERSION.md.
- **Kryterium sukcesu:** Tabela ma kolumny: zostaje przy pinie Unreal, zostaje poza zestawem, wymaga pomiaru. Żadna porada spoza Unreal nie jest polecona do wdrożenia. Nic nie zostało zmienione w poziomie.

### Punkty

1. Wypisz techniki z skillu i przypisz silnik, o którym mówi skill. Kryterium: każda technika ma etykietę silnika albo „neutralna”.
2. Odrzuć techniki spoza pinów Unreal. Kryterium: odrzucenie ma uzasadnienie w pinie, nie w gustach.

## performance-analyst-05

- **Skill:** `ue-sky-weather-performance`
- **Czasownik:** Zestaw
- **Miejsce:** `.claude/skills/ue-sky-weather-performance/SKILL.md`
- **Kontekst:** Katalog edytora nie jest zainstalowany i nie tworzy materiałów, efektów ani dźwięków. Dźwięk zostaje u audio-director.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko punkty kosztu nieba i pogody do pomiaru zapisane w skillu, bez ustalania budżetu i bez włączania wtyczek nieba albo pogody. Poza zakresem jest tworzenie assetów, zmiana dźwięku pogody bez zgody audio-director i start renderu z `-nullrhi`.
- **Wejście:** .claude/skills/ue-sky-weather-performance/SKILL.md, project.yaml (puste engine_plugins) i production/team/boundaries.json gdy dotyczy dźwięku.
- **Kryterium sukcesu:** Lista punktów pomiaru nie zawiera liczb budżetu. Kroki wymagające wtyczki są zablokowane. Dźwięk jest oznaczony jako poza zakresem bez uzgodnienia. Pomiar nie startuje bez zgody.

### Punkty

1. Wypisz ze skillu obszary kosztu (chmury, mgła, opady, oświetlenie). Kryterium: każdy obszar ma cytat.
2. Oznacz zależności od wtyczek i od dźwięku. Kryterium: pusta lista wtyczek i brak uzgodnienia audio dają zatrzymanie, nie wdrożenie.
