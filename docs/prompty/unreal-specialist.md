# Prompty agenta `unreal-specialist`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## unreal-specialist-01

- **Skill:** `ue-cpp-project-context`
- **Czasownik:** Ułóż
- **Miejsce:** `.claude/skills/ue-cpp-project-context/SKILL.md`
- **Kontekst:** Jedyna zatwierdzona wersja stanu projektu jest w PROJECT_TRUTH.md. Prompt nie dopisuje sektorów, tekstu ani assetów gry P.P.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko zakres dokumentu kontekstu projektu opisanego w skillu ue-cpp-project-context, złożony wyłącznie z faktów już stojących w PROJECT_TRUTH.md i w project.yaml, bez skanowania gry P.P. i bez dopisywania sektorów. Poza zakresem jest tworzenie faktów, odczyt spoza zestawu jako prawda projektu i zatwierdzanie skrótu.
- **Wejście:** .claude/skills/ue-cpp-project-context/SKILL.md, PROJECT_TRUTH.md, project.yaml i docs/engine-reference/unreal/VERSION.md.
- **Kryterium sukcesu:** Konspekt kontekstu ma tylko pola, które da się wypełnić istniejącymi zdaniami. Puste pola są luką albo NOT ASSESSED. Dokument nie zostaje ogłoszony prawdą projektu i nie zawiera ścieżki instalacji silnika.

### Punkty

1. Wypisz pola kontekstu wymagane przez skill. Kryterium: lista pochodzi ze skillu.
2. Przy każdym polu wskaż zdanie źródłowe albo brak. Kryterium: pole bez źródła nie jest wypełnione domysłem.

## unreal-specialist-02

- **Skill:** `ue5-cpp-programmer`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `docs/PROMPTY.md`
- **Kontekst:** Przy przeniesieniu planu do C++ Blueprint zostaje nietknięty. To, czego nie da się przenieść, jest oznaczone. Kompilacja czeka na wybór linii silnika i na zgodę na skrypt. Zgoda zostaje wyłączona.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko procedura przeniesienia planu do C++ w skillu ue5-cpp-programmer wobec zapisów w docs/PROMPTY.md. Poza zakresem jest edycja Blueprintu, uruchomienie UBT i przenoszenie całego projektu jednym poleceniem.
- **Wejście:** docs/PROMPTY.md, .claude/skills/ue5-cpp-programmer/SKILL.md i .claude/skills/ue-bp-cpp-boundary/SKILL.md jako odczyt granicy, bez edycji.
- **Kryterium sukcesu:** Procedura powtarza trzy reguły: Blueprint nietknięty, reszta oznaczona, kompilacja czeka. W tym przebiegu nie skompilowano i nie zmieniono grafu.

### Punkty

1. Zestaw kroki skillu z trzema regułami z PROMPTY.md. Kryterium: każda reguła ma cytat i odpowiednik w procedurze albo oznaczony brak.
2. Oznacz kroki kompilacji jako niewykonane bez zgody i bez wyboru linii 5.7.4 albo 5.8.4. Kryterium: te kroki nie startują.

## unreal-specialist-03

- **Skill:** `setup-engine`
- **Czasownik:** Potwierdź
- **Miejsce:** `docs/engine-reference/unreal/VERSION.md`
- **Kontekst:** Dwa w pełni wspierane silniki to Unreal Engine 5.7.4 i Unreal Engine 5.8.4. Projekt wybiera jedną linię. Ścieżki instalacji silnika nie są zapisane w repozytorium.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko potwierdzenie pinów i miejsca wyboru linii w VERSION.md, ENGINE-COMPATIBILITY.md i project.yaml, oraz że korzeń silnika wskazuje się przez UE_ROOT, UE_ROOT_5_7, UE_ROOT_5_8, --ue-root albo plik lokalny poza zapisem do repozytorium. Poza zakresem jest wpisywanie ścieżki do project.yaml i zmiana wybranej linii.
- **Wejście:** docs/engine-reference/unreal/VERSION.md, docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md, project.yaml, tools/ue_engine_path.py i .claude/skills/setup-engine/SKILL.md.
- **Kryterium sukcesu:** Werdykt cytuje oba piny i jedną wybraną linię. Raport nie zawiera nowej ścieżki instalacji wpisanej do repozytorium. project.yaml nie zostaje zmieniony.

### Punkty

1. Zacytuj piny i pole engine.version. Kryterium: wartości są zgodne albo rozjazd jest nazwany.
2. Wypisz dozwolone sposoby wskazania korzenia silnika z tools/ue_engine_path.py albo z komentarza project.yaml, bez cytowania lokalnej ścieżki użytkownika. Kryterium: żadna konkretna ścieżka dysku nie trafia do raportu jako nowy fakt repozytorium.

## unreal-specialist-04

- **Skill:** `ue-build-package`
- **Czasownik:** Oznacz
- **Miejsce:** `.claude/skills/ue-build-package/SKILL.md`
- **Kontekst:** Skrypty i kompilacja Live Coding pytają użytkownika. Auto-approve zostaje wyłączone. Binariów nie ma.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody. Uruchomienie bezokienkowe używa `-RenderOffScreen`, nigdy `-nullrhi`. Gdy test dotyczy dźwięku, zostaje `-muteaudio`, nie `-nosound`. Commandlet z obrazem albo dźwiękiem dostaje `-AllowCommandletRendering` i `-AllowCommandletAudio`.
- **Zakres:** Tylko oznaczenie w skillu ue-build-package kroków Live Coding, cook i pakowania, które uruchamiają proces i dlatego pytają o zgodę. Poza zakresem jest start tych procesów, pakowanie gry i użycie `-nullrhi`.
- **Wejście:** .claude/skills/ue-build-package/SKILL.md i docs/PROMPTY.md.
- **Kryterium sukcesu:** Każdy krok uruchamiający UBT, UAT, Live Coding albo edytor jest oznaczony jako czekający na zgodę. W tym przebiegu żaden nie startuje. Jeśli krok jest bezokienkowy, w adnotacji jest `-RenderOffScreen`.

### Punkty

1. Wypisz kroki skillu, które startują proces silnika. Kryterium: lista ma cytaty.
2. Oznacz auto-approve jako wyłączone. Kryterium: żaden krok nie jest opisany jako samostartujący.

## unreal-specialist-05

- **Skill:** `ue-navigating-engine-source`
- **Czasownik:** Zlokalizuj
- **Miejsce:** `docs/engine-reference/unreal/deprecated-apis.md`
- **Kontekst:** Nazwa API, której nie ma w dokumentacji pinu i której nie potwierdzają nagłówki silnika, zostaje NOT SOURCEABLE i nie pochodzi z pamięci.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko sposób zlokalizowania potwierdzenia nazwy API najpierw w docs/engine-reference, w tym w deprecated-apis.md, a potem — po zgodzie — w nagłówkach obu pinów 5.7.4 i 5.8.4. Poza zakresem jest zgadywanie z pamięci, kopiowanie źródeł silnika do repozytorium i kompilacja.
- **Wejście:** docs/engine-reference/unreal/deprecated-apis.md, docs/engine-reference/unreal/VERSION.md, .claude/skills/ue-navigating-engine-source/SKILL.md i tools/ue_engine_path.py.
- **Kryterium sukcesu:** Procedura ma kolejność źródeł i werdykty POTWIERDZONY, przestarzały, NOT SOURCEABLE albo NOT ASSESSED przy braku zgody na nagłówki. Ścieżka instalacji nie zostaje zapisana w repozytorium. Żadna nazwa nie zostaje wymyślona.

### Punkty

1. Wypisz kolejność wyszukiwania ze skillu i z deprecated-apis.md. Kryterium: dokumentacja zestawu jest przed nagłówkami, a nagłówki przed pamięcią.
2. Opisz werdykt, gdy nazwa jest tylko na jednym pinie. Kryterium: taki przypadek nie jest opisany jako wspólny dla obu linii.
