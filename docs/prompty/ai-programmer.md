# Prompty agenta `ai-programmer`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## ai-programmer-01

- **Skill:** `ue-behavior-trees`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `.claude/skills/ue-behavior-trees/SKILL.md`
- **Kontekst:** W dziale rozgrywki zapisano, że crafting, NPC, AI i ekonomia nie są opisane jako mechaniki zbudowane.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko nazwy typów i węzłów Behavior Tree, Blackboard, EQS oraz uruchamianie drzewa z AIController zapisane w tym skillu, porównane z dokumentacją pinów 5.7.4 i 5.8.4. Poza zakresem jest budowa assetu BT_ albo BB_ w Content/, włączanie wtyczek i zmiana PROJECT_TRUTH.md.
- **Wejście:** Plik skillu, docs/engine-reference/unreal/modules/navigation.md jeśli dotyczy nawigacji, oraz — po zgodzie — nagłówki zainstalowanego silnika. Brak zgody na odczyt silnika zostaje brakiem odczytu.
- **Kryterium sukcesu:** Raport ma listę identyfikatorów z skillu z werdyktem POTWIERDZONY albo NOT SOURCEABLE dla każdego pinu. Żaden wpis nie używa wymyślonej nazwy. Nie powstał asset ani nie uruchomiono skryptu bez zgody.

### Punkty

1. Wypisz z skillu identyfikatory typów i API (między innymi zadania BT, dekoratory, Blackboard, EQS, AIController). Kryterium: każda nazwa ma cytat z skillu albo oznaczenie, że w skillu jej nie ma.
2. Dla każdej nazwy podaj werdykt na 5.7.4 i na 5.8.4. Kryterium: brak źródła w dokumentacji albo w nagłówku silnika kończy się NOT SOURCEABLE, nie domysłem.
3. Zatrzymaj się, jeśli kolejny krok wymagałby utworzenia drzewa albo włączenia wtyczki. Kryterium: w raporcie jest wyraźne zatrzymanie i pusty rejestr zmian w Content/.

## ai-programmer-02

- **Skill:** `ue-cpp-state-trees`
- **Czasownik:** Porównaj
- **Miejsce:** `.claude/skills/ue-cpp-state-trees/SKILL.md`
- **Kontekst:** Listy wtyczek dla każdego silnika w project.yaml w polu engine_plugins są puste do decyzji użytkownika.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko różnice API StateTree zapisane w skillu, zwłaszcza FStateTreeTaskBase, FStateTreeExecutionContext, GetInstanceDataType i FInstanceDataType, między pinem 5.7.4 a pinem 5.8.4. Poza zakresem jest włączenie wtyczki StateTree, edycja project.yaml i implementacja zadania w Source/.
- **Wejście:** Skill, docs/engine-reference/unreal/UE57-58-FEATURE-COVERAGE.md i docs/engine-reference/unreal/PLUGINS.md. Uruchomienie edytora nie wchodzi.
- **Kryterium sukcesu:** Tabela różnic ma tylko nazwy potwierdzone albo oznaczone NOT SOURCEABLE. Wniosek stwierdza, że StateTree nie jest włączony, bo listy engine_plugins są puste. Żadna wtyczka nie została dopisana.

### Punkty

1. Zestaw identyfikatory z skillu i przypisz je do pinu 5.7.4, pinu 5.8.4 albo do obu. Kryterium: każdy wiersz ma źródło albo NOT SOURCEABLE.
2. Sprawdź, czy którykolwiek krok skillu zakłada włączoną wtyczkę StateTree. Kryterium: taki krok jest oznaczony jako zablokowany, dopóki lista engine_plugins jest pusta.

## ai-programmer-03

- **Skill:** `ue-smart-objects`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/ue-smart-objects/SKILL.md`
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i Unreal Engine 5.8.4, a ścieżki instalacji silnika nie są zapisane w repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko sekwencja find, claim, use i release przez USmartObjectSubsystem oraz definicja slotów i tagów opisana w skillu. Poza zakresem jest wstawienie Smart Object na poziom, edycja Content/ i włączanie wtyczki SmartObjects.
- **Wejście:** Skill ue-smart-objects oraz, jeśli jest, dokumentacja wtyczek w docs/engine-reference/unreal/PLUGINS.md.
- **Kryterium sukcesu:** Lista kroków API jest w kolejności find/claim/use/release, z prawdziwymi nazwami typów. Brak źródła kończy się NOT SOURCEABLE. Nie powstał obiekt na poziomie.

### Punkty

1. Wypisz z skillu typy Definition, komponentu i podsystemu. Kryterium: każda nazwa ma cytat albo NOT SOURCEABLE na obu pinach.
2. Zapisz sekwencję find, claim, use, release i warunek zwolnienia. Kryterium: kolejność jest kompletna, a brakujący krok jest nazwany jako luka skillu, nie jako nowy fakt projektu.

## ai-programmer-04

- **Skill:** `npc-ai-engineer`
- **Czasownik:** Potwierdź
- **Miejsce:** `production/team/boundaries.json`
- **Kontekst:** Zapis granic mówi, że ai-programmer nie edytuje ścieżek audio bez zgody audio-director.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko reguła npc-audio-agreement w boundaries.json i odpowiadający jej warunek w procedurze npc-ai-engineer: ścieżka audio bez pliku uzgodnienia w production/agreements/ zostaje odmową. Poza zakresem jest edycja banku dźwięku, Content/Audio/ i design/audio/.
- **Wejście:** production/team/boundaries.json, .claude/skills/npc-ai-engineer/SKILL.md oraz spis plików w production/agreements/, jeśli katalog istnieje.
- **Kryterium sukcesu:** Werdykt jest jednoznaczny: bez pliku uzgodnienia próba edycji ścieżki audio jest odmową. Raport nie zmienia granic i nie tworzy uzgodnienia.

### Punkty

1. Odczytaj regułę npc-audio-agreement i ścieżki, których dotyczy. Kryterium: cytat zawiera counterparty audio-director i wymienione ścieżki.
2. Porównaj ten warunek z procedurą w skillu npc-ai-engineer. Kryterium: zgodność albo rozjazd jest zapisany; rozjazd nie jest naprawiany w tym prompcie poza oznaczeniem luki.
3. Nie twórz pliku uzgodnienia. Kryterium: production/agreements/ nie ma nowego pliku z tego kroku.

## ai-programmer-05

- **Skill:** `ue-mass-ai`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/ue-mass-ai/SKILL.md`
- **Kontekst:** Listy wtyczek dla każdego silnika w project.yaml w polu engine_plugins są puste do decyzji użytkownika.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko reguły wyboru Mass Entity dla tłumu wobec Behavior Tree albo StateTree dla nielicznych agentów oraz zasady bezpieczeństwa fragment i processor zapisane w skillu. Poza zakresem jest włączenie MassAI, generowanie tłumu MetaHuman i zmiana poziomu.
- **Wejście:** Skill ue-mass-ai, project.yaml (pole engine_plugins) i docs/engine-reference/unreal/PLUGINS.md.
- **Kryterium sukcesu:** Raport oddziela nielicznych agentów od tłumu, oznacza kroki zablokowane pustą listą wtyczek i nie tworzy entity config. Żaden fragment nie jest opisany jako wdrożony w projekcie.

### Punkty

1. Wypisz z skillu kryterium wyboru technologii (liczba agentów, cecha). Kryterium: próg albo cecha pochodzi ze skillu, nie z domysłu.
2. Oznacz kroki, które wymagają wtyczki MassAI albo Mass Entity. Kryterium: każdy taki krok ma status zablokowany, bo engine_plugins są puste.
3. Potwierdź, że ten prompt nie tworzy tłumu i nie sięga do treści MetaHuman. Kryterium: brak nowych assetów i brak zmiany licencji.
