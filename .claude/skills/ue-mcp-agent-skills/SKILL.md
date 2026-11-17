---
name: ue-mcp-agent-skills
description: "MUST use when an in-editor Unreal Agent Skill (UAgentSkill / UAgentSkillToolset, Toolset Registry) is created, updated or reviewed. MCP editor control is 5.8-only; on 5.7.4 report NOT ASSESSED. Not for CCGS harness skills."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, unreal-specialist, systems-designer]
engine-pin: "Unreal Engine 5.8.4"
source: https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin
license: MIT
copyright: "Copyright (c) 2026 Epic Games, Inc."
upstream-name: unreal-skill
---

> **Źródło / Source:** provenance `pochodny_od_producenta` (2026-11-17). Adapted from Epic Games' MIT skill `unreal-skill` in https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin (commit `0e27bde2b55c5d3f6948532f4296aaa3654d8f4b`, plugin 3.1.2, Copyright (c) 2026 Epic Games, Inc.). Unchanged Epic text is in `../ue-mcp-toolsets/references/epic-unreal-skill.md`. Licence file: `LICENSE-unreal-engine-skills-for-claude-code-plugin-MIT.txt`. Identifier checks were made in the official 5.7.4 and 5.8.4 engine plugin trees on 2026-11-17. Facts not found on the active pin are left out (`NOT SOURCEABLE`). Epic reference texts are not duplicated here: they live unchanged in `ue-mcp-toolsets` `references/` (deduplicated 2026-11-17).
> **Pin:** Unreal Engine 5.8.4 only (Agent Skill types are not in 5.7.4)
> **Role:** Tools. Author in-editor Agent Skills. Do not use this for CCGS harness skills or for authoring MCP toolsets (`ue-mcp-toolsets`).

# Unreal MCP Agent Skills (UAgentSkill)

An Unreal Agent Skill is a named bundle of instructions the in-editor agent loads through the Toolset Registry. It is not a CCGS / Claude Code harness skill under `.claude/skills/`. Runtime discovery and dispatch stay in `ue-unreal-mcp`. Authoring MCP toolsets stays in `ue-mcp-toolsets`.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Not available. Plugins `ToolsetRegistry` and `ModelContextProtocol` are absent. `UAgentSkill` and `UAgentSkillToolset` were not found. Stop and report `NOT ASSESSED - Agent Skills are 5.8-only`. |
| UE 5.8.4 | Experimental. Types live in plugin `ToolsetRegistry` (`Engine/Plugins/Experimental/ToolsetRegistry/ToolsetRegistry.uplugin`; `EnabledByDefault` false). Unreal MCP is also required if the skill is reached through `call_tool`. |

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `ToolsetRegistry` (Experimental, `EnabledByDefault` false) | absent | available |
| Plugin `ModelContextProtocol` (Experimental, `EnabledByDefault` false) | absent | available |
| `UAgentSkill`, `FAgentSkillDetails`, `UAgentSkillToolset` | absent | available (`ToolsetRegistry/Public/ToolsetRegistry/AgentSkill.h`) |
| `UAgentSkillToolset::ListSkills`, `GetSkills`, `CreateSkill`, `UpdateSkill` (`meta = (AICallable)`) | absent | available |
| Python decorator `agent_skill` in `toolset_registry.agent_skill` (`Content/Python/toolset_registry/agent_skill.py`) | absent | available |
| `toolset_registry/tests/reload_remote.py` | absent | available |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. On a 5.7 pin stop with `NOT ASSESSED`.
2. Experimental status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or writing a UAsset / plugin Python file edits the project: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. `CreateSkill` and `UpdateSkill` must be called only after explicit direction or permission from the user (this is also in the 5.8.4 `UFUNCTION` comments).
5. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Adding or changing an in-editor Agent Skill that the Unreal MCP agent should load.
- Choosing between a Python `UAgentSkill` subclass in a code plugin and a Content Browser UAsset skill.
- Reviewing a skill's description and instructions before hand-off.

## When not to use

- Invoking an existing skill at runtime -> `ue-unreal-mcp` (and `ue-mcp-live-operations` for session discovery).
- Authoring a toolset -> `ue-mcp-toolsets`.
- Editing CCGS harness skills under `.claude/skills/`.
- Projects pinned to 5.7.4.

## Workflow

1. Confirm the pin is 5.8.4. On 5.7.4 stop with `NOT ASSESSED`.
2. Confirm plugins `ToolsetRegistry` and, if tools will be called through MCP, `ModelContextProtocol`. Enable only after sign-off and a lock.
3. Discover first: through `call_tool`, run `AgentSkillToolset.ListSkills`. Then `AgentSkillToolset.GetSkills` on any path that might already cover the request. If coverage exists, point the user to that skill and stop.
4. Choose the path:
   - **Python class** when the skill belongs in a code plugin and should be version-controlled with that plugin. Decorate with `@agent_skill` from `toolset_registry.agent_skill` and subclass `unreal.AgentSkill`. The class docstring becomes `Description`. The class attribute `instructions` (str) becomes `Instructions`. The decorator applies `unreal.uclass()` and writes those properties onto the CDO. Place the module in the plugin Python `skills/` package, import it from that package's `__init__.py`, and make sure `init_unreal.py` imports the `skills` package.
   - **UAsset** when the skill is project-specific and does not belong in a plugin. After explicit user permission, call `AgentSkillToolset.CreateSkill` with `FolderPath` (Content path, for example `/Game/Skills/`), `AssetName` (PascalCase), `Description` (one or two sentences that say when the skill applies), and `Details` as `FAgentSkillDetails` with `Instructions`. To change one, call `UpdateSkill` with `SkillPath` (for example `/Game/Skills/MyWorkflowSkill.MyWorkflowSkill_C`), plus the revised description and details, again only after permission.
5. Write the body to the Epic principles in `../ue-mcp-toolsets/references/epic-unreal-skill.md`: novel (tools cannot teach it), collegial, durable (avoid names that churn), agnostic of harness or model names, and short. Instructions should assume the agent will discover tools through `list_toolsets` / `describe_toolset` / `call_tool` rather than a fixed tool list.
6. After a Python edit, reload the plugin package before review. The 5.8.4 tree ships `Engine/Plugins/Experimental/ToolsetRegistry/Content/Python/toolset_registry/tests/reload_remote.py`. Enable Python Remote Execution in project settings before using it. After a UAsset create or update, call `GetSkills` on the path and read the description plus instructions together.
7. Emit the proof line below.

The host must print:

`CCGS_EPICREPO AGENTSKILL pin=<5.7.4|5.8.4> mode=<python|uasset|review> listed=<int> ok=<0|1>`

FAIL if the line is missing, if a 5.7.4 pin reports `ok=1`, if `CreateSkill` or `UpdateSkill` ran without documented user permission, if `listed` is missing after a successful `ListSkills`, or if `ok` is 0.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line. A live editor run was not executed in this staging pass (`NOT ASSESSED` for runtime behaviour).

## Related skills

- `ue-unreal-mcp`
- `ue-mcp-live-operations`
- `ue-mcp-toolsets`
- `ue-plugin-dev`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when creating, updating, or reviewing an Unreal Engine Agent Skill (`UAgentSkill` / `UAgentSkillToolset`) on the 5.8.4 pin. Do NOT use it for: CCGS harness skills under `.claude/skills/`; authoring MCP toolsets (`ue-mcp-toolsets`); runtime invocation only (`ue-unreal-mcp`); any 5.7.4 project.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. On 5.7.4 stop immediately and report `NOT ASSESSED - Agent Skills are 5.8-only`. Do not invent a backport.
3. Confirm plugins `ToolsetRegistry` and, when MCP is in use, `ModelContextProtocol` on 5.8.4. Enable only after sign-off and a lock.
4. Call `AgentSkillToolset.ListSkills`, then `GetSkills` on any candidate path, and reuse an existing skill when it already covers the request.
5. Choose Python (`@agent_skill` + `unreal.AgentSkill`) or UAsset (`CreateSkill` / `UpdateSkill`). Create or update a UAsset only after explicit user permission and a lock. Ask "May I write this to [path]?" first.
6. Review with `GetSkills`. Emit `CCGS_EPICREPO AGENTSKILL`. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call `CreateSkill` or `UpdateSkill` without documented user permission.
- NEVER treat a CCGS harness skill under `.claude/skills/` as a `UAgentSkill`.
- NEVER report PASS on a 5.7.4 pin or when the `CCGS_EPICREPO AGENTSKILL` line is missing or `ok` is 0.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the active pin, plugin enable state, whether `ListSkills` was used, the chosen path (Python or UAsset), permission for any create/update, and a `CCGS_EPICREPO AGENTSKILL pin=... mode=... listed=... ok=...` line.
- FAIL if the line is missing, if 5.7.4 reports `ok=1`, if a write ran without permission, or if `ok` is 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Pin is 5.8.4; 5.7.4 was stopped with NOT ASSESSED
- [ ] `ListSkills` was checked before authoring
- [ ] UAsset writes had explicit user permission and a lock
- [ ] Description states when the skill applies; instructions stay short and durable
- [ ] `CCGS_EPICREPO AGENTSKILL` shows `ok=1`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Not available. `ToolsetRegistry`, `UAgentSkill` and `UAgentSkillToolset` are absent. |
| 5.8.4 | Experimental. The listed types and the `agent_skill` decorator were found in the official plugin tree. A live MCP or editor run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: do not call `AgentSkillToolset` or import `toolset_registry.agent_skill`; the plugin tree is absent.
- 5.8.4: `GetSkills` takes a list of skill paths, not a single bare name. `CreateSkill` returns the created class path (empty on failure). `UpdateSkill` returns a bool. Python skills need a package reload after edits (`reload_remote.py`); the editor will not pick up a saved `.py` on its own.
- Both pins: a file under `.claude/skills/` is a harness skill, not a `UAgentSkill`.

### 8. Sources

- CCGS skill, provenance `pochodny_od_producenta`, 2026-11-17. Adapted from Epic MIT `unreal-skill` (https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin, commit `0e27bde2b55c5d3f6948532f4296aaa3654d8f4b`).
- Identifier checks in `Engine/Plugins/Experimental/ToolsetRegistry/` on the 5.8.4 tree, including `AgentSkill.h` and `Content/Python/toolset_registry/agent_skill.py`. Confirmed absent from the 5.7.4 tree.
<!-- skill-contract:end -->
