# PROJECT_TRUTH

The only approved statement of project state. The journal, the three-level report, chat, and a proposal inside a gap are not truth until the directorate writes them here and approves the hash in `production/truth/approval.json`.

Check: `python tools/team.py truth check`. After this file changes, the hash no longer matches until the directorate or `user` runs `python tools/team.py truth approve --by <who>`.

## Engine

Two fully supported engines: Unreal Engine **5.7.4** and Unreal Engine **5.8.4**. Owner decision of 16 November 2026: CCGS fully supports both engines. The second line is exactly 5.8.4. The project picks one line in [project.yaml](project.yaml) (`engine.version` "5.7" or "5.8"). Sources: [docs/engine-reference/unreal/VERSION.md](docs/engine-reference/unreal/VERSION.md) and [ENGINE-COMPATIBILITY.md](docs/engine-reference/unreal/ENGINE-COMPATIBILITY.md). Engine install paths are not stored in the repository.

Gap [production/gaps/GAP-001-pin-silnika.md](production/gaps/GAP-001-pin-silnika.md) is closed by that decision. Statements below that mention the 5.8 line were checked for 5.8. They are not facts for 5.7.4 until someone checks them. Plugin lists for each engine (`project.yaml` `engine_plugins`): 39 engine plugins approved by the owner on 28 November 2026 (37 in `Q-ARCHITECTURE-001`, PythonScriptPlugin and EditorScriptingUtilities in `Q-ARCHITECTURE-002`, [docs/WYMAGANIA-CCGS-UE-AAA.md](docs/WYMAGANIA-CCGS-UE-AAA.md)).

## Project directorate

Oversight of the whole, priorities, decisions, and fit with the game vision.

Members: `creative-director`, `technical-director`, `producer`. Chair of operational records: `producer`.

Only the directorate edits this file and `production/truth/`.

## Departments

Map: [production/team/departments.json](production/team/departments.json). The `reports_to` field in the hierarchy stays. A department says who is responsible for what. Not every department is someone's new boss.

| Department | Scope | Lead |
|---|---|---|
| Technical | C++, architecture, performance, UE 5.7.4 and UE 5.8.4 pins | lead-programmer |
| World | Blender, map, locations. The location list is a scope, not an approved list | art-director |
| Gameplay | Crafting, NPC, AI, economy. None of these mechanics is described here as built | game-designer |
| Narrative | Story, dialogue, lore. Game canon: `design/narrative/canon.md`. No approved lore text in this file | narrative-director |
| Audio | Sound and music. Stays beside narrative and does not take it over | audio-director |
| Production | Tasks, schedule, operational documentation | release-manager |
| Quality | Tests, bugs, regression, stability | qa-lead |

`world-builder` stays in narrative because that is who they report to today (`narrative-director`). The map and locations belong to the world department.

## Boundaries already in force

[production/team/boundaries.json](production/team/boundaries.json): a C++ agent does not edit `design/narrative/`. `ai-programmer` does not edit audio paths without a grant from `audio-director`. The technical director reads the effects, including refusals.

## UnrealClaude

Plugin sources are in [Plugins/UnrealClaude](Plugins/UnrealClaude) (on disk since 17 November 2026, not yet in git). Install pin: [Plugins/unrealclaude-pin.json](Plugins/unrealclaude-pin.json). Upstream: Natfii/UnrealClaude, commit `1f978379f0ff9d3af2b3e4032131cc003fa04dcb`, version 1.5.1, MIT license. MCP bridge: Natfii/ue5-mcp-bridge, commit `e7c96c617143f43070d47e41d3783a449d2519a4`. Install notes: [docs/UNREALCLAUDE.md](docs/UNREALCLAUDE.md). The bridge is installed by `tools/install_unrealclaude.py`.

`Plugins/UnrealClaude/UnrealClaude.uplugin` declares `EngineVersion` 5.7.0. That declaration does not change the pin: the pins stay Unreal Engine 5.7.4 and 5.8.4. Gap: [production/gaps/GAP-002-unrealclaude-silnik.md](production/gaps/GAP-002-unrealclaude-silnik.md).

There are no binaries. A build requires the UE 5.7 editor. Scripts and Live Coding compilation ask the user. Auto-approve stays off. The plugin HTTP server is `http://localhost:3000` and runs when the editor is open.

## Procedure skills

Five Agent Skill packs are in the kit. Description: [docs/AGENT-SKILLS.md](docs/AGENT-SKILLS.md). Gates: `tools/test_agent_skills.py`.

UE5_CPP_PROGRAMMER, UE5_BLUEPRINT_SPECIALIST, NPC_AI_ENGINEER, WORLD_OPTIMIZATION, LORE_GUARD.

A pack loads a procedure when the task needs it. It does not add a fact. The pins stay Unreal Engine 5.7.4 and 5.8.4. The location list and the game's lore text are not in this file.

## Geopogo

Geopogo OSM City Data Loader is not installed. The vendor documentation declares Unreal Engine 5.3 or 5.7, Windows 64-bit. This does not change the pin. The pins stay Unreal Engine 5.7.4 and 5.8.4. Check record: [docs/GEOPOGO.md](docs/GEOPOGO.md). Gap: [production/gaps/GAP-003-geopogo-kompatybilnosc.md](production/gaps/GAP-003-geopogo-kompatybilnosc.md).

## Blender 5.2

The modeling program is Blender 5.2, hooked to the official Blender Lab MCP, and that bridge is hooked to the CCGS registry. Description: [docs/BLENDER-MCP.md](docs/BLENDER-MCP.md). Bridge pin: [third_party/blender-mcp-pin.json](third_party/blender-mcp-pin.json). The add-on requires Blender 5.1.0 or newer, so 5.2 is in range. Blender 4.10 and Blender 5.1 are not the modeling program. The add-on is installed only into 5.2, with `python3 tools/configure_blender_52.py`, on the computer where that version is installed. The `modeling` entry is assigned, and login is not confirmed until the producer opens Blender 5.2 with the add-on enabled. Gap: [production/gaps/GAP-004-blender-login.md](production/gaps/GAP-004-blender-login.md). This does not change the engine pin.

OpenRouter is not part of the kit. It has no key, server, or program in the registry. Free Blender 5.2 stands in that place: image, icon, and concept art are made in Blender, not in the cloud. The `concept-art` entry has the program Blender 5.2, license `free`, and owner `art-director`. Login for that entry is not confirmed either.

## UnrealMCP

UnrealMCP (community edition CodeFizz, https://github.com/aadeshrao123/Unreal-MCP) is not installed. The Python MCP names `unrealmcp` and `execute_python` go in the bin. UnrealClaude and Blender 5.2 stay. Record: [docs/UNREALMCP.md](docs/UNREALMCP.md). Gap: [production/gaps/GAP-005-unrealmcp.md](production/gaps/GAP-005-unrealmcp.md). This does not change the pin.

Map of these records: [docs/KATALOGI.md](docs/KATALOGI.md).

## Ability catalog

The catalog of 25 `cfa` commands for the Gameplay Ability System is not installed. It does not create a health, stamina, buff, or ability system. Names from its examples are not project content. `GameplayTags` is an engine module on the 5.8 line and does not need a plugin. The `GameplayAbilities` plugin is on the allowlist (`engine_plugins`) and the AAA template enables it; abilities, attributes, and effects are created only from the game project's own document. Record: [docs/GAS-POLECENIA.md](docs/GAS-POLECENIA.md). This does not change the pin.

## Blueprint plan catalog

The Blueprint plan catalog and the 10 structure commands are not installed. They do not create a plan, a spawner, a menu, a movement enum, or a loot structure. Names from their examples are not project content. Editor rules on the 5.8 line stay: read the parent class, a widget is a variable before the bound event, compile and read the graph, the enum's internal name, one initial structure member. Record: [docs/BLUEPRINT-POLECENIA.md](docs/BLUEPRINT-POLECENIA.md). This does not change the pin.

## Editor catalog

The editor catalog for plans, materials, Niagara, rigs, animation, and sound is not installed. It does not create materials, effects, characters, animations, or sounds. Names from its examples are not project content. Editor rules on the 5.8 line stay. Sound stays with `audio-director`. Record: [docs/EDYTOR-POLECENIA.md](docs/EDYTOR-POLECENIA.md). This does not change the pin.

## World and data catalog

The world and data catalog is not installed. It does not create characters, trees, rivers, input actions, or tables. Names from its examples are not project content. Engine rules on the 5.8 line stay: Mutable from 5.8, landscape edit layers in 5.7 and 5.8, world partition, the widget UI component, and a data-table row. Record: [docs/SWIAT-DANE.md](docs/SWIAT-DANE.md). This does not change the pin. It does not add sectors or geography.

## Character Skills pack

The Character Skills pack (a UE4 handbook, version 1.0) is not installed. It does not migrate content, replace the mannequin skeleton, or add an ability component. Sprint, swimming, flying, jump, dodge, teleport, magic, and telekinesis from that handbook are not project mechanics. The ability constructor stays. After it is adapted to the 5.8 line it feeds the ability tree: an ability has a name, it can be turned on or off, and the constructor is a sequence of steps with a delay. Water for Character Movement is a Physics Volume with Water Volume enabled. That does not turn swimming on in the project. Record: [docs/CHARACTER-SKILLS.md](docs/CHARACTER-SKILLS.md). Gap: [production/gaps/GAP-006-character-skills.md](production/gaps/GAP-006-character-skills.md). This does not change the pin.

## Editor tools catalog

The editor tools catalog is not installed. It does not set console variables, package the game, or generate images. OpenRouter stays outside the kit. Remote Python in the editor (`execute_python`, a console through MCP) stays off; Python scripts from the repository are run only by `tools/ue_run.py python` (the AAA template). Rules on the 5.8 line stay: the console registry does not cover FExec commands, `help` on Windows opens a browser, `Quit` closes the editor, a variable write is followed by a read, and the frame budget comes from a trace. Record: [docs/NARZEDZIA-EDYTORA.md](docs/NARZEDZIA-EDYTORA.md). This does not change the pin.

## Prompt notes

The notes from 16 November 2026 do not install a product that drives the editor. Short prompts stay: one command, an iteration, a place, context, a rule, a verb, a scope, and a split of a large task. An error is read, fixed, and written in the team note. A Blueprint stays when a move to C++ is attempted, and whatever cannot be moved is marked. A picture does not paint in parts it did not show. Record: [docs/PROMPTY.md](docs/PROMPTY.md). This does not change the pin.

## Game projects

The kit is neutral. A specific game's content (story, canon, locations, assets) lives in that game's project, not in the kit. Owner decision of 28 November 2026: the owner's private game project is not part of the kit; its records were moved out of the kit. Notes on the owner's computer described the 5.7 editor. This does not change the pin.

## What this document does not state

There is no approved location list, crafting recipe, or lore text. Agents log a gap and a proposal. They do not add a fact.
