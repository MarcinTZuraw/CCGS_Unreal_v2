# Prompts for agent `tools-programmer`

Licence: `wlasny_PP`

Five short prompts. Each has one place, one context, one rule, one verb, a precise scope, the expected input, and a measurable success criterion. The large task is split into points, and each point has a criterion. A failed point starts over. The next point waits. The prompt does not add a fact to `PROJECT_TRUTH.md`. Lack of consent for a script remains lack of consent.

## tools-programmer-01

- **Skill:** `ue-editor-bridge-574`
- **Verb:** Confirm
- **Place:** `docs/NARZEDZIA-EDYTORA.md`
- **Context:** Remote Python in the editor (execute_python, a console through MCP) stays off; scripts from the repository are started only by tools/ue_run.py python. The community CodeFizz UnrealMCP is not installed. The Python MCP unrealmcp and execute_python go to the bucket.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only confirmation that the 5.7.4 bridge description in the skill ue-editor-bridge-574 does not start -run=pythonscript or Remote Control without consent, and that the project state leaves Python in the editor off. Out of scope is starting the bridge, installing UnrealMCP, and bypassing the Python off state.
- **Input:** docs/NARZEDZIA-EDYTORA.md, docs/UNREALMCP.md, production/gaps/GAP-005-unrealmcp.md, and .claude/skills/ue-editor-bridge-574/SKILL.md.
- **Success criterion:** The verdict quotes Python being off and the CodeFizz refusal. Skill steps that start an editor script are marked as blocked without consent and as conflicting with the state "Python off", until the directorate changes that. No bridge was started.

### Points

1. Collate the sentences from NARZEDZIA-EDYTORA.md, UNREALMCP.md, and the project truth. Criterion: all three sources are quoted or indicated through the gap GAP-005.
2. Mark in the skill the commands -run=pythonscript and Remote Control. Criterion: they stay unexecuted.

## tools-programmer-02

- **Skill:** `ue-unreal-mcp`
- **Verb:** Mark
- **Place:** `docs/UNREALMCP.md`
- **Context:** The community CodeFizz UnrealMCP is not installed. UnrealClaude sources are not in the set (a re-download waits for the owner's decision). The official plugin `ModelContextProtocol` (Unreal MCP) is only on the 5.8.4 line and is not on the engine_plugins list.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only marking the difference between the skill ue-unreal-mcp (the official 5.8 MCP description) and the CodeFizz UnrealMCP refusal in docs/UNREALMCP.md, and the conclusion that neither of these plugins is on the allowed list. Out of scope is installation, generating .mcp.json, and starting an editor MCP server.
- **Input:** docs/UNREALMCP.md, .claude/skills/ue-unreal-mcp/SKILL.md, project.yaml, and docs/UNREALCLAUDE.md as a separate bridge.
- **Success criterion:** The report does not confuse CodeFizz with the official 5.8 MCP description. Both paths are marked as not enabled. No editor MCP server starts, and the set's .mcp.json is not overwritten by this prompt.

### Points

1. List the claims of the skill and the claims of docs/UNREALMCP.md. Criterion: each has a source and a label of which product it talks about.
2. Compare them with the engine_plugins list. Criterion: steps that enable a plugin outside the list are blocked pending a user decision.

## tools-programmer-03

- **Skill:** `ue-pie-python`
- **Verb:** List
- **Place:** `.claude/skills/ue-pie-python/SKILL.md`
- **Context:** Remote Python in the editor (execute_python, a console through MCP) stays off; scripts from the repository are started only by tools/ue_run.py python. Auto-approve stays off.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent. A windowless run uses `-RenderOffScreen`, never `-nullrhi`. When a test concerns audio, it stays `-muteaudio`, not `-nosound`. A commandlet with an image or with audio gets `-AllowCommandletRendering` and `-AllowCommandletAudio`.
- **Scope:** Only the PIE API record described in the skill ue-pie-python, including LevelEditorSubsystem and UnrealEditorSubsystem, as documentation, without starting PIE and without -run=pythonscript. Out of scope is starting the editor and bypassing the Python off state.
- **Input:** .claude/skills/ue-pie-python/SKILL.md, docs/NARZEDZIA-EDYTORA.md, and PROJECT_TRUTH.md.
- **Success criterion:** The API list has a source or NOT SOURCEABLE. Every start step is marked as blocked by the state "Python off" and by lack of consent. PIE does not start.

### Points

1. List the identifiers from the skill. Criterion: every name has a quote or NOT SOURCEABLE on both pins.
2. Mark the begin/end play sequence as unexecuted. Criterion: the report has a stop before an editor script.

## tools-programmer-04

- **Skill:** `ue-plugin-dev`
- **Verb:** Collate
- **Place:** `.claude/skills/ue-plugin-dev/SKILL.md`
- **Context:** The engine_plugins list in project.yaml has, for each engine line, 39 plugins approved by the owner (37 engine plugins and 2 editor tools: PythonScriptPlugin, EditorScriptingUtilities); a plugin outside the list waits for a user decision. No entry is appended to that list without a user decision.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the .uplugin descriptor elements, Build.cs, the runtime and editor module chapter, and the allowlist rules from the skill ue-plugin-dev. Out of scope is creating a plugin, an entry in engine_plugins, and packaging with BuildPlugin without consent.
- **Input:** .claude/skills/ue-plugin-dev/SKILL.md, project.yaml, and docs/engine-reference/unreal/PLUGINS.md.
- **Success criterion:** The descriptor-element list is complete relative to the skill. The conclusion does not add a plugin to the project. The allowlist fields refer to the empty lists as the current state, not to a proposed entry.

### Points

1. List the required .uplugin and Build.cs fields from the skill. Criterion: every field has a quote.
2. Mark the creation or packaging steps. Criterion: they wait for consent and for a plugin-list decision, so they stay unexecuted.

## tools-programmer-05

- **Skill:** `skill-improve`
- **Verb:** Arrange
- **Place:** `.claude/skills/skill-improve/SKILL.md`
- **Context:** An API or a console variable that is absent from the pin documentation and that cannot be confirmed in the engine headers is reported as NOT SOURCEABLE and does not come from memory.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Scope:** Only the skill-improvement procedure from skill-improve: the contract, API anchors on 5.7.4 and 5.8.4, a test, and the ban on invented names. Out of scope is editing skills in the Desktop copy in this run and bypassing the pin.
- **Input:** .claude/skills/skill-improve/SKILL.md, tools/test_skill_contract.py if the file exists, and docs/engine-reference/unreal/VERSION.md.
- **Success criterion:** The procedure has steps and criteria, including an API anchor and the ban on invented names (among them the ban on GiveGameplayAbility and HasTag where GAS applies). This run does not edit the Desktop tree.

### Points

1. List the steps of the skill skill-improve. Criterion: every step has a completion criterion.
2. Add a point about the pins and NOT SOURCEABLE. Criterion: that point is mandatory before writing changes, and the write itself stays outside this prompt.
