# Unreal Engine 5.7 / 5.8 — Optional Plugins & Systems

**Last verified:** 2026-11-16 (plugin inventory below: read-only check of the installed UE 5.7.4 and UE 5.8.4 engines; the 5.7 sections further down date from 2026-02-13)

> **Engine lines:** this kit supports UE **5.7.4** and **5.8.4**. This file describes 5.7; for what changes on 5.8 (toolchain, Target.cs, removed deprecations, Enhanced Input, Lumen, MetaHuman) read [ENGINE-COMPATIBILITY.md](ENGINE-COMPATIBILITY.md) and check `project.yaml` `engine.version` first.

This document indexes **optional plugins and systems** available in Unreal Engine 5.7.
These are NOT part of the core engine but are commonly used for specific game types.


## Plugin inventory per engine line (UE 5.7.4 / UE 5.8.4)

Read-only check of the `.uplugin` files in the installed engines (2026-11-16). `EnabledByDefault` is the value in the `.uplugin`; *not set* means the field is absent. Enabling any of these is a project decision (edit of the `.uproject`: lock + "May I write"). Status and steps: the linked skill.

| `.uplugin` | Name in Edit > Plugins | UE 5.7.4 | UE 5.8.4 | Skill |
|---|---|---|---|---|
| `AccumulationDOF` | Accumulation Depth of Field | absent | present, default not set | `ue-movie-render-graph` |
| `AIAssistant` | AI Assistant | present, default false | present, default false | `ue-ai-assistant` |
| `AllToolsets` | All Toolsets | absent | present, default false | `ue-unreal-mcp` |
| `AudioInsights` | Audio Insights | present, default true | present, default true | `ue-audio-insights` |
| `AudioInsightsRuntime` | Audio Insights Runtime | absent | present, default true | `ue-audio-insights` |
| `Avalanche` | Motion Design | present, default false | present, default false | `ue-motion-design` |
| `ChaosCloth` | Chaos Cloth | present, default true | present, default true | `ue-chaos-cloth` |
| `ChaosClothAsset` | Chaos Cloth Asset | present, default false | present, default false | `ue-chaos-cloth` |
| `ChaosClothAssetDataflowNodes` | Chaos Cloth Asset Dataflow Nodes | absent | present, default not set | `ue-chaos-cloth` |
| `ChaosClothEditor` | Chaos Cloth Editor | present, default false | present, default false | `ue-chaos-cloth` |
| `ChaosFlesh` | Chaos Flesh | present, default false | present, default false | `ue-dataflow` |
| `ChaosMover` | Chaos Mover | present, default not set | present, default not set | `ue-mover` |
| `ChaosOutfitAsset` | Chaos Outfit Asset | present, default false | present, default false | `ue-chaos-cloth` |
| `Chooser` | Chooser | present, default false | present, default false | `ue-motion-matching` |
| `Composite` | Composure | present, default false | present, default false | `ue-composure` |
| `Composure` | Legacy Composure | present, default false | present, default false | `ue-composure` |
| `ComposureShared` | Composure Shared | absent | present, default false | `ue-composure` |
| `ControlRig` | Control Rig | present, default true | present, default true | `ue-control-rig-physics` |
| `ControlRigDynamics` | ControlRigDynamics | absent | present, default not set | `ue-control-rig-physics` |
| `ControlRigPhysics` | ControlRigPhysics | present, default not set | present, default true | `ue-control-rig-physics` |
| `Dataflow` | Editor DataflowGraph | present, default true | present, default true | `ue-dataflow` |
| `DataflowAgent` | DataflowAgent | absent | present, default false | `ue-dataflow` |
| `DataflowVolumetricPlugin` | DataflowVolumetric | absent | present, default not set | `ue-dataflow` |
| `DirectMeshControl` | Direct Mesh Control | absent | present, default false | `ue-control-rig-physics` |
| `DynamicWind` | Dynamic Wind | present, default false | present, default false | `ue-nanite-foliage` |
| `EaseCurveTool` | Ease Curve Tool | present, default true | present, default true | `ue-sequencer-anim-tools` |
| `EditorScriptingUtilities` | Editor Scripting Utilities | present, default false | present, default false | `ue-editor-bridge-574` |
| `FastGeoStreaming` | FastGeo Streaming | present, default false | present, default false | `ue-fast-geometry-streaming` |
| `GameplayBehaviorSmartObjects` | Gameplay Behavior Smart Objects | present, default not set (experimental) | present, default not set (experimental) | `ue-smart-objects` |
| `HairStrands` | Groom | present, default false | present, default false | `ue-chaos-hair` |
| `IKRig` | IK Rig | present, default true | present, default true | `ue-ik-retargeting` |
| `Interchange` | Interchange Framework | present, default true | present, default true | `ue-interchange-58`, `ue-import-interchange` |
| `InterchangeEditor` | Interchange Editor | present, default true | present, default true | `ue-interchange-58`, `ue-import-interchange` |
| `Iris` | Iris | present, default false | present, default false | `ue-iris-replication` |
| `LiveLink` | Live Link | present, default false | present, default false | `ue-live-link-hub` |
| `LiveLinkDevice` | Live Link Device Framework | present, default false | present, default false | `ue-live-link-hub` |
| `LiveLinkHub` | Live Link Hub | present, default false | present, default false | `ue-live-link-hub` |
| `LiveLinkUnrealDevice` | Live Link Hub Unreal Device | present, default false | present, default false | `ue-live-link-hub` |
| `MeshPartition` | Mesh Partition | absent | present, default not set | `ue-mesh-terrain` |
| `MeshPartitionWater` | Mesh Partition Water | absent | present, default not set | `ue-mesh-terrain` |
| `MeshTerrainMode` | Mesh Terrain Mode | absent | present, default false | `ue-mesh-terrain` |
| `MetaHuman` | MetaHuman Animator | present, default not set | present, default not set | `ue-metahuman-animator` |
| `MetaHumanCalibrationDiagnostics` | MetaHuman Animator Calibration Diagnostics | present, default not set | present, default not set | `ue-metahuman-animator` |
| `MetaHumanCharacter` | MetaHuman Creator | present, default false | present, default false | `ue-metahuman-creator`, `ue-metahuman-crowds` |
| `MetaHumanCoreTech` | MetaHuman Core Tech | present, default false | present, default false | `ue-metahuman-creator` |
| `MetaHumanCrowd` | MetaHuman Crowd | absent | present, default false | `ue-metahuman-crowds` |
| `MetaHumanLiveLink` | MetaHuman Live Link | present, default not set | present, default not set | `ue-metahuman-animator` |
| `MetaHumanSDK` | MetaHuman SDK | present, default true | present, default true | `ue-metahuman-creator`, `ue-metahuman-runtime` |
| `Metasound` | MetaSound | present, default true | present, default true | `ue-metasound-node-config` |
| `ModelContextProtocol` | Unreal MCP | absent | present, default false | `ue-mcp-toolsets`, `ue-unreal-mcp` |
| `Mover` | Mover | present, default not set | present, default not set | `ue-mover` |
| `MovieRenderPipeline` | Movie Render Queue | present, default false | present, default false | `ue-movie-render-graph` |
| `Mutable` | Mutable | present, default false | present, default false | `ue-mutable` |
| `MutableAssetUserData` | Mutable Asset User Data | absent | present, default true | `ue-mutable` |
| `MutableClothing` | Mutable Clothing | present, default false | present, default false | `ue-mutable` |
| `MutableDataflow` | Mutable Dataflow Extensions | present, default false | present, default false | `ue-mutable` |
| `NaniteAssemblyEditorUtils` | Nanite Assembly Editor Utilities | present, default false | present, default false | `ue-nanite-foliage` |
| `NetworkPrediction` | Network Prediction | present, default false | present, default false | `ue-mover` |
| `NiagaraSimCaching` | Niagara Sim Caching | present, default true | present, default true | `ue-niagara-sequenced-effects` |
| `OpenXR` | OpenXR | present, default false | present, default false | `ue-xr-openxr` |
| `PCG` | Procedural Content Generation Framework (PCG) | present, default false | present, default true | `ue-pcg-framework` |
| `PCGFastGeoInterop` | Procedural Content Generation Framework (PCG) FastGeo Interop | present, default false | present, default false | `ue-fast-geometry-streaming`, `ue-pcg-framework` |
| `PCGGeometryScriptInterop` | Procedural Content Generation Framework (PCG) Geometry Script Interop | present, default false | present, default false | `ue-pcg-framework` |
| `PCGMeshPartitionInterop` | Procedural Content Generation Framework (PCG) Mesh Partition Interop | absent | present, default false | `ue-mesh-terrain` |
| `PCGPythonInterop` | Procedural Content Generation Framework (PCG) Python Interop | present, default false | present, default false | `ue-pcg-framework` |
| `PoseSearch` | Pose Search | present, default false | present, default false | `ue-motion-matching` |
| `ProceduralVegetationEditor` | Procedural Vegetation Editor | present, default false | present, default false | `ue-procedural-vegetation` |
| `PythonScriptPlugin` | Python Editor Script Plugin | present, default false | present, default false | `ue-editor-bridge-574`, `ue-pie-python` |
| `RemoteControl` | Remote Control API | present, default not set | present, default not set | `ue-editor-bridge-574` |
| `RemoteControlWebInterface` | Remote Control Web Interface | present, default not set | present, default not set | `ue-editor-bridge-574` |
| `RigMapper` | Rig Mapper | present, default false | present, default false | `ue-ik-retargeting` |
| `SandboxedEditing` | Sandboxes | absent | present, default false | `ue-editor-sandboxes` |
| `SequenceValidator` | Sequence Validator | present, default true | present, default true | `ue-sequencer-anim-tools` |
| `SkeletalMeshModelingTools` | Skeletal Mesh Editing Tools | present, default true | present, default true | `ue-skeletal-editor-blendshapes` |
| `SmartObjects` | Smart Objects | present, default false | present, default false | `ue-smart-objects` |
| `SubtitlesAndClosedCaptions` | Subtitles and Closed Captions | present, default false | present, default false | `ue-audio-subtitles` |
| `Terminal` | Terminal | absent | present, default false | `ue-unreal-mcp` |
| `ToolsetRegistry` | Toolset Registry | absent | present, default false | `ue-mcp-toolsets`, `ue-unreal-mcp` |
| `WaveformEditor` | Waveform Editor | present, default false | present, default false | `ue-audio-insights` |

Feature status per line (Experimental / Beta / Production): `UE57-58-FEATURE-COVERAGE.md`.

---

## How to Use This Guide

**✅ Detailed Documentation Available** - See `plugins/` directory for comprehensive guides
**🟡 Brief Overview Only** - Links to official docs, use WebSearch for details
**⚠️ Experimental** - May have breaking changes in future versions
**📦 Plugin Required** - Must be enabled in `Edit > Plugins`

---

## Production-Ready Systems (Detailed Docs Available)

### ✅ Gameplay Ability System (GAS)
- **Purpose:** Modular ability system (abilities, attributes, effects, cooldowns, costs)
- **When to use:** RPGs, MOBAs, shooters with abilities, any ability-based gameplay
- **Knowledge Gap:** GAS stable since UE4, UE5 improvements post-cutoff
- **Status:** Production-Ready
- **Plugin:** `GameplayAbilities` (built-in, off by default; enable only after a project decision). A vendor command list does not enable it. See [../../GAS-POLECENIA.md](../../GAS-POLECENIA.md).
- **Detailed Docs:** [plugins/gameplay-ability-system.md](plugins/gameplay-ability-system.md)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-for-unreal-engine?application_version=5.7

---

### ✅ CommonUI
- **Purpose:** Cross-platform UI framework (automatic gamepad/mouse/touch input routing)
- **When to use:** Multi-platform games (console + PC), input-agnostic UI
- **Knowledge Gap:** Production-ready in UE5+, major improvements post-cutoff
- **Status:** Production-Ready
- **Plugin:** `CommonUI` (built-in, enable in Plugins)
- **Detailed Docs:** [plugins/common-ui.md](plugins/common-ui.md)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/commonui-plugin-for-advanced-user-interfaces-in-unreal-engine?application_version=5.7

---

### ✅ Gameplay Camera System
- **Purpose:** Modular camera management (camera modes, blending, context-aware cameras)
- **When to use:** Games needing dynamic camera behavior (3rd person, aiming, vehicles)
- **Knowledge Gap:** NEW in UE 5.5, completely post-cutoff
- **Status:** ⚠️ Experimental (UE 5.5-5.7)
- **Plugin:** `GameplayCameras` (built-in, enable in Plugins)
- **Detailed Docs:** [plugins/gameplay-camera-system.md](plugins/gameplay-camera-system.md)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-cameras-in-unreal-engine?application_version=5.7

---

### ✅ PCG (Procedural Content Generation)
- **Purpose:** Node-based procedural world generation (foliage, props, terrain details)
- **When to use:** Open worlds, procedural levels, large-scale environment population
- **Knowledge Gap:** Experimental in UE 5.0-5.6, production-ready in 5.7
- **Status:** Production-Ready (as of UE 5.7)
- **Plugin:** `PCG` (built-in, enable in Plugins)
- **Detailed Docs:** [plugins/pcg.md](plugins/pcg.md)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-in-unreal-engine?application_version=5.7

---

## Other Production-Ready Plugins (Brief Overview)

### 🟡 Mass Entity
- **Purpose:** High-performance ECS for large-scale AI/crowds (10,000+ entities)
- **When to use:** RTS, city simulators, massive crowds, large-scale AI
- **Status:** Production-Ready (UE 5.1+)
- **Plugin:** `MassEntity`, `MassGameplay`, `MassCrowd`
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/mass-entity-in-unreal-engine?application_version=5.7

---

### 🟡 Niagara Fluids
- **Purpose:** GPU fluid simulation (smoke, fire, liquids)
- **When to use:** Realistic fire/smoke effects, water simulation
- **Status:** Experimental → Production-Ready (UE 5.4+)
- **Plugin:** `NiagaraFluids` (built-in)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-fluids-in-unreal-engine?application_version=5.7

---

### 🟡 Water Plugin
- **Purpose:** Ocean, river, lake rendering with buoyancy
- **When to use:** Games with water bodies, boats, swimming
- **Status:** Production-Ready (UE 5.0+)
- **Plugin:** `Water` (built-in)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/water-system-in-unreal-engine?application_version=5.7

---

### 🟡 Landmass Plugin
- **Purpose:** Terrain sculpting and landscape editing
- **When to use:** Large-scale terrain modification, procedural landscapes
- **Status:** Production-Ready
- **Plugin:** `Landmass` (built-in)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/landmass-plugin-in-unreal-engine?application_version=5.7

---

### 🟡 Chaos Destruction
- **Purpose:** Real-time fracture and destruction
- **When to use:** Destructible environments (walls, buildings, objects)
- **Status:** Production-Ready (UE 5.0+)
- **Plugin:** `ChaosDestruction` (built-in)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/destruction-in-unreal-engine?application_version=5.7

---

### 🟡 Chaos Vehicle
- **Purpose:** Advanced vehicle physics (wheeled vehicles, suspension)
- **When to use:** Racing games, vehicle-heavy gameplay
- **Status:** Production-Ready (replaces PhysX Vehicles)
- **Plugin:** `ChaosVehicles` (built-in)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/chaos-vehicles-overview-in-unreal-engine?application_version=5.7

---

### 🟡 Geometry Scripting
- **Purpose:** Runtime procedural mesh generation and editing
- **When to use:** Dynamic mesh creation, procedural modeling
- **Status:** Production-Ready (UE 5.1+)
- **Plugin:** `GeometryScripting` (built-in)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/geometry-scripting-in-unreal-engine?application_version=5.7

---

### 🟡 Motion Design Tools
- **Purpose:** Motion graphics, procedural animation, keyframe animation
- **When to use:** UI animations, procedural motion, keyframed sequences
- **Status:** Experimental → Production-Ready (UE 5.4+)
- **Plugin:** `MotionDesign` (built-in)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-design-mode-in-unreal-engine?application_version=5.7

---

## Experimental Plugins (Use with Caution)

### ⚠️ AI Assistant (UE 5.7+)
- **Purpose:** In-editor AI guidance and help
- **Status:** Experimental
- **Plugin:** Enable in UE 5.7 settings
- **Official:** Announced in UE 5.7 release

---

### ⚠️ OpenXR (VR/AR)
- **Purpose:** Cross-platform VR/AR support
- **When to use:** VR/AR games
- **Status:** Production-Ready for VR, Experimental for AR
- **Plugin:** `OpenXR` (built-in)
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/openxr-in-unreal-engine?application_version=5.7

---

### ⚠️ Online Subsystem (EOS, Steam, etc.)
- **Purpose:** Platform-agnostic online services (matchmaking, friends, achievements)
- **When to use:** Multiplayer games with online features
- **Status:** Production-Ready
- **Plugin:** `OnlineSubsystem`, `OnlineSubsystemEOS`, `OnlineSubsystemSteam`
- **Official:** https://dev.epicgames.com/documentation/en-us/unreal-engine/online-subsystem-in-unreal-engine?application_version=5.7

---

## Deprecated Plugins (Avoid for New Projects)

### ❌ PhysX Vehicles
- **Deprecated:** Use Chaos Vehicles instead
- **Status:** Legacy, not recommended

---

### ❌ Old Replication Graph
- **Deprecated:** Replaced by Iris (UE 5.1+)
- **Status:** Use Iris for modern networking

---

## On-Demand WebSearch Strategy

For plugins NOT listed above, use the following approach when users ask:

1. **WebSearch** for latest documentation: `"Unreal Engine 5.7 [plugin name]"`
2. Verify if plugin is:
   - Post-cutoff (beyond May 2025 training data)
   - Experimental vs Production-Ready
   - Still supported in UE 5.7
3. Optionally cache findings in `plugins/[plugin-name].md` for future reference

---

## Quick Decision Guide

**I need abilities/skills/buffs** → **Gameplay Ability System (GAS)**
**I need cross-platform UI (console + PC)** → **CommonUI**
**I need dynamic cameras** → **Gameplay Camera System**
**I need procedural worlds** → **PCG**
**I need large crowds (1000s of AI)** → **Mass Entity**
**I need destructible environments** → **Chaos Destruction**
**I need vehicles** → **Chaos Vehicles**
**I need water/oceans** → **Water Plugin**
**I need VR/AR** → **OpenXR**

---

**Last Updated:** 2026-02-13
**Engine Version:** Unreal Engine 5.7
**LLM Knowledge Cutoff:** May 2025

---

## Third-party, not an Epic plugin

UnrealClaude (Natfii) is installed from source in this kit. It is not one of the Epic plugins listed above. Its own `.uplugin` declares EngineVersion 5.7.0. The project pin stays UE 5.8. Install notes: [../../UNREALCLAUDE.md](../../UNREALCLAUDE.md).

Geopogo OSM City Data Loader was checked and is not installed. The vendor documents UE 5.3 or 5.7 on Win64. Compatibility note: [../../GEOPOGO.md](../../GEOPOGO.md).

UnrealMCP was checked and is not installed. Its requirements say UE 5.7. The Python MCP package is refused. Note: [../../UNREALMCP.md](../../UNREALMCP.md).
