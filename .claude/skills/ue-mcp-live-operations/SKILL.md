---
name: ue-mcp-live-operations
description: "MUST use when a live Unreal MCP session needs proxy or multi-editor setup, recovery, safety rules or toolset discovery. MCP editor control is 5.8-only (Experimental, off by default); on 5.7.4 report NOT ASSESSED."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, devops-engineer, qa-lead]
engine-pin: "Unreal Engine 5.8.4"
source: https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin
license: MIT
copyright: "Copyright (c) 2026 Epic Games, Inc."
upstream-name: unreal-mcp
---

> **Źródło / Source:** provenance `pochodny_od_producenta` (2026-11-17). Adapted from Epic Games' MIT skill `unreal-mcp` and its references `setup.md` / `operations.md` in https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin (commit `0e27bde2b55c5d3f6948532f4296aaa3654d8f4b`, plugin 3.1.2, Copyright (c) 2026 Epic Games, Inc.). Unchanged Epic text is in `references/`. Licence file: `LICENSE-unreal-engine-skills-for-claude-code-plugin-MIT.txt`. Identifier checks were made in the official 5.7.4 and 5.8.4 engine plugin trees on 2026-11-17. Facts not found on the active pin are left out (`NOT SOURCEABLE`). Epic reference texts are not duplicated here: they live unchanged in `ue-unreal-mcp` `references/` (deduplicated 2026-11-17).
> **Pin:** Unreal Engine 5.8.4 only (Unreal MCP is not in 5.7.4)
> **Role:** Tools / devops. Live MCP operations on top of `ue-unreal-mcp`. Do not use this as the first-time plugin enable guide.

# Unreal MCP live operations (proxy, many editors, recovery, safety)

`ue-unreal-mcp` covers enabling `ModelContextProtocol` + `AllToolsets`, starting the server, and generating `.mcp.json`. This skill covers the live session: more than one editor, optional proxy, recovery, safety, and toolsets that `AllToolsets` does not pull in.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Not available. Plugins `ModelContextProtocol`, `AllToolsets`, `ToolsetRegistry` and `Terminal` are absent. Stop and report `NOT ASSESSED - Unreal MCP is 5.8-only`. |
| UE 5.8.4 | Experimental. Server plugin: `Engine/Plugins/Experimental/ModelContextProtocol/ModelContextProtocol.uplugin`. Aggregator: `Engine/Plugins/Experimental/Toolsets/AllToolsets/AllToolsets.uplugin`. Both `EnabledByDefault` false. |

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugins `ModelContextProtocol`, `AllToolsets`, `ToolsetRegistry`, `Terminal` (Experimental, not default-on) | absent | available |
| `UModelContextProtocolSettings` (`bAutoStartServer`, `bEnableToolSearch`, `ServerPortNumber`, `ServerUrlPath`) | absent | available |
| Console: `ModelContextProtocol.StartServer`, `.StopServer`, `.RefreshTools`, `.GenerateClientConfig` | absent | available |
| Command line: `-ModelContextProtocolStartServer`, `-ModelContextProtocolPort` | absent | available |
| Meta-tools `list_toolsets`, `describe_toolset`, `call_tool` | absent | available |
| `UAgentSkillToolset::ListSkills`, `GetSkills` | absent | available |
| `LiveCodingToolset` plugin and `CompileLiveCoding` | absent | available, but **not** a dependency of `AllToolsets` |
| Plugin `AIAssistant` | present (Experimental, not default-on; no toolset types) | present; `UAIAssistantToolset::GetDockedContext` / `GetProjectContext` are 5.8-only and **not** pulled in by `AllToolsets` |
| `ProgrammaticToolset.execute_tool_script` (EditorToolset Python) | absent | available |
| `Engine/Plugins/Experimental/ModelContextProtocol/Extras/Proxy` | absent | **absent in the checked installed tree** |

## AllToolsets gap (5.8.4 tree, 2026-11-17)

`AllToolsets` is an aggregator. Enabling it does not enable every toolset plugin under `Engine/Plugins/Experimental/Toolsets/`. Plugins present there but **not** listed as dependencies of `AllToolsets.uplugin`: `ChaosClothAssetToolset`, `LiveCodingToolset`, `MetaHumanGenerator`, `MVVMToolset`, `SequencerAnimMixerToolset`. The `AIAssistant` plugin (with `UAIAssistantToolset`) lives under `Engine/Plugins/Experimental/AIAssistant/`, outside that aggregator. If `list_toolsets` is missing one of these, enable that plugin explicitly, then run `ModelContextProtocol.RefreshTools`.

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. On a 5.7 pin stop with `NOT ASSESSED`.
2. Experimental status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Config edits (`.uproject`, `.mcp.json`, `EditorPerProjectUserSettings.ini`) need a lock and "May I write this to [path]?".
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Two or more editors on one machine, or a "Failed to listen on port" log.
- Optional MCP proxy, or a client that stays connected while the editor restarts.
- Tools missing after a plugin change; hung calls; stale catalogues.
- A live session that will mutate assets.
- Checking project Agent Skills at the start of unfamiliar work.

## When not to use

- First-time plugin enable and `.mcp.json` generation only -> `ue-unreal-mcp`.
- Authoring a toolset -> `ue-mcp-toolsets`.
- Authoring an Agent Skill -> `ue-mcp-agent-skills`.
- Projects pinned to 5.7.4.

## Workflow

1. Confirm the pin is 5.8.4. On 5.7.4 stop with `NOT ASSESSED`.
2. Confirm the session talks to the intended editor. Give each project or engine workspace its own `ServerPortNumber` (or `-ModelContextProtocolPort`) and point that workspace's `.mcp.json` at the same port. Default is 8000; a second editor cannot bind it, and a client pointed at 8000 reaches the first editor. After a port change, re-run `ModelContextProtocol.GenerateClientConfig` for the client in use. Prefer a fixed port written in per-user `EditorPerProjectUserSettings.ini` under `[/Script/ModelContextProtocolEngine.ModelContextProtocolSettings]`.
3. Optional proxy: look for `Engine/Plugins/Experimental/ModelContextProtocol/Extras/Proxy` in the **active** engine tree. In the 5.8.4 install checked on 2026-11-17 that folder was absent, so keep direct HTTP (`http://127.0.0.1:<port>/mcp`) and report proxy steps as `NOT ASSESSED` for that install. If a later build ships the extras, follow `../ue-unreal-mcp/references/epic-setup.md` (install into the existing `.mcp.json`, one Unreal connection, not proxy plus a duplicate HTTP entry). Do not treat a connected proxy or a cached catalogue as proof that Unreal is reachable; confirm with a read-only tool call. The name `unreal_mcp_status` appears only in Epic's MIT operations note for the proxy; it was not found in this installed 5.8.4 plugin tree.
4. At the start of unfamiliar project work, call `AgentSkillToolset.ListSkills` through `call_tool`, then `GetSkills` on any relevant path, and follow those instructions when they apply. A project skill overrides generic defaults for that workflow.
5. Safety before mutations: make the user save (or use Asset save tools) first, and save again after bulk edits. MCP edits are not always undoable. If C++ or shader compilation is in flight, wait; to rebuild C++ from the running editor, enable `LiveCodingToolset` (it is not in `AllToolsets`) and drive `LiveCodingToolset.CompileLiveCoding`, which blocks until the compile finishes. Serialize dependent calls and any mutations that touch the same asset. Always read the tool result and treat anything other than an explicit success as a stop. Editor-only asset tools behave differently during Play-in-Editor; stop PIE if a result looks wrong. `ProgrammaticToolset.execute_tool_script` runs arbitrary Python inside the editor process — treat it as a privileged write.
6. Recovery: `ModelContextProtocol.RefreshTools` after enabling a toolset plugin; `StopServer` then `StartServer` if the registry is in a bad state; `Log LogModelContextProtocol Verbose` for bind address and errors. If `GetDockedContext` is needed, enable plugin `AIAssistant` on 5.8.4 (`UAIAssistantToolset`); an undocked assistant returns empty dock context. That plugin is not in `AllToolsets`, and `GetDockedContext` does not exist on the 5.7.4 `AIAssistant` tree.
7. Emit the proof line below. First tool call in the session must be read-only.

The host must print:

`CCGS_EPICREPO MCPOPS pin=<5.7.4|5.8.4> endpoint=<url-or-stdio> toolsets=<int> editor_id_ok=<0|1> ok=<0|1>`

FAIL if the line is missing, if a 5.7.4 pin reports `ok=1`, if two editors share port 8000, if a mutation ran before a read-only check, or if `ok` is 0.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line. A live editor run was not executed in this staging pass (`NOT ASSESSED` for runtime behaviour). Proxy steps are `NOT ASSESSED` on an install that lacks `Extras/Proxy`.

## Related skills

- `ue-unreal-mcp`
- `ue-mcp-agent-skills`
- `ue-mcp-toolsets`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a live 5.8 Unreal MCP session needs proxy or multi-editor setup, recovery, mutation safety, session-start Agent Skill discovery, or a toolset that `AllToolsets` does not load. Do NOT use it for: first-time plugin enable only (`ue-unreal-mcp`); authoring toolsets (`ue-mcp-toolsets`); authoring Agent Skills (`ue-mcp-agent-skills`); any 5.7.4 project.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. On 5.7.4 stop immediately and report `NOT ASSESSED - Unreal MCP is 5.8-only`.
3. Confirm each editor workspace has its own `ServerPortNumber` / `.mcp.json` port. Do not leave two editors on 8000.
4. If a proxy is requested, check `Engine/Plugins/Experimental/ModelContextProtocol/Extras/Proxy` in the active engine. If the folder is absent, keep direct HTTP and report proxy as NOT ASSESSED. If present, follow `../ue-unreal-mcp/references/epic-setup.md` and still verify with a read-only Unreal tool call.
5. Call `AgentSkillToolset.ListSkills` (and `GetSkills` when a description matches) before unfamiliar project work. Enable extra toolset plugins that `AllToolsets` does not include, then `ModelContextProtocol.RefreshTools`.
6. Before mutations: save first, wait for compilation (use `LiveCodingToolset.CompileLiveCoding` only after that plugin is enabled), serialize dependent calls, stop PIE if results look wrong, and treat non-success as a stop. Emit `CCGS_EPICREPO MCPOPS`. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER expose the MCP port beyond loopback, and NEVER treat a connected proxy or cached catalogue as proof that the editor is reachable.
- NEVER assume `AllToolsets` enabled `LiveCodingToolset`, `AIAssistant`, `MVVMToolset`, or the other toolsets listed in the gap table.
- NEVER mutate through MCP before a save point and a read-only check; NEVER run `execute_tool_script` as an unreviewed privileged write.
- NEVER report PASS on a 5.7.4 pin or when the `CCGS_EPICREPO MCPOPS` line is missing or `ok` is 0.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the active pin, the endpoint and port, how the editor was identified, toolset count from `list_toolsets` (or NOT ASSESSED if not run), proxy presence or absence, and a `CCGS_EPICREPO MCPOPS pin=... endpoint=... toolsets=... editor_id_ok=... ok=...` line.
- FAIL if the line is missing, if 5.7.4 reports `ok=1`, if two editors share port 8000, if a mutation ran before a read-only check, or if `ok` is 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Pin is 5.8.4; 5.7.4 was stopped with NOT ASSESSED
- [ ] Each editor has a unique port and matching `.mcp.json`
- [ ] Proxy was used only if `Extras/Proxy` exists in the active engine; otherwise HTTP and NOT ASSESSED
- [ ] `ListSkills` was considered at session start; missing toolsets were checked against the AllToolsets gap
- [ ] `CCGS_EPICREPO MCPOPS` shows `ok=1` after a read-only call

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Not available. Official Unreal MCP and Toolset Registry plugins are absent. Plugin `AIAssistant` exists but has no `UAIAssistantToolset` / `GetDockedContext`. |
| 5.8.4 | Experimental. Console commands, settings, meta-tools, `LiveCodingToolset.CompileLiveCoding`, and `UAIAssistantToolset.GetDockedContext` were found. `Extras/Proxy` was absent from the checked install. A live MCP session was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: do not start an official Unreal MCP server or call `list_toolsets`. A third-party marketplace MCP plugin is not a substitute covered by this skill.
- 5.8.4: a second editor on port 8000 fails to listen or silently serves the wrong project. `AllToolsets` will not load `LiveCodingToolset` or `AIAssistant`. `GetDockedContext` is empty when the assistant is undocked. Tool search stays on by default (`bEnableToolSearch`), so tool names are not in `tools/list` — dispatch through `call_tool`.
- Both pins: never expose the MCP bind address off loopback; the checked server has no authentication layer.

### 8. Sources

- CCGS skill, provenance `pochodny_od_producenta`, 2026-11-17. Adapted from Epic MIT `unreal-mcp`, `references/setup.md` and `references/operations.md` (https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin, commit `0e27bde2b55c5d3f6948532f4296aaa3654d8f4b`).
- Identifier checks in `Engine/Plugins/Experimental/ModelContextProtocol/`, `ToolsetRegistry/`, `Toolsets/` (including `AllToolsets.uplugin` and `LiveCodingToolset`), and `AIAssistant/` on the 5.8.4 tree; confirmed absent as official MCP on the 5.7.4 tree.
<!-- skill-contract:end -->
