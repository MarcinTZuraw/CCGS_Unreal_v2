# Spec: knowledge skills (upstream for Unreal Engine 5.8; project pins 5.7.4 and 5.8.4)

Applies to skills imported into the active tree (list and license: `docs/UE_SKILLS_IMPORTED.md`).

## Contract
- `user-invocable: false`; `allowed-tools: Read, Glob, Grep` (the skill writes nothing).
- Frontmatter has `name` matching the directory, `description`, `owners`, and the pin fields `engine-pin` and `upstream-name` when the skill has an upstream source.
- On a conflict with `docs/engine-reference/unreal/` the project reference wins. The pins stay Unreal Engine 5.7.4 and 5.8.4.
- This file does not add a mechanic, an asset, a Blueprint, or a sound.

## List in this entry
- `disc-ai-behavior-trees-utility-ai`
- `disc-audio-design`
- `disc-camera-systems`
- `disc-create-game-assets`
- `disc-dialogue-systems`
- `disc-game-ai`
- `disc-game-feel`
- `disc-game-ui-ux`
- `disc-input-systems`
- `disc-level-design`
- `disc-performance-optimization`
- `disc-physics-tuning`
- `disc-procedural-gen`
- `disc-save-systems`
- `disc-shader-programming`
- `genre-card-game`
- `genre-fps-shooter`
- `genre-platformer`
- `genre-puzzle`
- `genre-roguelike`
- `genre-rpg`
- `genre-survival-crafting`
- `genre-tower-defense`
- `genre-visual-novel`
- `ue-behavior-trees`
- `ue-bp-cpp-boundary`
- `ue-cpp-conventions`
- `ue-enhanced-input`
- `wf-game-docs`
- `wf-game-jam`
- `wf-itch-publish`
- `wf-prototype-fast`
- `wf-steam-publish`
