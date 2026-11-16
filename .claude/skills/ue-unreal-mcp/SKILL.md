---
name: ue-unreal-mcp
description: "UE 5.8 Unreal MCP (Experimental): enable the ModelContextProtocol + AllToolsets plugins, start the in-editor MCP server, generate .mcp.json for Claude Code, discover toolsets safely. 5.8.4 only."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, unreal-specialist, devops-engineer]
engine-pin: "Unreal Engine 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. The files in `references/` are copied unchanged (MIT, Copyright (c) 2026 Epic Games, Inc.) from EpicGames/unreal-engine-skills-for-claude-code-plugin; licence: `docs/third-party-licenses/LICENSE-unreal-engine-skills-for-claude-code-plugin-MIT.txt`, notice: `THIRD_PARTY_NOTICES.md`. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** tools-programmer, unreal-specialist, devops-engineer
> **Pin:** Unreal Engine 5.8.4 only (not available on 5.7.4)

# Unreal MCP (Model Context Protocol server in the editor)

Unreal MCP embeds an MCP server in the Unreal Editor process so an MCP client such as Claude Code can call editor functionality (spawn actors, edit material instances, run automation tests, ...) as Tools over a local HTTP connection. Tools come from toolsets discovered by the Toolset Registry; Unreal MCP itself implements none, so the All Toolsets plugin (or individual toolset plugins) must be enabled. Plugin identifier in source, `.uplugin`, C++ and console commands: `ModelContextProtocol`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Not available (no plugin in the 5.7.4 engine; no 5.7 doc page). |
| UE 5.8.4 | Experimental (5.8 release notes: "MCP Server (Experimental)"). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `ModelContextProtocol` | Unreal MCP | 5.8.4 | 5.8.4: false |
| `AllToolsets` | All Toolsets | 5.8.4 | 5.8.4: false |
| `ToolsetRegistry` | Toolset Registry | 5.8.4 | 5.8.4: false |
| `Terminal` | Terminal | 5.8.4 | 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. This feature exists only on 5.8.4 - on a 5.7 pin stop and report `NOT ASSESSED - not available on the 5.7.4 pin`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Connecting this kit's agents (Claude Code) to a running 5.8.4 editor.
- Inspecting or changing editor state through Tools instead of asking the user to click.
- Diagnosing why the MCP server or a Tool does not appear.

## When not to use

Authoring new Tools -> `ue-mcp-toolsets`. Projects pinned to 5.7.4: the plugin does not exist there; use the kit's existing UnrealClaude/automation paths and report `NOT ASSESSED - Unreal MCP is 5.8-only`.

## Workflow

1. Confirm `project.yaml` `engine.version` is `"5.8"`. On 5.7 stop with `NOT ASSESSED` (do not back-port).
2. Enable **Unreal MCP** and **All Toolsets** in Edit > Plugins (Toolset Registry is enabled automatically), restart the editor. This edits the `.uproject` - lock it and ask "May I write this to [path]?" first.
3. Choose start mode: Editor Preferences > General > Model Context Protocol > **Auto Start Server** (default off), or console `ModelContextProtocol.StartServer [port]`, or command-line `-ModelContextProtocolStartServer` / `-ModelContextProtocolPort=N`. Default endpoint `http://127.0.0.1:8000/mcp`, server name `unreal-mcp`.
4. Generate the client config from the editor console: `ModelContextProtocol.GenerateClientConfig ClaudeCode` (also `Cursor`, `VSCode`, `Gemini`, `Codex`, `All`). It writes `.mcp.json` to the project root (JSON configs are merged; the Codex TOML is write-once). This is a repo file: show it and ask before committing.
5. Start the AI client from the directory that holds `.mcp.json` (project root for installed builds, workspace root for source builds). If it does not connect, start the editor (and server) first, then the client.
6. With tool search on (default `Enable Tool Search = true`), `tools/list` returns only `list_toolsets`, `describe_toolset`, `call_tool`: list toolsets, describe the one you need, then dispatch with `call_tool`.
7. Tool calls run serially on the game thread - do not overlap calls that touch the same asset; check every result for an explicit success.
8. After adding or changing toolsets run `ModelContextProtocol.RefreshTools`; new C++ `UFUNCTION`s need an editor restart (Live Coding does not add them).

## Verify

- Output Log shows the bind address/port/path at startup; raise verbosity with `Log LogModelContextProtocol Verbose`.
- Point the MCP Inspector (`npx @modelcontextprotocol/inspector`) at `http://127.0.0.1:8000/mcp` over Streamable HTTP and list the advertised tools.
- Ask a read-only question first (for example the selected actors) before any mutation.

## Gotchas

- Experimental: "many features are incomplete or missing"; APIs and data formats may change.
- HTTP and Server-Sent Events only; stdio and WebSocket are not supported.
- Loopback only by default and **no authentication layer** - never expose the port beyond the local machine.
- MCP Resources and Prompts are not advertised by any shipping toolset.
- In cooked/shipping builds the Toolset Registry adapter is editor-only; tools must be registered with `IModelContextProtocolModule::AddTool()`.
- Console variables documented by Epic: `ModelContextProtocol.WrapPODToolResultsInObject`, `.AudioResultOggFormat`, `.ProgressIntervalSeconds`, `.PaginationPageSize`, `.EnableAnalytics` (telemetry gate, default true).
- CCGS rules still apply: MCP edits bypass git, so acquire `tools/locks.py` locks on the touched content paths first and save before and after bulk changes.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Unreal MCP in Unreal Editor (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor?application_version=5.8)
- [UE 5.8 release notes - MCP Server](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#mcpserver(experimental))
- [Epic's MIT Claude Code plugin (adopted reference, see references/)](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin)
- Adopted Epic MIT references in this folder: `references/epic-unreal-mcp.md`, `references/epic-setup.md`, `references/epic-operations.md`

## Related skills

- `ue-mcp-toolsets`
- `ue-automation-tests`
- `ue-plugin-dev`
