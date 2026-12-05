# CCGS requirements for UE 5.7.4 and 5.8.4 (AAA template)

Approved by the user on 2026-11-28. Plugin list: `project.yaml` `engine_plugins` and `production/toolchain.json` (decisions `Q-ARCHITECTURE-001` and `Q-ARCHITECTURE-002` in `production/questions/architecture.md`). AAA template genres and modifiers: `.claude/docs/genres/genres.json` (20 genres, 3 modifiers), acceptance criteria: `.claude/docs/genres/genre-acceptance.json`, skeleton: [UE-AAA-SKELETON.md](UE-AAA-SKELETON.md).

## Requirements

CCGS must:

1. **Know the engine structure from the sources.** Architecture and behavior of UE 5.7.4 and 5.8.4 (modules, gameplay framework, rendering, Chaos physics, network, animation, audio, building, cook, and packaging) and their use in the AAA template genres. Every fact has a source: engine code under `<UE_ROOT>/Engine`, Epic documentation with `?application_version=5.7` or `5.8`, or a file in this repository. Differences between 5.7.4 and 5.8.4 are recorded separately; the game project chooses one line (`engine.version`).
2. **Use the engine properly in every genre and modifier of the AAA template**, according to the genre acceptance criteria and milestones M0-M4. Engine features that are not plugins (Lumen, Nanite, World Partition, Behavior Tree, EQS, Sequencer, Chaos core) are covered the same way as plugins.
3. **Have at least 30 engine plugins (Epic)** present in both versions, each with a `.uplugin` file, a status in each version, and an assignment to genres (table below). An experimental plugin does not go into a Shipping package without the owner's risk acceptance. Fab plugins are a separate, optional list that depends on the license.
4. **For every chosen plugin, have a package of hard execution skills**: C++ (module, `Build.cs`, API), Blueprint where the plugin exposes it, data (Data Asset, DataTable, `.ini`, Gameplay Tags, graphs), editor Python scripts, and an Automation/Functional test as evidence. Genre profiles only where the plugin applies to the genre. Every skill has an owner agent and a 5.7.4 / 5.8.4 difference section.
5. **Have a package of Blender execution prompts** for plugins that take content from outside (meshes, skeletons, animations, destruction geometry, landscape, hair, and cloth). A prompt states the exchange format (FBX, glTF, USD, and for hair and fur Alembic), Interchange settings, naming, scale and axes, LOD and collision, and a check of the result in UE. An agent works in Blender only at status `ready` in `production/toolchain.json`. Packages for other programs (textures, sound, music, video) are not part of CCGS: future game producers prepare them themselves for their own software.
6. **Definition of Done.** A skill or a prompt is done when it has evidence from the chosen engine version (test log, exit code, capture). Without evidence: NOT ASSESSED.
7. **No invention.** Genre mechanics and assets come only from the task card and the game project's documents; existing assets take priority over creating new ones.

## Plugins (39)

Path relative to `<UE_ROOT>`, status from the `IsBetaVersion` / `IsExperimentalVersion` field of the `.uplugin` file in the installed engine (inventory 2026-12-05; fingerprints match `tools/ue_plugin_fingerprints.json`). Install paths are not stored here.

| Plugin | Directory | UE 5.7.4 | UE 5.8.4 |
|---|---|---|---|
| `GameplayAbilities` | `Engine/Plugins/Runtime/GameplayAbilities` | stable | stable |
| `EnhancedInput` | `Engine/Plugins/EnhancedInput` | stable | stable |
| `CommonUI` | `Engine/Plugins/Runtime/CommonUI` | beta | stable |
| `ModelViewViewModel` | `Engine/Plugins/Runtime/ModelViewViewModel` | beta | beta |
| `GameFeatures` | `Engine/Plugins/Runtime/GameFeatures` | beta | beta |
| `ModularGameplay` | `Engine/Plugins/Runtime/ModularGameplay` | beta | beta |
| `DataValidation` | `Engine/Plugins/Editor/DataValidation` | stable | stable |
| `Interchange` | `Engine/Plugins/Interchange/Runtime` | stable | stable |
| `ControlRig` | `Engine/Plugins/Animation/ControlRig` | stable | stable |
| `IKRig` | `Engine/Plugins/Animation/IKRig` | stable | stable |
| `PoseSearch` | `Engine/Plugins/Animation/PoseSearch` | stable | stable |
| `MotionWarping` | `Engine/Plugins/Animation/MotionWarping` | beta | beta |
| `ContextualAnimation` | `Engine/Plugins/Experimental/Animation/ContextualAnimation` | experimental | experimental |
| `GameplayCameras` | `Engine/Plugins/Cameras/GameplayCameras` | experimental | experimental |
| `Mover` | `Engine/Plugins/Experimental/Mover` | experimental | experimental |
| `ChaosVehiclesPlugin` | `Engine/Plugins/Experimental/ChaosVehiclesPlugin` | experimental | experimental |
| `StateTree` | `Engine/Plugins/Runtime/StateTree` | stable | stable |
| `SmartObjects` | `Engine/Plugins/Runtime/SmartObjects` | stable | stable |
| `MassGameplay` | `Engine/Plugins/Runtime/MassGameplay` | experimental | experimental |
| `ZoneGraph` | `Engine/Plugins/Runtime/ZoneGraph` | experimental | experimental |
| `TargetingSystem` | `Engine/Plugins/Experimental/GameplayTargetingSystem` | beta | beta |
| `PCG` | `Engine/Plugins/PCG` | stable | stable |
| `Water` | `Engine/Plugins/Experimental/Water` | experimental | experimental |
| `LandscapePatch` | `Engine/Plugins/Editor/LandscapePatch` | stable | stable |
| `GeometryCollectionPlugin` | `Engine/Plugins/Experimental/GeometryCollectionPlugin` | beta | beta |
| `Niagara` | `Engine/Plugins/FX/Niagara` | stable | stable |
| `Metasound` | `Engine/Plugins/Runtime/Metasound` | stable | stable |
| `AudioModulation` | `Engine/Plugins/Runtime/AudioModulation` | stable | stable |
| `Harmonix` | `Engine/Plugins/Runtime/Harmonix` | experimental | experimental |
| `ChaosCloth` | `Engine/Plugins/ChaosCloth` | stable | stable |
| `HairStrands` | `Engine/Plugins/Runtime/HairStrands` | stable | stable |
| `MetaHumanCharacter` | `Engine/Plugins/MetaHuman/MetaHumanCharacter` | beta | beta |
| `Mutable` | `Engine/Plugins/Mutable` | beta | beta |
| `Iris` | `Engine/Plugins/Experimental/Iris` | beta | beta |
| `NetworkPrediction` | `Engine/Plugins/Runtime/NetworkPrediction` | beta | beta |
| `OnlineServicesEOS` | `Engine/Plugins/Online/OnlineServicesEOS` | stable | stable |
| `Gauntlet` | `Engine/Plugins/Experimental/Gauntlet` | beta | beta |
| `PythonScriptPlugin` | `Engine/Plugins/Experimental/PythonScriptPlugin` | beta | beta |
| `EditorScriptingUtilities` | `Engine/Plugins/Editor/EditorScriptingUtilities` | beta | beta |

## Assignment to genres (profile proposal)

Identifiers from `genres.json`. A skill's genre profile is created only for pairs in this table; the final scope comes from the genre acceptance criteria.

| Area | Plugins | Genres and modifiers |
|---|---|---|
| Core | GameplayAbilities, EnhancedInput, CommonUI, ModelViewViewModel, GameFeatures, ModularGameplay, DataValidation, Interchange | all |
| Animation and camera | ControlRig, IKRig, PoseSearch, MotionWarping, ContextualAnimation, GameplayCameras | `tpp_action`, `action_adventure`, `fighting`, `stealth`, `sports`, `fps`, `rpg`, `survival_horror` |
| Movement | Mover, ChaosVehiclesPlugin | `platformer`, `metroidvania`, `racing` |
| AI | StateTree, SmartObjects, MassGameplay, ZoneGraph, TargetingSystem | `strategy`, `stealth`, `sim_management`, `moba`, `fps`, `tpp_action`, `open_world` |
| World | PCG, Water, LandscapePatch, GeometryCollectionPlugin | `open_world`, `survival_horror`, `sandbox_building`, `roguelike`, `fps`, `racing` |
| Effects and audio | Niagara, Metasound, AudioModulation, Harmonix | all; Harmonix: `rhythm` |
| Characters | ChaosCloth, HairStrands, MetaHumanCharacter, Mutable | `rpg`, `narrative_adventure`, `action_adventure`, `tpp_action`, `fighting` |
| Network | Iris, NetworkPrediction, OnlineServicesEOS | `multiplayer_online`, `coop`, `moba`, `fps` |
| Tests | Gauntlet | all |
| Editor tools (`Q-ARCHITECTURE-002`) | PythonScriptPlugin, EditorScriptingUtilities | all; editor audits and automation only, not mechanics |

## Coverage state (packages 2026-11-28; plugin presence rechecked 2026-12-05)

On 2026-12-05 both pins were bound on the machine that ran `python tools/ccgs_currency.py`: all 39 allowlisted `.uplugin` files were present, source fingerprints matched the stamp, and the status column above was corrected where it disagreed (`ModelViewViewModel` is beta on both pins). That check is **presence**, not a skill Automation run. Execution packages below stay NOT ASSESSED until a test log exists.

Measurement: `ue-*` skills and other engine skills (excluding Fab `plugin-*`) that name the plugin, together with `references/`. "Yes" means the package contains that element (a text pattern), not that it is complete. A package is complete when it has every element and profiles for the genres in the assignment table.

| Plugin | Skills | C++ | Blueprint | Data | Python | Test | 5.8.4 | Genres (of 20) |
|---|---|---|---|---|---|---|---|---|
| `GameplayAbilities` | 9 | yes | yes | yes | yes | yes | yes | 8 |
| `EnhancedInput` | 10 | yes | yes | yes | yes | yes | yes | 9 |
| `CommonUI` | 20 | yes | yes | yes | yes | yes | yes | 2 |
| `ModelViewViewModel` | 13 | yes | yes | yes | yes | yes | yes | 5 |
| `GameFeatures` | 5 | yes | yes | yes | yes | yes | yes | core |
| `ModularGameplay` | 6 | yes | yes | yes | yes | yes | yes | core |
| `DataValidation` | 24 | yes | yes | yes | yes | yes | yes | 2 |
| `Interchange` | 11 | yes | yes | yes | yes | yes | yes | 7 |
| `ControlRig` | 6 | yes | yes | yes | yes | yes | yes | 6 |
| `IKRig` | 5 | yes | yes | yes | yes | yes | yes | 8 |
| `PoseSearch` | 8 | yes | yes | yes | yes | yes | yes | 2 |
| `MotionWarping` | 8 | yes | yes | yes | yes | yes | yes | 3 |
| `ContextualAnimation` | 1 | yes | yes | yes | yes | yes | yes | 10 |
| `GameplayCameras` | 4 | yes | yes | yes | yes | yes | yes | 10 |
| `Mover` | 17 | yes | yes | yes | yes | yes | yes | 2 |
| `ChaosVehiclesPlugin` | 2 | yes | yes | yes | yes | yes | yes | 1 |
| `StateTree` | 19 | yes | yes | yes | yes | yes | yes | 2 |
| `SmartObjects` | 5 | yes | yes | yes | yes | yes | yes | 3 |
| `MassGameplay` | 11 | yes | yes | yes | yes | yes | yes | 1 |
| `ZoneGraph` | 10 | yes | yes | yes | yes | yes | yes | 1 |
| `TargetingSystem` | 1 | yes | yes | yes | yes | yes | yes | 7 |
| `PCG` | 28 | yes | yes | yes | yes | yes | yes | 2 |
| `Water` | 6 | yes | yes | yes | yes | yes | yes | 1 |
| `LandscapePatch` | 1 | yes | yes | yes | yes | yes | yes | 6 |
| `GeometryCollectionPlugin` | 1 | yes | yes | yes | yes | yes | yes | 6 |
| `Niagara` | 43 | yes | yes | yes | yes | yes | yes | 3 |
| `Metasound` | 8 | yes | yes | yes | yes | yes | yes | 7 |
| `AudioModulation` | 2 | yes | yes | yes | yes | yes | yes | 1 |
| `Harmonix` | 1 | yes | yes | yes | yes | yes | yes | 6 |
| `ChaosCloth` | 3 | yes | yes | yes | yes | yes | yes | 0 (5 candidates) |
| `HairStrands` | 1 | yes | yes | yes | yes | yes | yes | 6 |
| `MetaHumanCharacter` | 10 | yes | yes | yes | yes | yes | yes | 0 (5 candidates) |
| `Mutable` | 3 | yes | yes | yes | yes | yes | yes | 0 (5 candidates) |
| `Iris` | 23 | yes | yes | yes | yes | yes | yes | 2 |
| `NetworkPrediction` | 14 | yes | yes | yes | yes | yes | yes | 1 |
| `OnlineServicesEOS` | 12 | yes | yes | yes | yes | yes | yes | 0 |
| `Gauntlet` | 6 | yes | yes | yes | yes | yes | yes | 1 |
| `PythonScriptPlugin` | 24 | n/a | n/a | n/a | yes | n/a | yes | tool |
| `EditorScriptingUtilities` | 5 | n/a | n/a | n/a | yes | n/a | yes | tool |

- Batch A (2026-11-28): new skills `ue-harmonix-music-clock` and `ue-motion-contextual-anim`; deepened `ue-aiinp-targeting`, `ue-chaos-destruction`, `ue-chaos-hair`, `ue-world-landmass`. "Test" here means: a described project test with an evidence line `CCGS_*` (or the built-in tests `Harmonix.*`); none had been run on the engine yet, so the state is NOT ASSESSED until the first run. Remaining gaps: editor Python scripts, Automation/Functional tests, genre profiles (batches B and C).
- Batch B (2026-11-28): the Blender prompt package [`docs/prompty/blender.md`](prompty/blender.md), 11 prompts (static mesh, skeleton, IK Rig, clips, root motion, Contextual Animation scenes, Geometry Collection source, terrain patch, groom through Alembic, cloth, vehicle); each ends with a check by a UE skill. Deepened `ue-import-interchange` (collision, LOD, and socket naming, 5.7/5.8 pipeline differences, Python audit), `ue-ik-rig-setup` (auto-characterization, the "Blender Rigify" template only on 5.8.4), and `ue-control-rig-authoring` (modules, tests `ControlRig.Units.*`, source from Blender). The test for Interchange and IKRig is a described project test with a `CCGS_*` line (the IKRig plugin has no Automation tests); ControlRig also has built-in engine tests. Nothing had been run yet: NOT ASSESSED. Blender 5.2 is waiting for login confirmation (`python tools/toolchain.py status`), so the prompts were not executed.
- Batch C (2026-11-28): deepened `ue-gas-setup` (effect components from 5.3, correction: `GrantedAbilities` is deprecated; Python audit; engine tests `System.AbilitySystem`; profiles for 8 genres from `genres.json`), `ue-enhanced-input` (`Mappings` deprecated from 5.7, `DefaultKeyMappings` in their place; tests `Input.` 33/60; profiles for 9 genres), `ue-cpp-game-features` (GameFeatures and ModularGameplay: Blueprint surface, console commands, tests `GameFeaturePlugin.Subsystem`; ModularGameplay has no engine tests). "core" in the genre column means: project architecture, `genres.json` does not assign it to a mechanic. Python in every skill requires `PythonScriptPlugin`. Since decision `Q-ARCHITECTURE-002` it is on the `engine_plugins` list together with `EditorScriptingUtilities`, but the project must enable it in `.uproject`; without that the Python step is "n/a", and the same check goes through the editor or Blueprint. Nothing was run: NOT ASSESSED.
- Batch D (2026-11-28): execution packages in 21 skills, by department. Animation and movement: `ue-motion-pose-search-db`, `ue-motion-warping`, `ue-cpp-gameplay-cameras`, `ue-mover`, `ue-chaos-vehicles`. AI and world: `ue-smart-objects`, `ue-mass-spawning`, `ue-mass-crowd-zonegraph`, `ue-pcg-framework`, `ue-world-water`. Characters: `ue-chaos-cloth`, `ue-metahuman-creator`, `ue-mutable`. Audio: `ue-metasounds`, `ue-audio-modulation`. Network and the rest: `ue-iris-replication`, `ue-nianet-network-prediction`, `ue-onlgeo-eos-setup`, `ue-ui-mvvm`, `ue-asset-pipeline` (DataValidation from Python), `ue-automation-tests` (Gauntlet controller data). Each package has a 5.7.4/5.8.4 table with a path in the installed engine, a read-only Python audit with a `CCGS_*` line, an engine-test filter checked for a unique prefix, and profiles from `genres.json`. Plugins with no engine tests on either pin: PoseSearch, MotionWarping, Mover, ChaosVehicles, ZoneGraph, NetworkPrediction, DataValidation, Gauntlet (for those, "Test" is a described project test; Mutable is checked by the `CustomizableObjectValidation` commandlets and related ones). Iris tests (`Net.*`, 1078 on 5.7.4, 1229 on 5.8.4) are in `ReplicationSystemTestPlugin`, which is not on the `engine_plugins` list; enabling it is an owner decision, and until then those tests are NOT ASSESSED. Character skills have no system in `genres.json`, so "5 candidates" are the genres from the assignment table, accepted only when the genre's project document names that feature. EOS: placeholders `<EOS_...>` only, a secrets scan in ordinary Python. Nothing was run on the engine: NOT ASSESSED.
