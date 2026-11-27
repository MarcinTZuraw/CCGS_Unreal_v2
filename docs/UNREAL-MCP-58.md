# Serwer MCP wbudowany w Unreal Engine 5.8.4

Sprawdzone 27 listopada 2026 na UE 5.8.4 (CL 58902052) na pustym projekcie C++. W UE 5.7.4 tych wtyczek nie ma.

## Wtyczki

Wszystkie są oznaczone jako Experimental i domyślnie wyłączone (`EnabledByDefault: false`). Projekt gry włącza je w `.uproject`:

```json
"Plugins": [
  {"Name": "ModelContextProtocol", "Enabled": true},
  {"Name": "AllToolsets", "Enabled": true}
]
```

- `ModelContextProtocol`: serwer HTTP (streamable HTTP, tylko localhost). Zależy od `ToolsetRegistry`.
- `AllToolsets`: meta-wtyczka, która włącza 21 zestawów narzędzi (toolsetów), między innymi automatyzację testów.

## Start serwera

Ustawienia `UModelContextProtocolSettings` są zapisywane w `EditorPerProjectUserSettings`: `ServerPortNumber=8000`, `bAutoStartServer=false`, `bEnableToolSearch=true`. Serwer startuje z flagami edytora:

```
UnrealEditor.exe <projekt>.uproject -ModelContextProtocolStartServer -ModelContextProtocolPort=8123
```

Wpis dla Claude Code (w folderze, z którego startuje sesja) tworzy:

```
python tools/ue_run.py mcp --port 8123 --write .mcp.json
```

Wpis to `{"type": "http", "url": "http://127.0.0.1:8123/mcp"}`. Bez tokenów. Port bierze się z `--port`, potem z `engine.mcp_port_5_8` w `project.local.yaml`, a na końcu jest 8000. To samo daje polecenie konsoli edytora `ModelContextProtocol.GenerateClientConfig ClaudeCode`, które zapisuje `.mcp.json` w folderze projektu gry.

## Co widzi agent

W trybie wyszukiwania narzędzi (`bEnableToolSearch=true`) serwer wystawia trzy narzędzia: `list_toolsets`, `describe_toolset(toolset_name)` i `call_tool(toolset_name, tool_name, arguments)`.

Dowód z 27 listopada 2026: serwer odpowiedział po około 10 sekundach od startu edytora. Wywołanie `call_tool` z `AutomationTestToolset` / `RunTests` i filtrem jednego testu projektu zwróciło `Success`.

## Zasady

- Tylko 5.8.4. Na 5.7.4 mostem do edytora zostaje opcjonalne [UnrealClaude](UNREALCLAUDE.md) albo uruchamianie bez okna przez `python tools/ue_run.py python|test`.
- Serwer słucha tylko na 127.0.0.1. Nie wystawiaj portu na zewnątrz i nie dopisuj tokenów do `.mcp.json` w repozytorium.
- Wtyczki są eksperymentalne, więc ich API może się zmienić w kolejnej wersji silnika. Przed podbiciem pinu sprawdź je ponownie.
