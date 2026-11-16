# UnrealClaude

Wtyczka edytora, która łączy Claude Code z Unrealem przez MCP. Źródło jest w tym zestawie. Binariów tu nie ma: ta maszyna nie ma edytora Unreal, a wtyczka kompiluje się ze źródeł.

## Co jest zainstalowane

| | |
|---|---|
| Katalog | `Plugins/UnrealClaude` (brak w repozytorium przy scaleniu 2026-11-16) |
| Pin | `Plugins/unrealclaude-pin.json` (brak w repozytorium przy scaleniu 2026-11-16) |
| Upstream | https://github.com/Natfii/UnrealClaude `1f978379f0ff9d3af2b3e4032131cc003fa04dcb` |
| Wersja wtyczki | 1.5.1 |
| Licencja | MIT, `Plugins/UnrealClaude/LICENSE` (brak w repozytorium przy scaleniu 2026-11-16) |
| Most MCP | https://github.com/Natfii/ue5-mcp-bridge `e7c96c617143f43070d47e41d3783a449d2519a4`, pakiet `ue5-mcp-server` 1.5.0 |
| Konfiguracja Claude Code | [.mcp.json](../.mcp.json) |

`UnrealClaude.uplugin` deklaruje `EngineVersion` **5.7.0**. Zatwierdzone piny projektu to **Unreal Engine 5.7.4** i **Unreal Engine 5.8.4** (decyzja właściciela 2026-11-16). Deklaracja wtyczki nie jest zmianą pinów. Luka: [production/gaps/GAP-002-unrealclaude-silnik.md](../production/gaps/GAP-002-unrealclaude-silnik.md). Osobna luka o UE 5.7.4 zostaje otwarta: [production/gaps/GAP-001-pin-silnika.md](../production/gaps/GAP-001-pin-silnika.md).

Most zna aktorów, Blueprinty, poziomy, materiały, zasoby i kontekst dokumentacji UE 5.7. Ten kontekst opisuje 5.7. Nie przepisuje pinów.

## Most MCP

Z katalogu zestawu:

```bash
python tools/install_unrealclaude.py
```

`python tools/install_unrealclaude.py --check` tylko sprawdza pin i pliki. Node 18+ jest wymagany (tu: Node 22). `node_modules` nie wchodzi do gita.

Claude Code czyta `.mcp.json`, gdy katalogiem projektu jest ten zestaw. Serwer `unrealclaude` uruchamia `node` na `Plugins/UnrealClaude/Resources/mcp-bridge/index.js` i łączy się z `http://localhost:3000`. Ten adres otwiera wtyczka w edytorze. Bez otwartego edytora most wstaje, ale narzędzia nie dochodzą do Unreala.

Claude Code CLI (`npm install -g @anthropic-ai/claude-code` i `claude auth login`) zostaje na maszynie użytkownika. Tu nie logujemy się na konto Anthropic.

## Kompilacja w edytorze 5.7

Upstream nie dołącza gotowych binariów do źródeł. Na Linuxie i macOS buduje się wtyczkę przez RunUAT, potem kopiuje wynik do `Plugins/UnrealClaude` projektu gry albo do `Engine/Plugins/Marketplace/UnrealClaude`. Na Windowsie upstream publikuje też paczkę Win64 1.5.1. Tego archiwum tu nie ma.

Przykład Linux, gdy silnik 5.7 jest zainstalowany:

```bash
"$UE_ROOT/Engine/Build/BatchFiles/RunUAT.sh" BuildPlugin \
  -Plugin="$KIT/Plugins/UnrealClaude/UnrealClaude.uplugin" \
  -Package="$KIT/Saved/UnrealClaude-Linux" \
  -TargetPlatforms=Linux
```

W edytorze panel jest pod Tools → Claude Assistant. Sesje zapisują się w `Saved/UnrealClaude/` projektu gry.

## Zgoda na skrypty i kompilację

`bAutoApproveScripts` w `UnrealClaudeSettings.h` zostaje `false`. Wykonanie skryptu, komenda konsoli i kompilacja C++ przez Live Coding przechodzą przez okno zgody w edytorze. Odmowa zwraca „Script execution denied by user”.

`execute_script` i `run_console_command` zostają na liście ukrytej w `tool-router.js`. Da się je wywołać po nazwie, nadal za zgodą. Nie włączamy auto-approve i nie odkrywamy `run_console_command`: ta komenda może uruchomić Pythona w edytorze. Granica rejestru konsoli i polecenia, które zamykają edytor albo zmieniają mapę: [NARZEDZIA-EDYTORA.md](NARZEDZIA-EDYTORA.md).
