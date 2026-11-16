---
name: ue-editor-bridge-574
description: "Driving the UE 5.7.4 editor without Unreal MCP (5.8-only): Epic's Python Editor Script Plugin (-run=pythonscript, -ExecutePythonScript) and Remote Control API over HTTP (WebControl.StartServer, port 30010)."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, unreal-specialist, devops-engineer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** tools-programmer, unreal-specialist, devops-engineer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Editor bridge on UE 5.7.4 (no official MCP): Python and Remote Control

Unreal MCP ships only with 5.8. On the 5.7.4 pin an agent can still reach the editor through two Epic-documented paths: Python scripts run by the editor (batch, headless via UnrealEditor-Cmd) and the Remote Control API, an HTTP server inside the editor that reads/writes properties and calls functions. Third-party MCP bridges are a separate owner decision (UnrealClaude is pending; chongdashu/unreal-mcp has no licence and must not be copied; EngineWire/ChiR24 and db-lyon/ue-mcp are MIT but not vetted in this kit).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Official paths: Python Editor Script Plugin and Remote Control API (no Unreal MCP plugin in 5.7.4). |
| UE 5.8.4 | Same paths exist; prefer `ue-unreal-mcp` for agent tool calls. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `PythonScriptPlugin` | Python Editor Script Plugin | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `EditorScriptingUtilities` | Editor Scripting Utilities | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |
| `RemoteControl` | Remote Control API | 5.7.4 and 5.8.4 | 5.7.4: not set; 5.8.4: not set |
| `RemoteControlWebInterface` | Remote Control Web Interface | 5.7.4 and 5.8.4 | 5.7.4: not set; 5.8.4: not set |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Automating editor work on a 5.7.4 project (batch imports, validation, property edits).
- Choosing an editor bridge for agents on 5.7.4.

## When not to use

5.8.4 projects with Unreal MCP enabled -> `ue-unreal-mcp`. Commandlets the kit already wraps (`tools/ue_data_validation.py`, `tools/ue_bp_compile_report.py`) - use those.

## Workflow

1. Batch/headless (preferred for agents): enable Python Editor Script Plugin, then `UnrealEditor-Cmd.exe <Project>.uproject -run=pythonscript -script=<file>`; the editor exits after the script. `-ExecutePythonScript=<file>` also works and needs Editor Scripting Utilities enabled (Epic). Resolve the engine with `python tools/ue_engine_path.py`, never a hardcoded path.
2. Keep scripts in the repo (reviewed like code); a script that writes assets needs locks on the touched paths and "May I write" for each change set.
3. Startup automation: `init_unreal.py` on a Python path runs automatically, and Project Settings > Plugins > Python > Startup scripts run after the startup level loads - do not add either without an ADR (it runs for every developer).
4. Live editor: enable Remote Control API (Plugins > Messaging), restart, run `WebControl.StartServer` (stop: `WebControl.StopServer`; `WebControl.EnableServerOnStartup` to auto-start). Default port 30010; endpoints such as `/remote/object/property` and `/remote/object/call`. Command-line: `-RCWebControlEnable -RCWebInterfaceEnable`.
5. Bridge choice beyond these (UnrealClaude restore, EngineWire, ue-mcp) is the owner's decision; record it with `/architecture-decision` and add licence + provenance before vendoring anything.

## Verify

- Dry-run first: print the exact command; then run against a scratch copy of the project.
- Remote Control: `GET /remote/info` lists available routes; confirm a read before any write.

## Gotchas

- Epic: use Web Remote Control only on a LAN or a secure VPN; the server only runs when explicitly started - never expose it publicly.
- Experimental Remote Control routes need `WebControl.EnableExperimentalRoutes = 1`; avoid in shared setups.
- Python runs with full editor rights; review scripts like code.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Scripting the Unreal Editor Using Python (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python?application_version=5.7)
- [Remote Control for Unreal Engine (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/remote-control-for-unreal-engine?application_version=5.7)
- [Remote Control Quick Start (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/remote-control-quick-start-for-unreal-engine?application_version=5.7)
- [Remote Control API HTTP Reference (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/remote-control-api-http-reference-for-unreal-engine?application_version=5.7)

## Related skills

- `ue-unreal-mcp`
- `ue-automation-tests`
- `ue-plugin-dev`
