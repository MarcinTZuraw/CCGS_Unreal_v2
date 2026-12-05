# UnrealClaude

An editor plugin that connects Claude Code to Unreal through MCP. The source is in this kit. There are no binaries here: the plugin compiles from source in the UE 5.7.4 editor (engine path: `python tools/ue_engine_path.py`).

## What is installed

| | |
|---|---|
| Directory | `Plugins/UnrealClaude` (on disk since 2026-11-17, not in git yet) |
| Pin | `Plugins/unrealclaude-pin.json` (on disk since 2026-11-17, not in git yet) |
| Upstream | https://github.com/Natfii/UnrealClaude `1f978379f0ff9d3af2b3e4032131cc003fa04dcb` |
| Plugin version | 1.5.1 |
| License | MIT, `Plugins/UnrealClaude/LICENSE` |
| MCP bridge | https://github.com/Natfii/ue5-mcp-bridge `e7c96c617143f43070d47e41d3783a449d2519a4`, package `ue5-mcp-server` 1.5.0 |
| Claude Code configuration | [.mcp.json](../.mcp.json) |

`UnrealClaude.uplugin` declares `EngineVersion` **5.7.0**. The approved project pins are **Unreal Engine 5.7.4** and **Unreal Engine 5.8.4** (owner decision 2026-11-16). The plugin declaration is not a change of the pins. Gap: [production/gaps/GAP-002-unrealclaude-silnik.md](../production/gaps/GAP-002-unrealclaude-silnik.md). A separate gap about UE 5.7.4 stays open: [production/gaps/GAP-001-pin-silnika.md](../production/gaps/GAP-001-pin-silnika.md).

The bridge knows actors, Blueprints, levels, materials, assets, and the UE 5.7 documentation context. That context describes 5.7. It does not rewrite the pins.

## MCP bridge

From the kit directory:

```bash
python tools/install_unrealclaude.py
```

`python tools/install_unrealclaude.py --check` only checks the pin and the files. Node 18+ is required (here: Node 22). `node_modules` does not enter git.

Claude Code reads `.mcp.json` when the project directory is this kit. The `unrealclaude` server runs `node` on `Plugins/UnrealClaude/Resources/mcp-bridge/index.js` and connects to `http://localhost:3000`. The plugin in the editor opens that address. Without an open editor the bridge comes up, but the tools do not reach Unreal.

The Claude Code CLI (`npm install -g @anthropic-ai/claude-code` and `claude auth login`) stays on the user's machine. We do not log in to an Anthropic account here.

## Compilation in the 5.7 editor

Upstream does not ship ready binaries with the sources. On Linux and macOS the plugin is built with RunUAT, then the result is copied to the game project's `Plugins/UnrealClaude` or to `Engine/Plugins/Marketplace/UnrealClaude`. On Windows upstream also publishes a Win64 1.5.1 package. That archive is not here.

Linux example, when engine 5.7 is installed:

```bash
"$UE_ROOT/Engine/Build/BatchFiles/RunUAT.sh" BuildPlugin \
  -Plugin="$KIT/Plugins/UnrealClaude/UnrealClaude.uplugin" \
  -Package="$KIT/Saved/UnrealClaude-Linux" \
  -TargetPlatforms=Linux
```

In the editor the panel is under Tools → Claude Assistant. Sessions are saved in the game project's `Saved/UnrealClaude/`.

## Script and compile consent

`bAutoApproveScripts` in `UnrealClaudeSettings.h` stays `false`. Script execution, a console command, and C++ compilation through Live Coding go through a consent window in the editor. A refusal returns "Script execution denied by user".

`execute_script` and `run_console_command` stay on the hidden list in `tool-router.js`. They can be called by name, still with consent. We do not enable auto-approve and we do not uncover `run_console_command`: that command can start Python in the editor. The console-registry boundary and the commands that close the editor or change the map: [NARZEDZIA-EDYTORA.md](NARZEDZIA-EDYTORA.md).
