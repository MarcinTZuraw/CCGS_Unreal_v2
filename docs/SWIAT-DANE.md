# World and data catalog

Checked on 15 November 2026. The `cfa` command catalog is not installed.

This is one dump of CodeFizz Editor Agent: Mutable, procedural vegetation, landscape, world partition, Enhanced Input, asset management, data assets, properties, UMG widgets, data tables, and curves. CodeFizz stays outside the kit. The description of that refusal: [UNREALMCP.md](UNREALMCP.md). Blueprint and graph rules stay in [EDYTOR-POLECENIA.md](EDYTOR-POLECENIA.md). No tutorial from here creates a character, a tree, a river, an input action, or a table.

## What stays

Engine rules on the 5.8 line (UE 5.8.4) stay. No asset is created from them.

Mutable, owner `technical-artist`:

- A customizable object is a recipe. An instance holds one value per parameter and builds a skeletal mesh from it.
- A skeletal mesh reaches the component through a chain of four nodes. The mesh node's output pins appear after the mesh is set. A bad link ends in an error.
- Compilation goes from the base object outward and turns the graph into parameters. A parameter node with no link to the base compiles and does not yield a parameter.
- Object-group options are resolved by the parent compilation. Two components with the same name compile, and building the character ends in an update error. The same name does not merge them.
- Mutable commands from this catalog require 5.8. On 5.6 and 5.7 they return the version name and change nothing. The pin is 5.8, so the version gate agrees. The plugin catalog does not enable it.

Procedural vegetation, owner `technical-artist`:

- A procedural vegetation asset is a PCG graph. A vegetation node is a PCG settings node. There is no separate command for adding a vegetation node.
- Grower properties are sometimes conditional. Setting a property outside the condition compiles and does nothing. A node read comes before a write.
- `GrowthCycles` starts at 1, and 1 gives a bare spike. Segment length changes height relative to the branch.
- A custom loader profile array is a mirror. The output pin appears after the asset is assigned and carries the profile name.
- Nanite foliage export is on by default and saves foliage as assemblies, not as geometry. Export success is checked against the list of created assets. Vegetation commands from this catalog require 5.8 and change nothing on 5.6 and 5.7.

Landscape and world partition, owner `level-designer`:

- Landscape size is the product of the component count and the quads per component. A size the project cannot carry is rejected.
- In 5.6 a landscape is created without edit layers until the flag is set before import. Without them the sculpt brush and curves do nothing. In 5.7 and 5.8 edit layers are always present. The pin is 5.8.
- Most of a level with world partition is unloaded. An ordinary actor search does not see actors streamed out. A vanished actor may only have been released. An actor description, with class, bounds, and data layers, is available even when the actor is not in memory.
- A spatially loaded actor leaves memory. An always-loaded actor stays. Always-loaded fits a small actor that should stay. It does not fit a large set.
- An unloaded runtime data layer in the editor makes an edit skip all of its actors. Membership is counted from descriptions, so unloaded actors still count.
- HLOD is what is visible where the real actors are not loaded. A parent chain between HLOD layers gives more than one level of detail. Types on the 5.8 line are Instancing, MeshMerge, MeshSimplify, MeshApproximate, Custom, and CustomHLODActor. An unknown type drops out against the list this engine has.
- A named runtime environment mesh requires a partition hash that has such meshes.
- Partition builders on 5.7 and 5.8 are HLOD, minimap, navigation, vegetation, spline meshes, static lighting, runtime virtual texture, and landscape. They run from minutes to hours and block the editor. Before a run there is a report of what the builder will do.

Input, widgets, and data:

- An Enhanced Input action has a value type of Boolean, Axis1D, Axis2D, or Axis3D. A mapping context is a separate asset. The pattern owner is `gameplay-programmer`.
- The UI component `UUIComponent` on a widget is in this catalog for 5.8 only. On 5.6 and 5.7 the command returns an error. The pattern owner is `ue-umg-specialist`. The widget must still be a variable before a bound event can refer to it.
- A data-table row is a struct with `FTableRowBase` or a Blueprint struct. An empty curve of type float, vector, or linear color has no keys. `EaseCurveLibrary` from 5.7 is an ordinary data asset, so the 5.8 line includes it.
- Moving or deleting many assets checks each path first. One error stops the whole batch and moves nothing. An asset that something refers to stays until separate consent.

## What is left out

The rest of the catalog does not enter the kit and is not project content.

- All `cfa` commands, including generating terrain, rivers, foliage, light, navigation, and partition builders.
- AI skills that assemble a character, a tree, or a landscape on their own.
- Names from the examples: `CO_Hero`, `SK_Body`, `CO_Jacket`, `CO_Pullover`, `PV_Oak`, `PPD_Oak`, `River_Main`, `FT_Pine`, `SM_Pine`, `WaterZone_Main`, `IA_Jump`, `IA_Move`, `IMC_Default`, `IMC_Vehicle`, `WBP_Menu`, `WBP_HUD`, `DT_Items`, `IronOre`, `CT_Damage`, `C_Speed`, `HLOD_Far`, `DL_Vegetation`.

This does not change the pin. It does not add sectors, geography, or world text.
