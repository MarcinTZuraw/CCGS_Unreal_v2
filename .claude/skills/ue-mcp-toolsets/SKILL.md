---
name: ue-mcp-toolsets
description: "UE 5.8 Toolset Registry: author MCP Tools as Python unreal.ToolsetDefinition or C++ UToolsetDefinition (AICallable), refresh, test with MCP Inspector; direct IModelContextProtocolTool registration. 5.8.4 only."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. The files in `references/` are copied unchanged (MIT, Copyright (c) 2026 Epic Games, Inc.) from EpicGames/unreal-engine-skills-for-claude-code-plugin; licence: `docs/third-party-licenses/LICENSE-unreal-engine-skills-for-claude-code-plugin-MIT.txt`, notice: `THIRD_PARTY_NOTICES.md`. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** tools-programmer, engine-programmer
> **Pin:** Unreal Engine 5.8.4 only (not available on 5.7.4)

# Authoring Unreal MCP toolsets (Toolset Registry)

A toolset is a class deriving from `UToolsetDefinition` (C++) or `unreal.ToolsetDefinition` (Python) that groups related Tools. The Toolset Registry collects these classes at startup; Unreal MCP wraps each Tool call as an MCP Tool. Toolsets authored this way also serve the engine's other AI surfaces without changes.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Not available (Toolset Registry and Unreal MCP plugins are absent in 5.7.4). |
| UE 5.8.4 | Experimental (part of Unreal MCP). |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `ToolsetRegistry` | Toolset Registry | 5.8.4 | 5.8.4: false |
| `ModelContextProtocol` | Unreal MCP | 5.8.4 | 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. This feature exists only on 5.8.4 - on a 5.7 pin stop and report `NOT ASSESSED - not available on the 5.7.4 pin`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Exposing a project-specific editor operation (validation, batch rename, data export) to agents.
- Reviewing a toolset someone else wrote.

## When not to use

Using existing tools -> `ue-unreal-mcp`. 5.7.4 projects: not available.

## Workflow

1. Prefer the registry path. Python: a `.py` module under any plugin's `Content/Python/`; class decorated `@unreal.uclass()` inheriting `unreal.ToolsetDefinition`; each Tool is a `@staticmethod` decorated `@toolset_registry.tool_call`; type hints drive the JSON Schema; Google-style docstrings (`Args:`/`Returns:`) become the tool and argument descriptions. Undecorated functions are not advertised.
2. C++: derive from `UToolsetDefinition`, mark the class `UCLASS(BlueprintType, Hidden)`, expose `static UFUNCTION(meta = (AICallable))` methods; doc comments become the schema. Use `meta = (AIIgnore)` to hide a function. Epic's shipped example: `UAttributeSetToolset` in the experimental GASToolsets plugin.
3. Pick C++ when the engine feature is not exposed to Python, when the signature needs USTRUCTs not expressible in Python hints, or when the call is hot.
4. One Tool, one responsibility; descriptive names; structured return types instead of free-form strings.
5. For schemas known only at runtime, implement `IModelContextProtocolTool` and call `IModelContextProtocolModule::GetChecked().AddTool(Tool)`; you own deregistration; calls run on the game thread.
6. After editing run `ModelContextProtocol.RefreshTools`; new C++ `UFUNCTION`s need an editor restart; reconnect the client if it cached an old schema.
7. New plugin or source files follow `/ue-plugin-dev` and the lock + "May I write" rules.

## Verify

- MCP Inspector lists the toolset with the expected schema; call each Tool once from the Inspector form.
- With tool search on, `describe_toolset` returns your schemas.
- Add an automation test for the Tool's underlying function where possible (`/ue-automation-tests`).

## Gotchas

- Do not rely on eager tool listing; tool search is the default a client sees.
- Live Coding updates existing function bodies only.
- Tools shipped through the registry are not auto-discovered in cooked builds.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Unreal MCP in Unreal Editor - Authoring MCP Tools (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor?application_version=5.8#authoringmcptools)
- [Epic's MIT Claude Code plugin, create-toolset skill (adopted reference)](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin)
- Adopted Epic MIT references in this folder: `references/epic-create-toolset.md`, `references/epic-unreal-skill.md`

## Related skills

- `ue-unreal-mcp`
- `ue-plugin-dev`
- `ue-automation-tests`
