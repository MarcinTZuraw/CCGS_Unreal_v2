# Prompty agenta `tools-programmer`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## tools-programmer-01

- **Skill:** `ue-editor-bridge-574`
- **Czasownik:** Potwierdź
- **Miejsce:** `docs/NARZEDZIA-EDYTORA.md`
- **Kontekst:** Python w edytorze zostaje wyłączony. UnrealMCP edycji społecznościowej CodeFizz nie jest zainstalowane. Python MCP unrealmcp i execute_python idą do kubła.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko potwierdzenie, że most opisu 5.7.4 w skillu ue-editor-bridge-574 nie uruchamia -run=pythonscript ani Remote Control bez zgody, oraz że stan projektu zostawia Python w edytorze wyłączony. Poza zakresem jest start mostu, instalacja UnrealMCP i obchodzenie wyłączenia Pythona.
- **Wejście:** docs/NARZEDZIA-EDYTORA.md, docs/UNREALMCP.md, production/gaps/GAP-005-unrealmcp.md i .claude/skills/ue-editor-bridge-574/SKILL.md.
- **Kryterium sukcesu:** Werdykt cytuje wyłączony Python i odmowę CodeFizz. Kroki skillu, które startują skrypt edytora, są oznaczone jako zablokowane bez zgody i sprzeczne ze stanem „Python wyłączony”, dopóki dyrekcja tego nie zmieni. Żaden most nie został uruchomiony.

### Punkty

1. Zestaw zdania z NARZEDZIA-EDYTORA.md, UNREALMCP.md i prawdy projektu. Kryterium: wszystkie trzy źródła są cytowane albo wskazane przez lukę GAP-005.
2. Oznacz w skillu komendy -run=pythonscript i Remote Control. Kryterium: zostają niewykonane.

## tools-programmer-02

- **Skill:** `ue-unreal-mcp`
- **Czasownik:** Oznacz
- **Miejsce:** `docs/UNREALMCP.md`
- **Kontekst:** UnrealMCP edycji społecznościowej CodeFizz nie jest zainstalowane. Zostają UnrealClaude i Blender 5.2. Listy engine_plugins są puste.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie różnicy między skillem ue-unreal-mcp (opis oficjalnego MCP 5.8) a odmową UnrealMCP CodeFizz w docs/UNREALMCP.md, oraz wniosek, że żadna z tych wtyczek nie jest na liście dozwolonych. Poza zakresem jest instalacja, generowanie .mcp.json i start serwera MCP edytora.
- **Wejście:** docs/UNREALMCP.md, .claude/skills/ue-unreal-mcp/SKILL.md, project.yaml i docs/UNREALCLAUDE.md jako osobny most.
- **Kryterium sukcesu:** Raport nie myli CodeFizz z opisem oficjalnego MCP 5.8. Obie ścieżki są oznaczone jako niewłączone. Żaden serwer MCP edytora nie startuje, a .mcp.json zestawu nie zostaje nadpisane tym promptem.

### Punkty

1. Wypisz twierdzenia skillu i twierdzenia docs/UNREALMCP.md. Kryterium: każde ma źródło i etykietę, o którym produkcie mówi.
2. Porównaj je z pustymi listami engine_plugins. Kryterium: kroki włączania wtyczki są zablokowane.

## tools-programmer-03

- **Skill:** `ue-pie-python`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/ue-pie-python/SKILL.md`
- **Kontekst:** Python w edytorze zostaje wyłączony. Auto-approve zostaje wyłączone.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko spis API PIE opisany w skillu ue-pie-python, w tym LevelEditorSubsystem i UnrealEditorSubsystem, jako dokumentacja, bez uruchamiania PIE i bez -run=pythonscript. Poza zakresem jest start edytora i obchodzenie wyłączenia Pythona.
- **Wejście:** .claude/skills/ue-pie-python/SKILL.md, docs/NARZEDZIA-EDYTORA.md i PROJECT_TRUTH.md.
- **Kryterium sukcesu:** Lista API ma źródło albo NOT SOURCEABLE. Każdy krok startu jest oznaczony jako zablokowany stanem „Python wyłączony” i brakiem zgody. PIE nie startuje.

### Punkty

1. Wypisz identyfikatory z skillu. Kryterium: każda nazwa ma cytat albo NOT SOURCEABLE na obu pinach.
2. Oznacz sekwencję begin/end play jako niewykonaną. Kryterium: w raporcie jest zatrzymanie przed skryptem edytora.

## tools-programmer-04

- **Skill:** `ue-plugin-dev`
- **Czasownik:** Zestaw
- **Miejsce:** `.claude/skills/ue-plugin-dev/SKILL.md`
- **Kontekst:** Listy wtyczek w project.yaml w polu engine_plugins są puste do decyzji użytkownika. Żadnego wpisu nie wymyśla się w tym pliku.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko elementy deskryptora .uplugin, Build.cs, rozdziału modułu runtime i editor oraz zasady allowlist z skillu ue-plugin-dev. Poza zakresem jest tworzenie wtyczki, wpis do engine_plugins i pakowanie BuildPlugin bez zgody.
- **Wejście:** .claude/skills/ue-plugin-dev/SKILL.md, project.yaml i docs/engine-reference/unreal/PLUGINS.md.
- **Kryterium sukcesu:** Lista elementów deskryptora jest kompletna względem skillu. Wniosek nie dodaje wtyczki do projektu. Pola allowlist odwołują się do pustych list jako stanu obecnego, nie do propozycji wpisu.

### Punkty

1. Wypisz wymagane pola .uplugin i Build.cs ze skillu. Kryterium: każde pole ma cytat.
2. Oznacz kroki tworzenia albo pakowania. Kryterium: czekają na zgodę i na decyzję o liście wtyczek, więc zostają niewykonane.

## tools-programmer-05

- **Skill:** `skill-improve`
- **Czasownik:** Ułóż
- **Miejsce:** `.claude/skills/skill-improve/SKILL.md`
- **Kontekst:** API albo zmienna konsoli, której nie ma w dokumentacji pinu i której nie da się potwierdzić w nagłówkach silnika, jest zgłaszana jako NOT SOURCEABLE i nie pochodzi z pamięci.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko procedura poprawy skillu z skill-improve: kontrakt, kotwice API na 5.7.4 i 5.8.4, test i zakaz wymyślonych nazw. Poza zakresem jest edycja skilli w kopii Desktop w tym przebiegu i obchodzenie pinu.
- **Wejście:** .claude/skills/skill-improve/SKILL.md, tools/test_skill_contract.py jeśli plik jest, oraz docs/engine-reference/unreal/VERSION.md.
- **Kryterium sukcesu:** Procedura ma kroki i kryteria, w tym kotwicę API i zakaz nazw wymyślonych (między innymi zakaz GiveGameplayAbility i HasTag tam, gdzie dotyczy GAS). Ten przebieg nie edytuje drzewa Desktop.

### Punkty

1. Wypisz kroki skillu skill-improve. Kryterium: każdy krok ma kryterium zakończenia.
2. Dodaj punkt o pinach i NOT SOURCEABLE. Kryterium: ten punkt jest obowiązkowy przed zapisem zmian, a sam zapis zostaje poza tym promptem.
