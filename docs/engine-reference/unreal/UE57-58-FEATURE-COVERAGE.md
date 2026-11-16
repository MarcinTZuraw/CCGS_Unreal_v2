# UE 5.7 / 5.8 feature coverage (CCGS knowledge skills)

Built 2026-11-16 from the official release notes ([5.7](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7), [5.8](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8)), Epic's versioned documentation and the read-only plugin inventory of the installed 5.7.4 and 5.8.4 engines. Each row names the CCGS skill, the pins, the status per pin and the primary source. Pins: UE 5.7.4 and UE 5.8.4 (`project.yaml` `engine.version` selects one).

| Feature | Skill | Pins | Status 5.7.4 | Status 5.8.4 | Plugin(s) | Primary source |
|---|---|---|---|---|---|---|
| Unreal MCP (Model Context Protocol server in the editor) | `ue-unreal-mcp` | 5.8.4 only | Not available | Experimental | `ModelContextProtocol`, `AllToolsets`, `ToolsetRegistry`, `Terminal` | [Unreal MCP in Unreal Editor (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor?application_version=5.8) |
| Authoring Unreal MCP toolsets (Toolset Registry) | `ue-mcp-toolsets` | 5.8.4 only | Not available | Experimental | `ToolsetRegistry`, `ModelContextProtocol` | [Unreal MCP in Unreal Editor - Authoring MCP Tools (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor?application_version=5.8#authoringmcptools) |
| Mesh Terrain / Mesh Partition | `ue-mesh-terrain` | 5.8.4 only | Not available | Experimental | `MeshPartition`, `MeshPartitionWater`, `PCGMeshPartitionInterop`, `MeshTerrainMode` | [Mesh Terrain (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/mesh-terrain-in-unreal-engine?application_version=5.8) |
| MetaHuman Crowds | `ue-metahuman-crowds` | 5.8.4 only | Not available | Experimental | `MetaHumanCrowd`, `MetaHumanCharacter` | [MetaHuman Crowds](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-crowds-in-unreal-engine?application_version=5.8) |
| MetaHuman Creator in Unreal Engine | `ue-metahuman-creator` | 5.7.4 + 5.8.4 | Available | Available. 5.8 adds combined head+body Mesh to MetaHuman from any topology, unbaked materials/textures, custom lighting preview scenes | `MetaHumanCharacter`, `MetaHumanSDK`, `MetaHumanCoreTech` | [MetaHuman Creator in Unreal Engine](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-creator-in-unreal-engine?application_version=5.8) |
| MetaHuman Animator and Live Link Face | `ue-metahuman-animator` | 5.7.4 + 5.8.4 | Available. Live Link real-time animation via Blueprint, improved checkerboard calibration, Calibration Diagnostics plugin | Available. Single-camera body capture | `MetaHuman`, `MetaHumanLiveLink`, `MetaHumanCalibrationDiagnostics`, `MetaHumanBodyTracker` | [UE 5.7 release notes - MetaHuman Animator](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#metahumananimator) |
| Procedural Vegetation Editor (PVE) | `ue-procedural-vegetation` | 5.7.4 + 5.8.4 | Experimental | Experimental | `ProceduralVegetationEditor` | [Procedural Vegetation Editor (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-vegetation-editor-in-unreal-engine?application_version=5.8) |
| Composure (real-time compositing) | `ue-composure` | 5.7.4 + 5.8.4 | Experimental | Beta | `Composite`, `Composure`, `ComposureShared` | [Composure (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/composure?application_version=5.8) |
| Live Link Hub and Mocap Manager | `ue-live-link-hub` | 5.7.4 + 5.8.4 | Available | Production-Ready | `LiveLinkHub`, `LiveLink`, `LiveLinkDevice`, `LiveLinkUnrealDevice` | [Live Link Hub (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/live-link-hub-in-unreal-engine?application_version=5.8) |
| MegaLights | `ue-megalights` | 5.7.4 + 5.8.4 | Beta | Production Ready | engine feature | [MegaLights (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/megalights-in-unreal-engine?application_version=5.8) |
| Lumen GI scalability and Lumen Lite | `ue-lumen-gi` | 5.7.4 + 5.8.4 | Lumen production | Lumen Lite | engine feature | [Lumen Performance Guide (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine?application_version=5.8) |
| Substrate materials | `ue-substrate` | 5.7.4 + 5.8.4 | Production-ready, enabled by default for new projects | Production-ready | engine feature | [Overview of Substrate Materials (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine?application_version=5.8) |
| Nanite Foliage, Assemblies, Voxels and Dynamic Wind | `ue-nanite-foliage` | 5.7.4 + 5.8.4 | Experimental | Experimental | `DynamicWind`, `NaniteAssemblyEditorUtils` | [Nanite Foliage (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-foliage?application_version=5.8) |
| Heterogeneous Volumes and Fog Screen Space Scattering | `ue-volumetrics` | 5.7.4 + 5.8.4 | Heterogeneous Volumes Beta | FSSS Experimental on Exponential Height Fog | engine feature | [UE 5.7 release notes - Heterogeneous Volumes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#niagaraheterogeneousvolumes) |
| PCG Framework (5.7 Production Ready, 5.8 additions) | `ue-pcg-framework` | 5.7.4 + 5.8.4 | Production Ready | Production Ready | `PCG`, `PCGPythonInterop`, `PCGGeometryScriptInterop`, `PCGFastGeoInterop` | [UE 5.7 release notes - PCG](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#proceduralcontentgeneration(pcg)) |
| Dataflow graphs (Chaos assets) and Chaos Flesh | `ue-dataflow` | 5.7.4 + 5.8.4 | Available | Runtime graph evaluation, skeletal mesh authoring, constraint toolkit, in-graph caching | `Dataflow`, `ChaosFlesh`, `DataflowAgent`, `DataflowVolumetricPlugin` | [Dataflow Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/dataflow-overview?application_version=5.8) |
| Chaos Cloth (panel cloth editor, outfits) | `ue-chaos-cloth` | 5.7.4 + 5.8.4 | Cloth Editor Beta | Production ready | `ChaosCloth`, `ChaosClothAsset`, `ChaosClothEditor`, `ChaosOutfitAsset`, `ChaosClothAssetDataflowNodes` | [Panel Cloth Editor Overview (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview?application_version=5.8) |
| Groom and Chaos Hair | `ue-chaos-hair` | 5.7.4 + 5.8.4 | Available | Adds Nanite-compatible rendering and simulation, card generation to skeletal mesh, groom cut/curl tools, prototype strand rendering | `HairStrands` | [UE 5.7 release notes - Chaos Hair](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#chaoshair) |
| Fast Geometry Streaming (FastGeo) | `ue-fast-geometry-streaming` | 5.7.4 + 5.8.4 | Experimental | Experimental | `FastGeoStreaming`, `PCGFastGeoInterop` | [UE 5.8 release notes - Fast Geometry Streaming](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#fastgeometrystreaming(experimental)) |
| Motion Matching (Pose Search) and Chooser integration | `ue-motion-matching` | 5.7.4 + 5.8.4 | Pose Search available | Available | `PoseSearch`, `Chooser` | [Motion Matching (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine?application_version=5.8) |
| Mover plugin (next-gen character movement) | `ue-mover` | 5.7.4 + 5.8.4 | Experimental | Experimental | `Mover`, `NetworkPrediction`, `ChaosMover` | [Mover (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/mover-in-unreal-engine?application_version=5.8) |
| Iris replication system | `ue-iris-replication` | 5.7.4 + 5.8.4 | Beta | Production-ready for licensees | `Iris` | [Iris Replication System (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/iris-replication-system-in-unreal-engine?application_version=5.8) |
| Control Rig Physics, Dynamics and Direct Mesh Controls | `ue-control-rig-physics` | 5.7.4 + 5.8.4 | Control Rig Physics with world collisions | Control Rig Physics Beta | `ControlRig`, `ControlRigPhysics`, `ControlRigDynamics`, `DirectMeshControl` | [UE 5.7 release notes - Control Rig Physics](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#worldcollisionsforcontrolrigphysics) |
| IK Rig retargeting (5.7/5.8 changes) | `ue-ik-retargeting` | 5.7.4 + 5.8.4 | Production retargeter with perf/foot-contact improvements | Foot Definition, Retarget Override Sets | `IKRig`, `RigMapper` | [IK Rig Retargeting (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine?application_version=5.8) |
| Skeletal Editor: blendshapes, sculpting, skinning | `ue-skeletal-editor-blendshapes` | 5.7.4 + 5.8.4 | Blendshapes and sculpting tools in the Skeletal Editor | Expanded rigging and blendshape tools | `SkeletalMeshModelingTools` | [UE 5.7 release notes - Blendshapes and Sculpting](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#blendshapesandsculptingtools) |
| Mutable (Customizable Objects) | `ue-mutable` | 5.7.4 + 5.8.4 | Available | Production ready | `Mutable`, `MutableClothing`, `MutableDataflow`, `MutableAssetUserData` | [UE 5.7 release notes - Dataless Mutable](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#datalessmutable(experimental)) |
| Sequencer and animation-mode tools (5.7/5.8) | `ue-sequencer-anim-tools` | 5.7.4 + 5.8.4 | Sequence Validator Experimental | Linked selection/filters, Simple View, AutoBake, Animation Mixing | `SequenceValidator`, `EaseCurveTool` | [UE 5.7 release notes - Sequence Validator](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#sequencevalidator(experimental)) |
| Movie Render Graph / Movie Render Queue | `ue-movie-render-graph` | 5.7.4 + 5.8.4 | Movie Render Graph available | Production Ready | `MovieRenderPipeline`, `AccumulationDOF` | [UE 5.7 release notes - Movie Render Graph](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#materialparametercollectionmodifier) |
| Audio Insights, Waveform Editor and WASAPI | `ue-audio-insights` | 5.7.4 + 5.8.4 | Audio Insights Beta | Audio Insights Production Ready | `AudioInsights`, `AudioInsightsRuntime`, `WaveformEditor` | [Audio Insights (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-insights-in-unreal-engine?application_version=5.8) |
| Audio subtitles and closed captions | `ue-audio-subtitles` | 5.7.4 + 5.8.4 | Plugin | Beta: nested MetaSound support, per-platform display overrides, Level Sequence preview without PIE, per-locale duration, new queue functions, Comment field | `SubtitlesAndClosedCaptions` | [UE 5.7 release notes - Audio Subtitle Plugin](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#audiosubtitleplugin) |
| MetaSound Node Configuration, Templates and CAT | `ue-metasound-node-config` | 5.7.4 + 5.8.4 | Node Configuration introduced | Node Configuration Experimental expansions | `Metasound` | [UE 5.7 release notes - MetaSound Node Configuration](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#metasoundnodeconfiguration) |
| Incremental cooking and Zen cooked output | `ue-cook-iteration` | 5.7.4 + 5.8.4 | Incremental Cooking Beta | Incremental Cooking Beta | engine feature | [UE 5.7 release notes - Incremental Cooking](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#incrementalcooking(beta)) |
| In-editor AI Assistant (Epic) | `ue-ai-assistant` | 5.7.4 + 5.8.4 | Experimental | Plugin present | `AIAssistant` | [UE 5.7 release notes - AI Assistant](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#aiassistant(experimental)) |
| Motion Design (Avalanche) | `ue-motion-design` | 5.7.4 + 5.8.4 | Production Ready | Available | `Avalanche` | [UE 5.7 release notes - Motion Design](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#motiondesignproductionready) |
| Editor Sandboxes and 5.8 editor workflow features | `ue-editor-sandboxes` | 5.7.4 + 5.8.4 | User Asset Tags, Home Screen, orthographic clipping | Sandboxes | `SandboxedEditing` | [UE 5.8 release notes - Sandboxes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#sandboxes) |
| Editor bridge on UE 5.7.4 (no official MCP): Python and Remote Control | `ue-editor-bridge-574` | 5.7.4 + 5.8.4 | Official paths: Python Editor Script Plugin and Remote Control API | Same paths exist | `PythonScriptPlugin`, `EditorScriptingUtilities`, `RemoteControl`, `RemoteControlWebInterface` | [Scripting the Unreal Editor Using Python (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python?application_version=5.7) |

## Already covered by existing skills (checked, not duplicated)

| Feature | Existing skill |
|---|---|
| World Partition (incl. 5.8 notes) | `ue-world-partition` |
| StateTree / Behavior Trees | `ue-behavior-trees` |
| Mass Entity / crowds AI | `ue-mass-ai` |
| Chaos physics / destruction | `ue-physics-chaos` |
| MetaSounds authoring | `ue-metasounds` |
| Niagara | `ue-niagara`, `ue-niagara-vfx` |
| Replication audit | `ue-replication-audit` |
| Enhanced Input | `ue-enhanced-input` |
| UMG / CommonUI | `ue-umg-commonui` |
| Interchange import | `ue-import-interchange` |
| Insights profiling | `ue-insights-profile` |
| Packaging / build | `ue-packaging`, `ue-build-package` |

## Imported C++ skills (quodsoler, MIT)

- `ue-cpp-animation-system` (upstream `ue-animation-system`): 112 identifiers checked, 2 only in 5.8.4
- `ue-mover` (merged from `ue-cpp-mover`; `references/quodsoler-ue-mover.md`) (upstream `ue-mover`): 191 identifiers checked, 11 only in 5.8.4
- `ue-cpp-gameplay-cameras` (upstream `ue-gameplay-cameras`): 309 identifiers checked, 7 only in 5.8.4
- `ue-cpp-game-features` (upstream `ue-game-features`): 91 identifiers checked, 3 only in 5.8.4
- `ue-cpp-sequencer-cinematics` (upstream `ue-sequencer-cinematics`): 128 identifiers checked, 0 only in 5.8.4
- `ue-cpp-savegames` (upstream `ue-serialization-savegames`): 90 identifiers checked, 0 only in 5.8.4
- `ue-cpp-state-trees` (upstream `ue-state-trees`): 180 identifiers checked, 2 only in 5.8.4
- `ue-cpp-async-threading` (upstream `ue-async-threading`): 139 identifiers checked, 0 only in 5.8.4
- `ue-cpp-project-context` (upstream `ue-project-context`): 21 identifiers checked, 0 only in 5.8.4
- `ue-cpp-data-assets-tables` (upstream `ue-data-assets-tables`): 77 identifiers checked, 1 only in 5.8.4
- `ue-cpp-gameplay-tags-messaging` (upstream `ue-gameplay-tags-messaging`): 103 identifiers checked, 0 only in 5.8.4
- `ue-cpp-module-build-system` (upstream `ue-module-build-system`): 153 identifiers checked, 2 only in 5.8.4
- `ue-cpp-editor-tools` (upstream `ue-editor-tools`): 169 identifiers checked, 0 only in 5.8.4
- `ue-physics-chaos` (merged from `ue-cpp-physics-collision`; `references/quodsoler-ue-physics-collision.md`) (upstream `ue-physics-collision`): 114 identifiers checked, 4 only in 5.8.4
- `ue-cpp-materials-rendering` (upstream `ue-materials-rendering`): 97 identifiers checked, 1 only in 5.8.4
- `ue-pcg-framework` (merged from `ue-cpp-procedural-generation`; `references/quodsoler-ue-procedural-generation.md`) (upstream `ue-procedural-generation`): 259 identifiers checked, 4 only in 5.8.4

Details and the 5.8-only names: `docs/UE_SKILLS_IMPORTED.md`.

## Engine selection

`project.yaml` `engine.version` -> installed engine: `python tools/ue_engine_path.py` (see `VERSION.md`).

## Not yet covered (open)

- Smart Objects, navigation per-mesh areas, platform/XR-specific changes, Interchange 5.8 additions, media playback (Tiled Mipmap Video, Experimental), Horde analytics (Experimental): release notes reviewed, no dedicated skill yet.
- Topic list from the separate reference-repo audit: pending.

## Own CCGS skills on topics from unlicensed sources (provenance `wlasny_PP`)

| Topic | Skill | Pins | Source |
|---|---|---|---|
| Programming subsystems | `ue-subsystems` | 5.7.4 + 5.8.4 (same Epic page text; identifiers in both trees) | [5.7](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine?application_version=5.7), [5.8](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine?application_version=5.8) |
| Logging and asserts | `ue-logging-and-assertions` | 5.7.4 + 5.8.4 (same Epic page text) | [Logging 5.8](https://dev.epicgames.com/documentation/en-us/unreal-engine/logging-in-unreal-engine?application_version=5.8), [Asserts 5.8](https://dev.epicgames.com/documentation/en-us/unreal-engine/asserts-in-unreal-engine?application_version=5.8) |

Topic list: `KEVINPBUCKLEY-TOPIC-MAP.md` (no text copied). The other gaps there are open.
