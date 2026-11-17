# Prompty agenta `gameplay-programmer`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## gameplay-programmer-01

- **Skill:** `ue-enhanced-input`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `docs/engine-reference/unreal/modules/input.md`
- **Kontekst:** Katalog świata i danych nie jest zainstalowany i nie tworzy akcji wejścia ani tabel. Nazwy z jego przykładów nie są treścią projektu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko nazwy typów Enhanced Input z skillu ue-enhanced-input, w tym UInputAction i UInputMappingContext, porównane z docs/engine-reference/unreal/modules/input.md na obu pinach. Poza zakresem jest tworzenie assetów wejścia, podpinanie CommonUI i zmiana projektu gry.
- **Wejście:** docs/engine-reference/unreal/modules/input.md, .claude/skills/ue-enhanced-input/SKILL.md i docs/SWIAT-DANE.md jako granica tego, czego katalog nie instaluje.
- **Kryterium sukcesu:** Każdy identyfikator ma werdykt POTWIERDZONY albo NOT SOURCEABLE na 5.7.4 i 5.8.4. Raport nie tworzy Input Action i nie nazywa przykładów katalogu treścią projektu.

### Punkty

1. Wypisz typy i API z skillu (akcje, konteksty mapowania, triggery, modyfikatory, bindowanie C++). Kryterium: lista pochodzi ze skillu.
2. Porównaj je z modules/input.md. Kryterium: nazwa poza dokumentacją kończy się NOT SOURCEABLE, nie domysłem.

## gameplay-programmer-02

- **Skill:** `ue-cpp-gameplay-tags-messaging`
- **Czasownik:** Potwierdź
- **Miejsce:** `docs/GAS-POLECENIA.md`
- **Kontekst:** GameplayTags jest modułem silnika na linii 5.8 i nie wymaga wtyczki. Wtyczka GameplayAbilities zostaje wyłączona.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko potwierdzenie, że odpytywanie tagów używa prawdziwego API, w tym HasMatchingGameplayTag, FGameplayTag, FGameplayTagContainer i FGameplayTagQuery, a nie wymyślonej nazwy HasTag, oraz że moduł GameplayTags nie wymaga wtyczki. Poza zakresem jest włączanie GameplayAbilities, tworzenie drzewa tagów projektu i użycie przykładów katalogu cfa.
- **Wejście:** docs/GAS-POLECENIA.md, .claude/skills/ue-cpp-gameplay-tags-messaging/SKILL.md i docs/engine-reference/unreal/plugins/gameplay-ability-system.md.
- **Kryterium sukcesu:** Raport cytuje, że GameplayTags nie wymaga wtyczki, odrzuca HasTag jako nazwę wymyśloną i nie włącza GameplayAbilities. Żaden tag z przykładów katalogu nie zostaje treścią projektu.

### Punkty

1. Zestaw nazwy API tagów ze skillu z zapisem w GAS-POLECENIA.md. Kryterium: HasMatchingGameplayTag jest odróżnione od HasTag.
2. Potwierdź stan wtyczki GameplayAbilities i niezależność modułu GameplayTags. Kryterium: cytat z istniejącego dokumentu, bez zmiany project.yaml.

## gameplay-programmer-03

- **Skill:** `ue-subsystems`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/ue-subsystems/SKILL.md`
- **Kontekst:** Projekt wybiera jedną linię w project.yaml. Listy wtyczek engine_plugins są puste do decyzji użytkownika.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko żywotności podsystemów Engine, Editor, GameInstance i LocalPlayer oraz zasady dostępu z C++ i Blueprint zapisane w skillu. Poza zakresem jest dodawanie podsystemu do projektu i dostęp z Pythona w edytorze, bo Python w edytorze zostaje wyłączony.
- **Wejście:** .claude/skills/ue-subsystems/SKILL.md, docs/NARZEDZIA-EDYTORA.md i PROJECT_TRUTH.md (Python w edytorze zostaje wyłączony).
- **Kryterium sukcesu:** Tabela żywotności ma cztery typy podsystemów ze źródłem. Ścieżka Python jest oznaczona jako zablokowana stanem projektu. Żaden podsystem nie został dodany.

### Punkty

1. Wypisz cztery właścicieli podsystemów i ich cykl życia ze skillu. Kryterium: każdy wiersz ma cytat.
2. Oznacz dostęp z Pythona jako poza zakresem wobec wyłączonego Pythona w edytorze. Kryterium: raport nie proponuje uruchomienia -run=pythonscript.

## gameplay-programmer-04

- **Skill:** `ue-debugging-techniques`
- **Czasownik:** Zestaw
- **Miejsce:** `.claude/skills/ue-debugging-techniques/SKILL.md`
- **Kontekst:** Koszt klatki bierze się z pliku .utrace. Prompt o profilu nie ustala budżetu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko narzędzia diagnozy z skillu: kategorie Gameplay Debugger, Visual Logger i UE_VLOG, kamera debug oraz polecenia stat, bez ustalania budżetu klatek. Poza zakresem jest start PIE albo edytora bez zgody i używanie śladu do wymyślenia budżetu.
- **Wejście:** Skill ue-debugging-techniques, docs/PROMPTY.md i docs/NARZEDZIA-EDYTORA.md (budżet klatek pochodzi ze śladu).
- **Kryterium sukcesu:** Lista narzędzi nie zawiera wymyślonych komend. Każde polecenie, które startuje edytor, jest oznaczone jako czekające na zgodę i na flagę `-RenderOffScreen`. Budżet 60 klatek nie pojawia się jako budżet projektu.

### Punkty

1. Wypisz z skillu kategorie diagnostyki i makra UE_VLOG. Kryterium: każda nazwa ma cytat albo NOT SOURCEABLE.
2. Oddziel odczyt dokumentacji od uruchomienia. Kryterium: uruchomienie zostaje niewykonane bez zgody.

## gameplay-programmer-05

- **Skill:** `ue-cpp-savegames`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/ue-cpp-savegames/SKILL.md`
- **Kontekst:** Katalog świata i danych nie jest zainstalowany. Nazwy z jego przykładów nie są treścią projektu. Nie ma zatwierdzonego przepisu craftingu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie prawdziwego API zapisu USaveGame, w tym SaveGameToSlot, AsyncSaveGameToSlot, LoadGameFromSlot, DoesSaveGameExist i DeleteGameInSlot, wobec nazw wymyślonych, oraz podkreślenie, że system zapisu postępu nie jest opisany jako zbudowany. Poza zakresem jest implementacja slotów i kasowanie zapisów użytkownika.
- **Wejście:** .claude/skills/ue-cpp-savegames/SKILL.md i PROJECT_TRUTH.md jako filtr mechanik zatwierdzonych.
- **Kryterium sukcesu:** Lista API ma tylko nazwy ze skillu z werdyktem źródła. Raport nie twierdzi, że zapis gry istnieje w projekcie. Żaden plik zapisu nie został utworzony ani usunięty.

### Punkty

1. Wypisz identyfikatory z skillu i odrzuć nazwy spoza niego. Kryterium: każda przyjęta nazwa ma cytat.
2. Zapisz, że mechanika zapisu nie stoi w PROJECT_TRUTH.md jako zbudowana. Kryterium: ten wniosek ma cytat z prawdy projektu albo z dokumentu katalogu, nie z domysłu.
