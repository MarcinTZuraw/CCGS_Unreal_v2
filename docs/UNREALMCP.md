# UnrealMCP

Sprawdzenie z 15 listopada 2026. UnrealMCP nie jest zainstalowane.

Źródło: https://github.com/aadeshrao123/Unreal-MCP. To edycja społecznościowa CodeFizz Editor Agent. Licencja w tym repozytorium: MPL-2.0. Wtyczki nie skopiowano, więc licencja nie wchodzi do `docs/third-party-licenses/`.

## Co zostaje w CCGS

Zostaje to, co zestaw już ma.

- Edytor Unreal: [UnrealClaude](UNREALCLAUDE.md). Zgoda na skrypty wyłączona. `execute_script` i `run_console_command` zostają ukryte. Port mostu to 3000 i otwiera go edytor.
- Modelowanie, obraz i concept art: darmowy Blender 5.2. OpenRouter nie wchodzi w skład zestawu.
- Piny zostają Unreal Engine 5.7.4 i 5.8.4.

Autor tego repozytorium pisze, że na UE 5.8 Epic ma własny, eksperymentalny serwer MCP, tylko na localhost. Ten serwer sprawdzono 27 listopada 2026 na 5.8.4 i działa. Opis i polecenia: [UNREAL-MCP-58.md](UNREAL-MCP-58.md).

## Co idzie do kubła

Reszta dokumentu nie wchodzi do zestawu.

- Pakiet Pythona `unrealmcp` (`pip install unrealmcp`). To osobny Python MCP. Zestaw go nie potrzebuje.
- Polecenie `execute_python`. Uruchamia dowolny Python w edytorze.
- CLI `ue-cli` i `npm install -g unrealcli`. Klient jest bez Pythona, ale stawia tę samą wtyczkę `UnrealMCPBridge` i ten sam zestaw poleceń, łącznie z `execute_python`.
- Drugi most TCP na `localhost:55557`.
- Katalog 288 poleceń jako treść gry: materiały, Blueprinty, Niagara, StateTree, Mass, tabele danych, przykłady `CopperOre`, `IronIngot`, `BP_HealthPickup`. Tych nazw w projekcie nie ma.
- Konfiguracje Windsurf, Zed, Amazon Q, Gemini, JetBrains i VS Code.
- Instrukcja dopisywania własnych poleceń i oferta wdrożenia dla studia.
- CodeFizz Pro. Tam są między innymi audio i MetaSounds. Dźwięk zostaje u działu audio i nadal wymaga uzgodnienia.

## Wersja silnika

Sekcja wymagań tego repozytorium podaje Unreal Engine 5.7, sprawdzone na 5.7, z dopiskiem, że wcześniejsze 5.x mogą działać. Tabela edycji społecznościowej mówi „zbuduj sam”. Binarne 5.6, 5.7 i 5.8 autor przypisuje wersji Pro. Zestaw nie ma `.uproject`. Wtyczki nie ma w `Plugins/UnrealMCP`. To nie zmienia pinu.

Pomiar wydajności z tej listy nie staje się budżetem. Pakiet `world-optimization` nadal bierze liczby tylko z istniejącego pliku.

Luka: [production/gaps/GAP-005-unrealmcp.md](../production/gaps/GAP-005-unrealmcp.md).
