# Prompty agenta `engine-programmer`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## engine-programmer-01

- **Skill:** `ue-cpp-module-build-system`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `.claude/skills/ue-cpp-module-build-system/SKILL.md`
- **Kontekst:** Projekt wybiera jedną linię w project.yaml w polu engine.version, wartość 5.7 albo 5.8.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko konwencje modułów, plików Build.cs i faz ładowania zapisane w skillu, sprawdzone osobno dla pinu 5.7.4 i 5.8.4. Poza zakresem jest kompilacja, zmiana Target.cs i dopisywanie modułów do projektu gry.
- **Wejście:** Skill, project.yaml oraz docs/engine-reference/unreal/VERSION.md. UBT nie startuje.
- **Kryterium sukcesu:** Lista reguł Build.cs ma źródło w skillu albo NOT SOURCEABLE. Żaden proces budowania nie został uruchomiony. Raport nie zmienia plików modułów.

### Punkty

1. Wypisz z skillu wymagane elementy modułu (Build.cs, zależności, typ modułu). Kryterium: każda pozycja ma cytat.
2. Oznacz elementy, których nie da się potwierdzić bez źródeł silnika albo bez zgody na skrypt. Kryterium: te elementy są NOT ASSESSED albo NOT SOURCEABLE.

## engine-programmer-02

- **Skill:** `ue-logging-and-assertions`
- **Czasownik:** Zestaw
- **Miejsce:** `.claude/skills/ue-logging-and-assertions/SKILL.md`
- **Kontekst:** Dwa w pełni wspierane silniki to Unreal Engine 5.7.4 i Unreal Engine 5.8.4.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko dozwolone makra logowania i asercji opisane w skillu, w tym UE_LOG oraz check i ensure, wraz z miejscami, w których skill ich zabrania. Poza zakresem jest dodawanie kategorii logów do projektu i uruchamianie edytora.
- **Wejście:** Skill ue-logging-and-assertions i docs/engine-reference/unreal/deprecated-apis.md, jeśli dotyczy makr.
- **Kryterium sukcesu:** Tabela makr odróżnia log, asercję i zakaz. Wymyślona nazwa nie wchodzi do tabeli albo jest oznaczona jako zakazana. Nic nie zostało skompilowane.

### Punkty

1. Wypisz makra i kategorie z skillu. Kryterium: każda nazwa ma cytat.
2. Oznacz makra przestarzałe albo nieobecne na jednym z pinów. Kryterium: taki wpis ma pin i źródło albo NOT SOURCEABLE.

## engine-programmer-03

- **Skill:** `ue-physics-chaos`
- **Czasownik:** Porównaj
- **Miejsce:** `docs/engine-reference/unreal/modules/physics.md`
- **Kontekst:** W project.yaml pole engine.physics ma wartość Chaos. Pełny system kolizji i zniszczeń budynków i samochodów nie wchodzi do zestawu z notatek o promptach.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko różnice Chaos między dokumentacją pinu 5.7.4 a pinu 5.8.4 w physics.md i w skillu ue-physics-chaos: kanały, ślady, overlaps, substep i fizyka asynchroniczna. Poza zakresem jest włączanie zniszczeń, vehicle i cloth jako mechaniki projektu oraz edycja poziomów.
- **Wejście:** docs/engine-reference/unreal/modules/physics.md, .claude/skills/ue-physics-chaos/SKILL.md i docs/engine-reference/unreal/breaking-changes.md.
- **Kryterium sukcesu:** Tabela różnic nie przedstawia zniszczeń ani pojazdów jako mechaniki zatwierdzonej. Każda różnica API ma źródło albo NOT SOURCEABLE. Projekt nie został zmieniony.

### Punkty

1. Zestaw twierdzenia o Chaos z obu plików. Kryterium: każde twierdzenie ma pin i cytat.
2. Oddziel fakty silnika od mechaniki gry. Kryterium: żaden wpis nie twierdzi, że zniszczenia albo pojazdy są w projekcie zbudowane.

## engine-programmer-04

- **Skill:** `ue-navigating-engine-source`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/ue-navigating-engine-source/SKILL.md`
- **Kontekst:** Ścieżki instalacji silnika nie są zapisane w repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko procedura odczytu oficjalnej dokumentacji i nagłówków zainstalowanego silnika, gdy nazwy API nie ma w docs/engine-reference. Poza zakresem jest zgadywanie API z pamięci, kopiowanie źródeł silnika do repozytorium i uruchamianie UBT.
- **Wejście:** Skill, docs/engine-reference/unreal/VERSION.md, docs/engine-reference/unreal/deprecated-apis.md i tools/ue_engine_path.py jako sposób wskazania korzenia silnika bez zapisu ścieżki do repozytorium.
- **Kryterium sukcesu:** Procedura kończy się POTWIERDZONY, NOT SOURCEABLE albo NOT ASSESSED, gdy korzeń silnika nie jest dostępny. Żadna nazwa nie zostaje wymyślona. Ścieżka instalacji nie trafia do pliku repozytorium.

### Punkty

1. Wypisz kolejność: najpierw docs/engine-reference, potem nagłówki silnika po zgodzie, nigdy pamięć. Kryterium: ta kolejność jest w raporcie.
2. Opisz, jak tools/ue_engine_path.py wskazuje korzeń bez wpisywania go do project.yaml. Kryterium: raport nie zawiera nowej ścieżki zapisanej w repozytorium.

## engine-programmer-05

- **Skill:** `ue-cpp-async-threading`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/ue-cpp-async-threading/SKILL.md`
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko zasady wątku gry wobec zadań asynchronicznych i zakazy zapisane w skillu ue-cpp-async-threading. Poza zakresem jest dodawanie workerów, zmiana kodu projektu i pomiar wydajności bez pliku śladu.
- **Wejście:** Skill ue-cpp-async-threading i docs/engine-reference/unreal/deprecated-apis.md, jeśli dotyczy API zadań.
- **Kryterium sukcesu:** Każda reguła skillu jest oznaczona jako obowiązująca na obu pinach, tylko na jednym, albo NOT SOURCEABLE. Raport nie dodaje wątku do projektu.

### Punkty

1. Wypisz z skillu reguły dostępu do UObject i wątku gry. Kryterium: każda reguła ma cytat.
2. Oznacz API, którego nie ma w dokumentacji pinu. Kryterium: taka nazwa nie jest polecana do użycia.
