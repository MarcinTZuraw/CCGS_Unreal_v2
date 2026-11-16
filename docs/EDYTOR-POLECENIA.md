# Katalog edytora

Sprawdzenie z 15 listopada 2026. Katalog poleceń `cfa` nie jest zainstalowany.

To jeden zrzut CodeFizz Editor Agent: polecenia planów oraz samouczki materiału, Niagara, szkieletu sterowania, animacji, MetaSound i Sound Cue. CodeFizz zostaje poza zestawem. Opis tamtej odmowy: [UNREALMCP.md](UNREALMCP.md). Reguły planu z poprzedniego katalogu zostają w [BLUEPRINT-POLECENIA.md](BLUEPRINT-POLECENIA.md). Edycja, gdy dyrekcja ją zleci, idzie przez UnrealClaude. Zgoda na skrypty zostaje wyłączona. Dźwięk zostaje u `audio-director`.

## Co zostaje

Zostają reguły edytora na linii 5.8 (UE 5.8.4). Nie powstaje z nich żaden zasób.

Plan, właściciel `ue-blueprint-specialist`:

- Komponent zadeklarowany w C++ albo w nadrzędnym Blueprint nie daje się usunąć ani przepiąć z poziomu dziecka. Usunięcie węzła w drzewie komponentów Blueprint podnosi jego dzieci do rodzica. Komponent dodany tylko na umieszczonym aktorze nie siedzi w obiekcie domyślnym klasy.
- Główny komponent jest komponentem sceny.
- Zmienna lokalna żyje w funkcji. Graf zdarzeń i makro jej nie przyjmują.
- Blueprint zachowuje co najmniej jeden graf zdarzeń.
- Usunięcie funkcji zostawia uszkodzone wywołania w innych grafach. Przed usunięciem odczytaj odwołania.
- Zmiana klasy nadrzędnej kompiluje plan od nowa. Błąd kompilacji zwykle znaczy, że węzeł wołał członka, który był tylko w starym rodzicu. Widżet ma osobną ścieżkę zmiany rodzica.
- Funkcja Pure nie ma pinów wykonania.

Materiał, Niagara, animacja i Control Rig, właściciel `technical-artist`:

- Tryb mieszania i model cieniowania ustawia się przy tworzeniu materiału. Zapis na ścieżkę, na której zasób już jest, wymaga osobnej zgody.
- Nazwa parametru instancji materiału jest identyczna z parametrem skalarnym albo wektorowym w rodzicu. Błędna nazwa pinu zostawia węzeł bez połączenia i bez błędu. Czarny materiał często znaczy, że nic nie dochodzi do wyjścia, albo że emisja jest zbyt niska, żeby ją zobaczyć.
- Moduł Niagara na złym stosie kompiluje się i nic nie robi. Emiter bez renderera nie rysuje cząstek. Nazwa wejścia modułu jest dokładna, łącznie ze spacjami. Ścieżka modułu jest pełną ścieżką zasobu, a pod `/Niagara/Modules/` segment nazwy bywa zdublowany. Emiter otwarty we własnym edytorze edytuje kopię przejściową.
- Przejście animacji bez reguły na pinie wejścia kompiluje się i nigdy nie może zostać podjęte. Maszyna dochodzi do stanu i z niego nie wychodzi. Reguła od końca sekwencji wymaga animacji bez pętli, bo zapętlona sekwencja nigdy się nie kończy. Zagnieżdżony graf adresuje się ścieżką ze slashem. Grafy reguł przejść nazywają się tak samo, więc sama nazwa `Transition` jest niejednoznaczna. Interfejs warstwy kompiluje się, zanim implementacja dostanie graf warstwy.
- Kompilacja Control Rig przy otwartej sekwencji poziomu, która ten rig zawiera, bywa przyczyną awarii edytora, gdy rig nie jest powiązany. Sequencer wiąże skompilowany rig, gdy tryb animacji jest aktywny.

Dźwięk, właściciele `audio-director` i `sound-designer`:

- Łata MetaSound nie ma formatu wyjściowego i sama nie gra.
- Sound Cue wymaga korzenia, osiągalnych węzłów, zapełnionych slotów dzieci i fali w odtwarzaczu fali.
- Te reguły nie przenoszą dźwięku poza dział audio.

Siatka i tekstura nie są w całości opisane przez refleksję właściwości. Zrzut JSON nie zastępuje takiego zasobu.

Dalsze reguły Mutable, roślinności, krajobrazu, partycji świata, wejścia, widżetów i tabel są w [SWIAT-DANE.md](SWIAT-DANE.md).

## Co idzie do kubła

Reszta katalogu nie wchodzi do zestawu i nie jest treścią projektu.

- Wszystkie polecenia `cfa`, w tym eksport, odbudowę i łatanie grafu, `health_check` oraz folder `Saved/CodeFizzEditorAgent`.
- Umiejętności AI, które same składają materiał, efekt, postać, animację albo dźwięk.
- Notatnik HLSL Niagara.
- Progi układu grafu z tego katalogu, w tym przewód dłuższy niż 2000 jednostek.
- Nazwy z przykładów: `BP_ConveyorSplitter`, `BP_MinerT2`, `InteractableActor`, `MinerActor`, `MassProcessor`, `BP_Door`, `WBP_CFADemo`, `M_Glow`, `M_Glass`, `MI_Glow_Hot`, `NS_Sparks`, `NS_Fire`, `ABP_Hero`, `SK_Hero`, `AM_Attack`, `CR_Hero`, `MS_Song`, `MSP_Voice`, `SC_Footstep`, `SM_Rock`, `PCG_Forest`.

To nie zmienia pinu.
