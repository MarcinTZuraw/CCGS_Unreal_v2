# Katalog narzędzi edytora

Sprawdzenie z 15 listopada 2026. Katalog poleceń `cfa` nie jest zainstalowany.

To jeden zrzut CodeFizz Editor Agent: konsola, kontrola wersji, ślad wydajności, pakowanie, sesja gry, automatyzacja interfejsu edytora, generowanie obrazu i Python w edytorze. CodeFizz zostaje poza zestawem. Opis tamtej odmowy: [UNREALMCP.md](UNREALMCP.md). Zgoda na skrypty i komendę konsoli zostaje przy UnrealClaude: [UNREALCLAUDE.md](UNREALCLAUDE.md).

## Co zostaje

Zostają reguły edytora na linii 5.8 (UE 5.8.4). Nie powstaje z nich żadne ustawienie projektu. Właściciel konsoli zostaje `tools-programmer`. Właściciel śladu zostaje `performance-analyst`.

Konsola:

- Nazwę polecenia bierze się z listy, zanim cokolwiek pójdzie do wykonania. Dopasowanie metadanych jest dokładne.
- Rejestr `IConsoleManager` nie obejmuje procedur `FSelfRegisteringExec`. `stat`, `show`, `Quit`, `Travel`, `Open` i większość poleceń `Dump` może być poza rejestrem, a i tak się wykonuje. Brak w rejestrze nie znaczy, że polecenia nie ma.
- `help` w edytorze na Windowsie zapisuje `Saved/ConsoleHelp.html` i otwiera przeglądarkę. Lista poleceń daje ten sam tekst pomocy.
- `Quit` i `Exit` zamykają edytor. `Travel` i `Open` zmieniają mapę. `RestartLevel` przeładowuje sesję w edytorze. `obj gc` wymusza zbiórkę śmieci.
- Zapis zmiennej konsoli idzie z priorytetem konsoli, najwyższym. Po zapisie jest odczyt: silnik może przyciąć albo odrzucić wartość. Zmienna tylko do odczytu ustawia się w ini albo w linii poleceń, a potem edytor wstaje od nowa. Typ wartości to int, float, bool albo string.
- Poziom kategorii dziennika obowiązuje do zamknięcia edytora. Kategoria skompilowana z niższym sufitem zostaje na tym suficie. W 5.7 i 5.8 silnik dopisuje przy tym Ensure. Pin jest 5.8.

Kontrola wersji i ślad:

- Dostawca Git nie ma check-out. Źródła zestawu są w gicie. Listy zmian, półki i wycofanie zasobów z tego katalogu nie wchodzą.
- Koszt klatki pochodzi ze śladu `.utrace`. Domyślne 60 klatek w tym katalogu nie jest budżetem projektu. Kanały śladu włącza się pod jedno badanie. Pamięć stron wirtualnych cieni rozdziela strony z cache od stron rysowanych od nowa.

Sieć:

- Zapis zreplikowanej właściwości na serwerze dochodzi do klientów. Cheat wykonuje się na konsoli lokalnego gracza. `God`, `Fly` i `Slomo` nie są mechaniką projektu.

## Co idzie do kubła

Reszta katalogu nie wchodzi do zestawu.

- Wszystkie polecenia `cfa`, w tym wykonywanie konsoli, ustawianie cvar, pakowanie, gotowanie, start urządzenia i kliknięcia w interfejs edytora.
- Python w edytorze i `execute_python`. `run_console_command` w UnrealClaude zostaje ukryte, bo tą drogą da się uruchomić Pythona. Zgoda na skrypty zostaje wyłączona.
- Generowanie obrazu przez OpenRouter. Obraz, ikona i concept art zostają w Blenderze 5.2.
- Nazwy z przykładów: `DumpMassMemory`, `BP_Miner`, `StoredAmount`, `ConveyorProcessor`, `MassProcessor`.

To nie zmienia pinu.
