---
name: ue-mcp-toolsets
description: "UE 5.8 Toolset Registry: author MCP Tools as Python unreal.ToolsetDefinition or C++ UToolsetDefinition (AICallable), refresh, test with MCP Inspector. MUST use when toolsets for the 5.8 Unreal MCP plugin are created or used."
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

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when toolsets for the 5.8 Unreal MCP plugin are created or used. Do NOT use it for: Using existing tools -> `ue-unreal-mcp`. 5.7.4 projects: not available.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Prefer the registry path. Python: a `.py` module under any plugin's `Content/Python/`; class decorated `@unreal.uclass()` inheriting ...
3. C++: derive from `UToolsetDefinition`, mark the class `UCLASS(BlueprintType, Hidden)`, expose `static UFUNCTION(meta = (AICallable))` methods; doc ...
4. Pick C++ when the engine feature is not exposed to Python, when the signature needs USTRUCTs not expressible in Python hints, or when the call is hot.
5. One Tool, one responsibility; descriptive names; structured return types instead of free-form strings.
6. For schemas known only at runtime, implement `IModelContextProtocolTool` and call `IModelContextProtocolModule::GetChecked().AddTool(Tool)`; you own ...
7. After editing run `ModelContextProtocol.RefreshTools`; new C++ `UFUNCTION`s need an editor restart; reconnect the client if it cached an old schema.
8. New plugin or source files follow `/ue-plugin-dev` and the lock + "May I write" rules.
9. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER expose a toolset that can write files without review and logging.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the MCP call log with each tool call and its editor result on 5.8.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Each tool has a narrow purpose
- [ ] Write tools are reviewed
- [ ] 5.8-only, not on 5.7
- [ ] MCP Inspector lists the toolset with the expected schema; call each Tool once from the Inspector form.
- [ ] With tool search on, `describe_toolset` returns your schemas.
- [ ] Add an automation test for the Tool's underlying function where possible (`/ue-automation-tests`).

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Not available (Toolset Registry and Unreal MCP plugins are absent in 5.7.4). |
| 5.8.4 | Experimental (part of Unreal MCP). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `ToolsetRegistry` (Toolset Registry): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.
- Plugin `ModelContextProtocol` (Unreal MCP): present in 5.8.4; EnabledByDefault 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor?application_version=5.8#authoringmcptools
- https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin
<!-- skill-contract:end -->
