# MCP server built into Unreal Engine 5.8.4

Checked on 27 November 2026 on UE 5.8.4 (CL 58902052) on an empty C++ project. Those plugins are not in UE 5.7.4.

## Plugins

All are marked Experimental and off by default (`EnabledByDefault: false`). The game project enables them in `.uproject`:

```json
"Plugins": [
  {"Name": "ModelContextProtocol", "Enabled": true},
  {"Name": "AllToolsets", "Enabled": true}
]
```

- `ModelContextProtocol`: HTTP server (streamable HTTP, localhost only). Depends on `ToolsetRegistry`.
- `AllToolsets`: a meta-plugin that enables 21 toolsets, including test automation.

## Server start

`UModelContextProtocolSettings` are stored in `EditorPerProjectUserSettings`: `ServerPortNumber=8000`, `bAutoStartServer=false`, `bEnableToolSearch=true`. The server starts with editor flags:

```
UnrealEditor.exe <projekt>.uproject -ModelContextProtocolStartServer -ModelContextProtocolPort=8123
```

The Claude Code entry (in the folder the session starts from) is created by:

```
python tools/ue_run.py mcp --port 8123 --write .mcp.json
```

The entry is `{"type": "http", "url": "http://127.0.0.1:8123/mcp"}`. No tokens. The port comes from `--port`, then from `engine.mcp_port_5_8` in `project.local.yaml`, and finally it is 8000. The same result comes from the editor console command `ModelContextProtocol.GenerateClientConfig ClaudeCode`, which writes `.mcp.json` in the game project folder.

## What the agent sees

In tool-search mode (`bEnableToolSearch=true`) the server exposes three tools: `list_toolsets`, `describe_toolset(toolset_name)`, and `call_tool(toolset_name, tool_name, arguments)`.

Evidence from 27 November 2026: the server answered about 10 seconds after the editor started. A `call_tool` call with `AutomationTestToolset` / `RunTests` and a filter of one project test returned `Success`.

## Rules

- 5.8.4 only. On 5.7.4 the bridge to the editor stays the optional [UnrealClaude](UNREALCLAUDE.md), or a windowless run through `python tools/ue_run.py python|test`.
- The server listens only on 127.0.0.1. Do not expose the port outside, and do not add tokens to `.mcp.json` in the repository.
- The plugins are experimental, so their API can change in the next engine version. Check them again before raising the pin.
