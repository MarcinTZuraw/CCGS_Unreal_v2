---
name: ue-unreal-mcp
description: "UE 5.8 Unreal MCP (Experimental): enable the ModelContextProtocol + AllToolsets plugins, start the in-editor MCP server, generate .mcp.json for Claude Code. MUST use when agents drive the editor through the 5.8 Unreal MCP plugin."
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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when agents drive the editor through the 5.8 Unreal MCP plugin. Do NOT use it for: Authoring new Tools -> `ue-mcp-toolsets`. Projects pinned to 5.7.4: the plugin does not exist there; use the kit's existing UnrealClaude/automation ...

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Confirm `project.yaml` `engine.version` is `"5.8"`. On 5.7 stop with `NOT ASSESSED` (do not back-port).
3. Enable Unreal MCP and All Toolsets in Edit > Plugins (Toolset Registry is enabled automatically), restart the editor. This edits the `.uproject` - ...
4. Choose start mode: Editor Preferences > General > Model Context Protocol > Auto Start Server (default off), or console ...
5. Generate the client config from the editor console: `ModelContextProtocol.GenerateClientConfig ClaudeCode` (also `Cursor`, `VSCode`, `Gemini`, ...
6. Start the AI client from the directory that holds `.mcp.json` (project root for installed builds, workspace root for source builds). If it does not ...
7. With tool search on (default `Enable Tool Search = true`), `tools/list` returns only `list_toolsets`, `describe_toolset`, `call_tool`: list toolsets, ...
8. Tool calls run serially on the game thread - do not overlap calls that touch the same asset; check every result for an explicit success.
9. After adding or changing toolsets run `ModelContextProtocol.RefreshTools`; new C++ `UFUNCTION`s need an editor restart (Live Coding does not add ...
10. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER use the MCP plugin on a 5.7 pin; NEVER expose it beyond localhost.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the plugin state on 5.8.4, the logged MCP calls and their editor results.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] 5.8-only usage is enforced
- [ ] Calls are logged
- [ ] Write actions are reviewed
- [ ] Output Log shows the bind address/port/path at startup; raise verbosity with `Log LogModelContextProtocol Verbose`.
- [ ] Point the MCP Inspector (`npx @modelcontextprotocol/inspector`) at `http://127.0.0.1:8000/mcp` over Streamable HTTP and list the advertised tools.
- [ ] Ask a read-only question first (for example the selected actors) before any mutation.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Not available (no plugin in the 5.7.4 engine; no 5.7 doc page). |
| 5.8.4 | Experimental (5.8 release notes: "MCP Server (Experimental)"). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `ModelContextProtocol` (Unreal MCP): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `AllToolsets` (All Toolsets): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `ToolsetRegistry` (Toolset Registry): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `Terminal` (Terminal): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- http://127.0.0.1:8000/mcp
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#mcpserver(experimental)
- https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin
- Repository: `tools/locks.py`
<!-- skill-contract:end -->
