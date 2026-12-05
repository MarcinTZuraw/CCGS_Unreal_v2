# Prompts from the notes

Checked on 16 November 2026. A product that drives the editor like a person at the keyboard is not installed.

The notes describe how to get from a short command to an effect, and separately they describe a product with a chat, a crew, a project index, and asset generation. The product stays outside the kit. The way of writing a prompt stays.

## What stays

Six short prompts. A long prompt does not enter. One prompt does not cover the whole project. The owner of the way of writing stays `technical-director`. The owner of moving a plan into C++ stays `unreal-specialist`. The owner of the trace stays `performance-analyst`.

Every prompt can be repeated. The next iteration changes one verb or one scope. The effect must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.

Prompt fields:

1. Place. One file or one graph that already exists.
2. Context. One sentence from `PROJECT_TRUTH.md` or from a file that already exists.
3. Rule. The pins stay Unreal Engine 5.7.4 and 5.8.4. No consent for a script stays no consent.
4. Verb. One. The verb says what happens.
5. Scope. Precise. Outside the scope the prompt stops.
6. Large task. Split into points. Each point has a criterion. A failed point starts over. The next point waits.

When a step fails:

1. Read the error.
2. Fix that error.
3. Remember the fix in a team note (`python tools/team.py note team`).
4. Correct the record that already exists. Do not assume the next system.

Moving a plan into C++:

- The Blueprint stays untouched.
- What cannot be moved is marked.
- Compilation waits for the choice of engine line (5.7.4 or 5.8.4) and for script consent. Consent stays off.

Trace:

- Frame cost comes from `.utrace`. A "make a profile" prompt does not set a budget. The default 60 frames is not the project budget.

Confirmation:

- A change waits for confirmation. The review step is before the write, not after it.

The game project:

- The content of a specific game lives in that game's project, not in the kit. A prompt does not add a location, text, or game assets without a source in that game's documents.

## What is left out

The rest of the notes does not enter the kit.

- Driving the whole editor like a person at the keyboard: every panel, every window, a menu click, a replay across the whole project.
- A product with a main chat, four modes, mentions, and an index that scans the project once.
- Painting in fragments the reference photo did not show, including what is behind the camera.
- An Unreal level from one Blender scene, with sky, sun, collision, a camera, and a start point you can enter at once.
- An asset pack from a store sheet, a finished mesh, a pivot, and a showcase level.
- A character on a mannequin, clothing, shoes, a mannequin skin, an attack, dodge, and idle animation, including a stick and a bald bruiser.
- A full collision and destruction system for buildings and cars.
- Generating meshes, textures, images, effects, voice, music, and video on a local GPU or in the cloud. The image stays in Blender 5.2. OpenRouter stays outside the kit.
- A mesh splitter on bones, merging modular meshes, and moving animation between skeletons.
- Scaffolding for inventory, BOH and NPC widgets, and drag-and-drop in UMG. Multiplayer from these notes is not a project mechanic.
- A state machine and an animation layer "for characters" that this file does not name.
- One prompt for the whole project: material, Niagara, Sequencer, behavior tree, table, and widget at once.

This does not change the pin.

## Ready agent prompts

Index: [`docs/prompty/INDEX.md`](prompty/INDEX.md) — 195 prompts for 39 agents, each tied to an existing skill. The Blender package (Blender 5.2 LTS -> Unreal Engine): [`docs/prompty/blender.md`](prompty/blender.md), 11 prompts.
