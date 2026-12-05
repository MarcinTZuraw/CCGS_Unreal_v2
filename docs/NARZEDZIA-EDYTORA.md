# Editor tools catalog

Checked on 15 November 2026. The `cfa` command catalog is not installed.

This is one dump of CodeFizz Editor Agent: console, version control, performance trace, packaging, game session, editor-interface automation, image generation, and Python in the editor. CodeFizz stays outside the kit. The description of that refusal: [UNREALMCP.md](UNREALMCP.md). Script consent and the console command stay with UnrealClaude: [UNREALCLAUDE.md](UNREALCLAUDE.md).

## What stays

Editor rules on the 5.8 line (UE 5.8.4) stay. No project setting is created from them. The console owner is `tools-programmer`. The trace owner is `performance-analyst`.

Console:

- The command name is taken from the list before anything is sent for execution. Metadata matching is exact.
- The `IConsoleManager` registry does not cover `FSelfRegisteringExec` procedures. `stat`, `show`, `Quit`, `Travel`, `Open`, and most `Dump` commands can sit outside the registry and still run. Absence from the registry does not mean the command is missing.
- `help` in the editor on Windows writes `Saved/ConsoleHelp.html` and opens a browser. The command list gives the same help text.
- `Quit` and `Exit` close the editor. `Travel` and `Open` change the map. `RestartLevel` reloads the in-editor session. `obj gc` forces garbage collection.
- A console-variable write goes in at console priority, the highest. After the write there is a read: the engine may clamp or reject the value. A read-only variable is set in ini or on the command line, and then the editor starts again. The value type is int, float, bool, or string.
- A log-category level lasts until the editor closes. A category compiled with a lower ceiling stays at that ceiling. In 5.7 and 5.8 the engine also emits an Ensure for this. The pin is 5.8.

Version control and the trace:

- The Git provider has no check-out. Kit sources are in git. Changelists, shelves, and asset revert from this catalog do not enter.
- Frame cost comes from a `.utrace` trace. The default 60 frames in this catalog is not the project budget. Trace channels are enabled for one investigation. Virtual shadow page memory separates cached pages from pages drawn again.

Network:

- A write of a replicated property on the server reaches clients. A cheat runs on the local player's console. `God`, `Fly`, and `Slomo` are not project mechanics.

## What is left out

The rest of the catalog does not enter the kit.

- All `cfa` commands, including console execution, setting a cvar, packaging, cooking, device start, and clicks in the editor interface.
- Python in the editor and `execute_python`. `run_console_command` in UnrealClaude stays hidden, because Python can be started that way. Script consent stays off.
- Image generation through OpenRouter. Image, icon, and concept art stay in Blender 5.2.
- Names from the examples: `DumpMassMemory`, `BP_Miner`, `StoredAmount`, `ConveyorProcessor`, `MassProcessor`.

This does not change the pin.
