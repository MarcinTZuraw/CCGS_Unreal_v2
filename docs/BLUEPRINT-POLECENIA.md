# Katalog planu i struktur Blueprint

Sprawdzenie z 15 listopada 2026. Katalog poleceń `cfa` nie jest zainstalowany.

To dwa fragmenty CodeFizz Editor Agent: samouczek planu od zera oraz 10 poleceń dla `UserDefinedStruct` i `UserDefinedEnum`. CodeFizz zostaje poza zestawem. Opis tamtej odmowy: [UNREALMCP.md](UNREALMCP.md). Edycja Blueprintów, gdy dyrekcja ją zleci, idzie przez UnrealClaude. Zgoda na skrypty zostaje wyłączona.

## Co zostaje

Zostają reguły edytora na linii 5.8 (UE 5.8.4). Nie powstaje z nich żaden zasób.

- Nieznana klasa nadrzędna nie powstaje przez zgadywanie. Najpierw odczyt klasy, która jest w silniku albo w projekcie. Wywołanie tworzenia przy złym rodzicu kończy się błędem.
- Widżet UMG musi być oznaczony jako zmienna, zanim zdarzenie powiązane może się do niego odwołać. Potem Blueprint trzeba skompilować.
- Wywołanie dyspozytora zdarzeń wymaga, żeby dyspozytor już istniał.
- Po złożeniu grafu kolejność jest taka: kompilacja, potem odczyt grafu, zmiennych i komponentów. Sukces zgłasza się z tego odczytu.
- Wyliczenie Blueprint trzyma w odwołaniach nazwę wewnętrzną. Zmiana nazwy wyświetlanej zostawia te odwołania w mocy.
- Nowa struktura Blueprint startuje z jednym członkiem typu bool. Ostatniego członka nie usuwa się. Przed zmianą odczytaj listę członków.

Właścicielem wzorca zostaje `ue-blueprint-specialist`. Dalsze reguły planu, materiałów, Niagara, animacji i dźwięku są w [EDYTOR-POLECENIA.md](EDYTOR-POLECENIA.md).

## Co idzie do kubła

Reszta katalogu nie wchodzi do zestawu i nie jest treścią projektu.

- Wszystkie polecenia `cfa` z samouczka i z listy struktur, w tym `build_blueprint_graph`, `create_blueprint`, `create_enum` i `create_blueprint_struct`.
- Umiejętność AI, która po instalacji sama wydaje te polecenia.
- Zachowanie narzędzia: automatyczne układanie węzłów, `rollback_on_error`, `arrange_blueprint_graph`, `health_check` i wybór jednego z wielu edytorów.
- Wzmianka o wtyczce 2.18.0.
- Nazwy z przykładów: `BP_Spawner`, `SpawnCount`, `Target`, `Points`, `Health`, `BillboardComponent`, `GetSpawnBudget`, `WBP_Menu`, `PlayButton`, `OnSpawned`, `E_MoveMode`, `Walk`, `Run`, `Crouch`, `Sprint`, `Sneak`, `S_Loot`, `ItemId`, `DropChance`.

To nie zmienia pinu.
