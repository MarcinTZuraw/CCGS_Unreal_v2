# Prompty agenta `ue-blueprint-specialist`

Licencja: `wlasny_PP`

Pięć krótkich promptów. Każdy ma jedno miejsce, jeden kontekst, jedną zasadę, jeden czasownik, precyzyjny zakres, oczekiwane wejście i mierzalne kryterium sukcesu. Duże zadanie jest podzielone na punkty, a każdy punkt ma kryterium. Nieudany punkt startuje od nowa. Następny punkt czeka. Prompt nie dopisuje faktu do `PROJECT_TRUTH.md`. Brak zgody na skrypt zostaje brakiem zgody.

## ue-blueprint-specialist-01

- **Skill:** `ue5-blueprint-specialist`
- **Czasownik:** Zweryfikuj
- **Miejsce:** `docs/BLUEPRINT-POLECENIA.md`
- **Kontekst:** Katalog planu Blueprint i 10 poleceń struktur nie jest zainstalowany. Zostają reguły edytora na linii 5.8: odczyt klasy nadrzędnej, widżet jako zmienna przed zdarzeniem powiązanym, kompilacja i odczyt grafu, nazwa wewnętrzna wyliczenia, jeden początkowy członek struktury.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko te pięć reguł z docs/BLUEPRINT-POLECENIA.md porównane z procedurą w skillu ue5-blueprint-specialist, na pinach 5.7.4 i 5.8.4. Poza zakresem jest tworzenie planu, spawnera, menu i struktury łupu oraz instalacja katalogu poleceń.
- **Wejście:** docs/BLUEPRINT-POLECENIA.md, .claude/skills/ue5-blueprint-specialist/SKILL.md i tools/UE_BP_COMPILE_REPORT.md.
- **Kryterium sukcesu:** Każda z pięciu reguł ma cytat z dokumentu i adnotację, czy skill ją powtarza. Żaden Blueprint nie został utworzony ani zmieniony.

### Punkty

1. Wypisz pięć reguł z BLUEPRINT-POLECENIA.md. Kryterium: lista jest kompletna i cytowana.
2. Porównaj je ze skillem. Kryterium: brakująca reguła jest luką skillu, nie nową mechaniką projektu.

## ue-blueprint-specialist-02

- **Skill:** `ue5-blueprint-specialist`
- **Czasownik:** Oznacz
- **Miejsce:** `docs/BLUEPRINT-POLECENIA.md`
- **Kontekst:** Nazwy z przykładów katalogu planu Blueprint nie są treścią projektu. Katalog nie tworzy planu, spawnera, menu, wyliczenia ruchu ani struktury łupu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko oznaczenie nazw przykładowych z docs/BLUEPRINT-POLECENIA.md i ze skillu ue5-blueprint-specialist, które nie są treścią projektu. Poza zakresem jest tworzenie tych assetów i przenoszenie nazw do designu gry.
- **Wejście:** docs/BLUEPRINT-POLECENIA.md i .claude/skills/ue5-blueprint-specialist/SKILL.md.
- **Kryterium sukcesu:** Lista nazw przykładowych jest skończona i każda ma etykietę „nie jest treścią projektu”. Żaden asset o takiej nazwie nie powstał.

### Punkty

1. Wypisz nazwy przykładów z dokumentu i ze skillu. Kryterium: każda nazwa ma cytat.
2. Oznacz je jako poza treścią projektu. Kryterium: żadna nie zostaje użyta jako fakt o grze.

## ue-blueprint-specialist-03

- **Skill:** `ue-bp-cpp-boundary`
- **Czasownik:** Rozdziel
- **Miejsce:** `docs/PROMPTY.md`
- **Kontekst:** Przy przeniesieniu planu do C++ Blueprint zostaje nietknięty. To, czego nie da się przenieść, jest oznaczone. Kompilacja czeka na wybór linii silnika i na zgodę na skrypt.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko podział z skillu ue-bp-cpp-boundary i z docs/PROMPTY.md: co zostaje w Blueprincie, co może iść do C++, a czego nie da się przenieść i trzeba oznaczyć. Poza zakresem jest edycja grafu, kompilacja i usuwanie Blueprintu po przeniesieniu.
- **Wejście:** docs/PROMPTY.md i .claude/skills/ue-bp-cpp-boundary/SKILL.md.
- **Kryterium sukcesu:** Tabela ma trzy kolumny: zostaje w BP, kandydat do C++, nieprzenoszalne. Blueprint nie jest ruszany. Kompilacja nie startuje.

### Punkty

1. Wypisz kryteria granicy ze skillu. Kryterium: każde kryterium ma cytat.
2. Dodaj regułę z PROMPTY.md o nietkniętym Blueprincie i o oznaczaniu reszty. Kryterium: obie reguły są w tabeli.

## ue-blueprint-specialist-04

- **Skill:** `ue-bp-cpp-boundary`
- **Czasownik:** Wypisz
- **Miejsce:** `.claude/skills/ue-bp-cpp-boundary/SKILL.md`
- **Kontekst:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Kompilacja czeka na zgodę na skrypt. Zgoda zostaje wyłączona, dopóki jej nie ma.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko specyfikatory UFUNCTION i UPROPERTY potrzebne do ekspozycji C++ według skillu ue-bp-cpp-boundary, bez przenoszenia grafu i bez kompilacji. Poza zakresem jest zmiana nagłówków projektu i usuwanie węzłów Blueprint.
- **Wejście:** .claude/skills/ue-bp-cpp-boundary/SKILL.md i .claude/skills/ue-cpp-conventions/SKILL.md jako odczyt konwencji, bez edycji.
- **Kryterium sukcesu:** Lista specyfikatorów ma źródło albo NOT SOURCEABLE na obu pinach. Graf Blueprint nie został zmieniony. UBT nie startuje.

### Punkty

1. Wypisz specyfikatory i typowe pułapki ze skillu. Kryterium: każda nazwa ma cytat albo NOT SOURCEABLE.
2. Oznacz te, które skill wiąże z natywnym zdarzeniem albo z data-only Blueprint. Kryterium: podział jest w tabeli.

## ue-blueprint-specialist-05

- **Skill:** `ue5-blueprint-specialist`
- **Czasownik:** Potwierdź
- **Miejsce:** `docs/BLUEPRINT-POLECENIA.md`
- **Kontekst:** Katalog planu Blueprint i 10 poleceń struktur nie jest zainstalowany. To nie zmienia pinu.
- **Zasada:** Piny zostają Unreal Engine 5.7.4 i 5.8.4. Brak zgody na skrypt zostaje brakiem zgody.
- **Zakres:** Tylko potwierdzenie, że katalog poleceń nie jest zainstalowany i że skill ue5-blueprint-specialist nie ma prawa traktować go jako dostępnego narzędzia ani tworzyć z niego spawnera, menu albo struktury łupu. Poza zakresem jest instalacja katalogu i budowa tych zasobów.
- **Wejście:** docs/BLUEPRINT-POLECENIA.md, PROJECT_TRUTH.md i .claude/skills/ue5-blueprint-specialist/SKILL.md.
- **Kryterium sukcesu:** Werdykt cytuje, że katalog nie jest zainstalowany. W skillu oznaczone są miejsca, które zakładałyby jego obecność. Nic nie zostało zainstalowane ani utworzone.

### Punkty

1. Zacytuj zdanie o braku instalacji z dokumentu i z prawdy projektu. Kryterium: oba źródła są zgodne albo rozjazd jest nazwany.
2. Oznacz w skillu kroki, które wołałyby nieistniejący katalog. Kryterium: te kroki są zablokowane.
