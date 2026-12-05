# Blueprint graph and structure catalog

Checked on 15 November 2026. The `cfa` command catalog is not installed.

These are two fragments of CodeFizz Editor Agent: a Blueprint tutorial from scratch, and 10 commands for `UserDefinedStruct` and `UserDefinedEnum`. CodeFizz stays outside the kit. The description of that refusal: [UNREALMCP.md](UNREALMCP.md). Blueprint edits, when direction assigns them, go through UnrealClaude. Script consent stays off.

## What stays

Editor rules on the 5.8 line (UE 5.8.4) stay. No asset is created from them.

- An unknown parent class is not created by guessing. Read the class that is in the engine or in the project first. A create call with the wrong parent ends in an error.
- A UMG widget must be marked as a variable before a bound event can refer to it. Then the Blueprint must be compiled.
- Calling an event dispatcher requires the dispatcher to exist already.
- After the graph is assembled the order is: compile, then read the graph, the variables, and the components. Success is reported from that read.
- A Blueprint enum keeps the internal name in references. Changing the display name leaves those references valid.
- A new Blueprint struct starts with one bool member. The last member is not deleted. Read the member list before a change.

The pattern owner is `ue-blueprint-specialist`. Further rules for Blueprints, materials, Niagara, animation, and sound are in [EDYTOR-POLECENIA.md](EDYTOR-POLECENIA.md).

## What is left out

The rest of the catalog does not enter the kit and is not project content.

- All `cfa` commands from the tutorial and from the struct list, including `build_blueprint_graph`, `create_blueprint`, `create_enum`, and `create_blueprint_struct`.
- An AI skill that issues those commands on its own after install.
- Tool behavior: automatic node layout, `rollback_on_error`, `arrange_blueprint_graph`, `health_check`, and picking one of many editors.
- The mention of plugin 2.18.0.
- Names from the examples: `BP_Spawner`, `SpawnCount`, `Target`, `Points`, `Health`, `BillboardComponent`, `GetSpawnBudget`, `WBP_Menu`, `PlayButton`, `OnSpawned`, `E_MoveMode`, `Walk`, `Run`, `Crouch`, `Sprint`, `Sneak`, `S_Loot`, `ItemId`, `DropChance`.

This does not change the pin.
