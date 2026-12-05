# UnrealMCP

Checked on 15 November 2026. UnrealMCP is not installed.

Source: https://github.com/aadeshrao123/Unreal-MCP. This is a community edition of CodeFizz Editor Agent. License in that repository: MPL-2.0. The plugin was not copied, so the license does not enter `docs/third-party-licenses/`.

## What stays in CCGS

What the kit already has stays.

- Unreal editor: [UnrealClaude](UNREALCLAUDE.md). Script consent off. `execute_script` and `run_console_command` stay hidden. The bridge port is 3000 and the editor opens it.
- Modeling, image, and concept art: free Blender 5.2. OpenRouter is not part of the kit.
- The pins stay Unreal Engine 5.7.4 and 5.8.4.

The author of that repository writes that on UE 5.8 Epic has its own experimental MCP server, localhost only. That server was checked on 27 November 2026 on 5.8.4 and it works. Description and commands: [UNREAL-MCP-58.md](UNREAL-MCP-58.md).

## What is left out

The rest of the document does not enter the kit.

- The Python package `unrealmcp` (`pip install unrealmcp`). That is a separate Python MCP. The kit does not need it.
- The `execute_python` command. It runs arbitrary Python in the editor.
- The `ue-cli` CLI and `npm install -g unrealcli`. The client has no Python, but it stands up the same `UnrealMCPBridge` plugin and the same command set, including `execute_python`.
- A second TCP bridge on `localhost:55557`.
- A catalog of 288 commands as game content: materials, Blueprints, Niagara, StateTree, Mass, data tables, examples `CopperOre`, `IronIngot`, `BP_HealthPickup`. Those names are not in the project.
- Windsurf, Zed, Amazon Q, Gemini, JetBrains, and VS Code configurations.
- Instructions for adding custom commands, and a studio deployment offer.
- CodeFizz Pro. Audio and MetaSounds are among what is there. Sound stays with the audio department and still requires agreement.

## Engine version

The requirements section of that repository states Unreal Engine 5.7, checked on 5.7, with a note that earlier 5.x may work. The community-edition table says "build it yourself". The author assigns binary 5.6, 5.7, and 5.8 to the Pro version. The kit has no `.uproject`. The plugin is not in `Plugins/UnrealMCP`. This does not change the pin.

A performance measurement from that list does not become a budget. The `world-optimization` package still takes numbers only from an existing file.

Gap: [production/gaps/GAP-005-unrealmcp.md](../production/gaps/GAP-005-unrealmcp.md).
