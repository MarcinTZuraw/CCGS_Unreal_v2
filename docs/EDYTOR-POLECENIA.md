# Editor catalog

Checked on 15 November 2026. The `cfa` command catalog is not installed.

This is one dump of CodeFizz Editor Agent: Blueprint commands and tutorials for material, Niagara, Control Rig, animation, MetaSound, and Sound Cue. CodeFizz stays outside the kit. The description of that refusal: [UNREALMCP.md](UNREALMCP.md). Blueprint rules from the previous catalog stay in [BLUEPRINT-POLECENIA.md](BLUEPRINT-POLECENIA.md). An edit, when direction assigns it, goes through UnrealClaude. Script consent stays off. Sound stays with `audio-director`.

## What stays

Editor rules on the 5.8 line (UE 5.8.4) stay. No asset is created from them.

Blueprint, owner `ue-blueprint-specialist`:

- A component declared in C++ or in a parent Blueprint cannot be removed or reparented from the child. Deleting a node in the Blueprint component tree promotes its children to the parent. A component added only on a placed actor does not sit in the class default object.
- The root component is a scene component.
- A local variable lives in a function. The event graph and a macro do not accept it.
- A Blueprint keeps at least one event graph.
- Deleting a function leaves broken calls in other graphs. Read the references before deleting.
- Changing the parent class compiles the Blueprint again. A compile error usually means a node called a member that existed only on the old parent. A widget has a separate path for changing the parent.
- A Pure function has no execution pins.

Material, Niagara, animation, and Control Rig, owner `technical-artist`:

- Blend mode and shading model are set when the material is created. A write to a path where the asset already exists needs separate consent.
- A material-instance parameter name is identical to a scalar or vector parameter in the parent. A wrong pin name leaves the node unconnected and without an error. A black material often means nothing reaches the output, or that emissive is too low to see.
- A Niagara module on the wrong stack compiles and does nothing. An emitter without a renderer does not draw particles. A module input name is exact, including spaces. A module path is the full asset path, and under `/Niagara/Modules/` the name segment is sometimes duplicated. An emitter open in its own editor edits a transient copy.
- An animation transition with no rule on the input pin compiles and can never be taken. The machine reaches a state and does not leave it. A rule from the end of a sequence requires a non-looping animation, because a looping sequence never ends. A nested graph is addressed by a path with a slash. Transition-rule graphs share a name, so the name `Transition` alone is ambiguous. A layer interface compiles before the implementation gets a layer graph.
- Compiling a Control Rig while a level sequence that contains that rig is open can crash the editor when the rig is not bound. Sequencer binds the compiled rig when animation mode is active.

Sound, owners `audio-director` and `sound-designer`:

- A MetaSound patch has no output format and does not play by itself.
- A Sound Cue needs a root, reachable nodes, filled child slots, and a wave in the wave player.
- These rules do not move sound outside the audio department.

A mesh and a texture are not fully described by property reflection. A JSON dump does not replace such an asset.

Further rules for Mutable, vegetation, landscape, world partition, input, widgets, and tables are in [SWIAT-DANE.md](SWIAT-DANE.md).

## What is left out

The rest of the catalog does not enter the kit and is not project content.

- All `cfa` commands, including export, rebuild, and graph patching, `health_check`, and the folder `Saved/CodeFizzEditorAgent`.
- AI skills that assemble a material, an effect, a character, an animation, or a sound on their own.
- The Niagara HLSL notepad.
- Graph-layout thresholds from this catalog, including a wire longer than 2000 units.
- Names from the examples: `BP_ConveyorSplitter`, `BP_MinerT2`, `InteractableActor`, `MinerActor`, `MassProcessor`, `BP_Door`, `WBP_CFADemo`, `M_Glow`, `M_Glass`, `MI_Glow_Hot`, `NS_Sparks`, `NS_Fire`, `ABP_Hero`, `SK_Hero`, `AM_Attack`, `CR_Hero`, `MS_Song`, `MSP_Voice`, `SC_Footstep`, `SM_Rock`, `PCG_Forest`.

This does not change the pin.
