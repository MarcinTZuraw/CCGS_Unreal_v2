# Skille zaimportowane do CCGS_Unreal_v2
Źródło: gamedev-skills/awesome-gamedev-agent-skills **v2.0.0** (Apache-2.0), skille pisane upstream pod **UE 5.8**. Piny projektu: **UE 5.7.4** i **UE 5.8.4** (`docs/engine-reference/unreal/VERSION.md`); na 5.7.4 twierdzenie tylko-5.8 sprawdź w `ENGINE-COMPATIBILITY.md`.
| Skill CCGS | Upstream | Kategoria | Owners |
|---|---|---|---|
| `ue-behavior-trees` | `unreal-behavior-trees` | unreal | ai-programmer, ue-gas-specialist |
| `ue5-blueprint-specialist` → `references/blueprints-guide.md` (was `ue-blueprints`, merged 2026-11-16) | `unreal-blueprints` | unreal | ue-blueprint-specialist, gameplay-programmer |
| `ue5-cpp-programmer` → `references/cpp-gameplay-guide.md` (was `ue-cpp-gameplay`, merged 2026-11-16) | `unreal-cpp-gameplay` | unreal | unreal-specialist, gameplay-programmer, lead-programmer |
| `ue-enhanced-input` | `unreal-enhanced-input` | unreal | gameplay-programmer, ue-blueprint-specialist |
| `ue-niagara-vfx` (was `ue-niagara`; merged into the CCGS skill `ue-niagara-vfx` 2026-11-16) | `unreal-niagara` | unreal | technical-artist, performance-analyst, ue-umg-specialist |
| `ue-build-package` → `references/packaging-guide.md` (was `ue-packaging`, merged 2026-11-16) | `unreal-packaging` | unreal | devops-engineer, release-manager, unreal-specialist |
| `disc-ai-behavior-trees-utility-ai` | `ai-behavior-trees-utility-ai` | disciplines | ai-programmer |
| `disc-audio-design` | `audio-design` | disciplines | audio-director, sound-designer |
| `disc-camera-systems` | `camera-systems` | disciplines | gameplay-programmer, technical-artist |
| `disc-create-game-assets` | `create-game-assets` | disciplines | art-director, technical-artist |
| `disc-dialogue-systems` | `dialogue-systems` | disciplines | narrative-director, writer |
| `disc-game-ai` | `game-ai` | disciplines | ai-programmer, systems-designer |
| `disc-game-feel` | `game-feel` | disciplines | game-designer, gameplay-programmer |
| `disc-game-ui-ux` | `game-ui-ux` | disciplines | ux-designer, ui-programmer, ue-umg-specialist |
| `disc-input-systems` | `input-systems` | disciplines | gameplay-programmer, ux-designer |
| `disc-level-design` | `level-design` | disciplines | level-designer |
| `disc-performance-optimization` | `performance-optimization` | disciplines | performance-analyst, unreal-specialist |
| `disc-physics-tuning` | `physics-tuning` | disciplines | gameplay-programmer, engine-programmer |
| `disc-procedural-gen` | `procedural-gen` | disciplines | level-designer, systems-designer |
| `disc-save-systems` | `save-systems` | disciplines | gameplay-programmer, systems-designer |
| `disc-shader-programming` | `shader-programming` | disciplines | technical-artist, engine-programmer |
| `genre-card-game` | `card-game` | genres | systems-designer, game-designer |
| `genre-fps-shooter` | `fps-shooter` | genres | gameplay-programmer, game-designer |
| `genre-platformer` | `platformer` | genres | gameplay-programmer, game-designer |
| `genre-puzzle` | `puzzle` | genres | game-designer, systems-designer |
| `genre-roguelike` | `roguelike` | genres | systems-designer, game-designer |
| `genre-rpg` | `rpg` | genres | systems-designer, narrative-director, game-designer |
| `genre-survival-crafting` | `survival-crafting` | genres | systems-designer, game-designer |
| `genre-tower-defense` | `tower-defense` | genres | systems-designer, game-designer |
| `genre-visual-novel` | `visual-novel` | genres | narrative-director, writer, ue-umg-specialist |
| `wf-game-docs` | `game-docs` | workflows | producer, technical-director |
| `wf-game-jam` | `game-jam` | workflows | producer, prototyper |
| `wf-itch-publish` | `itch-publish` | workflows | release-manager |
| `wf-prototype-fast` | `prototype-fast` | workflows | prototyper, gameplay-programmer |
| `wf-steam-publish` | `steam-publish` | workflows | release-manager, devops-engineer |

## quodsoler/unreal-engine-skills (MIT, commit f3742d7, 2026-11-16)

Upstream targets UE 5.8; each skill lists the identifiers found only in the installed 5.8.4 tree (read-only check) so a 5.7 pin can skip them.

| Skill CCGS | Upstream | Owners | Identifiers checked | Only in 5.8.4 | Only in 5.7.4 |
|---|---|---|---|---|---|
| `ue-cpp-animation-system` | `ue-animation-system` | gameplay-programmer, technical-artist | 112 | `UUAFComponent`, `UUAFRigVMAsset` | `AMyCharacter` |
| `ue-mover` (merged from `ue-cpp-mover`; `references/quodsoler-ue-mover.md`) | `ue-mover` | gameplay-programmer, network-programmer | 191 | `FFloorCheckSettings`, `FLayeredMove_AnimRootMotion_SimDriven`, `FLinearVelocityMoveData`, `FMoverEventContext`, `FMoverGameplayTagChangeEventData`, `FMoverSimContext`, `FMoverTime`, `IMovementInterface`, `ULinearVelocityMoveLogic`, `UMassMoverInputComponent`, `USimpleFlyingMode` | - |
| `ue-cpp-gameplay-cameras` | `ue-gameplay-cameras` | gameplay-programmer | 309 | `FCameraActionEvaluator`, `FCameraActionInstanceID`, `FCameraActionService`, `FCameraBuildContext`, `UCameraAction`, `UEasingBlendCameraNode`, `UFirstPersonCameraNode` | `AMyCharacter` |
| `ue-cpp-game-features` | `ue-game-features` | engine-programmer, gameplay-programmer | 91 | `FPluginString`, `UE_GAME_FEATURE_PLUGIN_DETAILS_USE_UTF8_STRING`, `UIrisFilterGameFeatureAction` | - |
| `ue-cpp-sequencer-cinematics` | `ue-sequencer-cinematics` | gameplay-programmer, technical-artist | 128 | - | - |
| `ue-cpp-savegames` | `ue-serialization-savegames` | gameplay-programmer, engine-programmer | 90 | - | - |
| `ue-cpp-state-trees` | `ue-state-trees` | ai-programmer, gameplay-programmer | 180 | `EComparisonOperator`, `UE_STATETREE_ZEROED_TRIVIALLY_COPIED_NO_DESTRUCTOR_INSTANCEDATA` | - |
| `ue-cpp-async-threading` | `ue-async-threading` | engine-programmer, performance-analyst | 139 | - | - |
| `ue-cpp-project-context` | `ue-project-context` | unreal-specialist, lead-programmer | 21 | - | `AMyCharacter` |
| `ue-cpp-data-assets-tables` | `ue-data-assets-tables` | gameplay-programmer, tools-programmer | 77 | `UE_ENABLE_STREAMABLE_JIT_ASYNC_LOADING` | `AMyCharacter` |
| `ue-cpp-gameplay-tags-messaging` | `ue-gameplay-tags-messaging` | gameplay-programmer | 103 | - | `UGameplayMessageSubsystem` |
| `ue-cpp-module-build-system` | `ue-module-build-system` | engine-programmer, devops-engineer | 153 | `UEBuildModule`, `UE_ENABLE_INCLUDE_ORDER_DEPRECATED_IN_5_8` | - |
| `ue-cpp-editor-tools` | `ue-editor-tools` | tools-programmer | 169 | - | - |
| `ue-physics-chaos` (merged from `ue-cpp-physics-collision`; `references/quodsoler-ue-physics-collision.md`) | `ue-physics-collision` | gameplay-programmer, engine-programmer | 114 | `AMyPickup`, `ECC_GameTraceChannel50`, `FSceneQueryCommonParams`, `ICollisionQueryFilterCallback` | `AMyCharacter` |
| `ue-cpp-materials-rendering` | `ue-materials-rendering` | technical-artist, engine-programmer | 97 | `FSubstrateTranslatorDataInterface` | - |
| `ue-pcg-framework` (merged from `ue-cpp-procedural-generation`; `references/quodsoler-ue-procedural-generation.md`) | `ue-procedural-generation` | tools-programmer, world-builder | 259 | `FPCGCreateAccessorWithAttributeCreationParams`, `UPCGAlignPointsSettings`, `UPCGDownloadFromGPUSettings`, `UPCGMeshSelectorPrimitiveData` | - |

| `ue-cpp-actor-components` | `ue-actor-component-architecture` | gameplay-programmer, engine-programmer, unreal-specialist | 163 | - | - |
| `ue-cpp-character-movement` | `ue-character-movement` | gameplay-programmer, network-programmer, ai-programmer | 121 | `FMovementBaseInterfaceData`, `GetMovementBaseDataFromHitResult`, `GetMovementBaseDataFromPhysicsOwner`, `IsMovementBaseDataValid` | - |
| `ue-cpp-gameplay-framework` | `ue-gameplay-framework` | gameplay-programmer, network-programmer, lead-programmer | 126 | `FDebugCameraManager`, `FMovementBaseInterfaceData`, `FTouchId` | - |
| `ue-cpp-level-streaming` | `ue-world-level-streaming` | engine-programmer, level-designer, world-builder | 122 | `AWorldPartitionHLODSourceCellPlaceholder`, `UHLODRebuildPolicy`, `UHLODRebuildPolicyData` | - |
| `ue-cpp-ai-navigation` | `ue-ai-navigation` | ai-programmer, gameplay-programmer, level-designer | 272 | `EEnvQueryPointSpacingMethod` | - |
| `ue-cpp-networking-replication` | `ue-networking-replication` | network-programmer, gameplay-programmer, ue-replication-specialist | 110 | `AMyPickup`, `FDetachContext` | - |

Rows above from `ue-cpp-actor-components` on: added 2026-11-17 (identifier check against both installed trees, Marketplace/ThirdParty excluded). Not adopted (CCGS already covers the topic): `ue-blueprint-cpp-interop` (ue-bp-cpp-boundary), `ue-cpp-foundations` (ue-core-types-and-containers, ue-cpp-conventions), `ue-input-system` (ue-enhanced-input), `ue-gameplay-abilities` (ue-gas-setup, ue-gas-ability-tasks), `ue-mass-entity` (ue-mass-*), `ue-audio-system` (ue-audio-*, ue-metasounds), `ue-niagara-effects` (ue-niagara-vfx), `ue-testing-debugging` (ue-automation-tests, ue-debugging-techniques), `ue-ui-umg-slate` (ue-umg-commonui, ue-ui-*).

## UnrealXu/UnrealEngine5-Skills (MIT, commit c21bb87, 2026-11-17)

Upstream targets UE 5.6-5.8. Body and `references/` copied unchanged; CCGS frontmatter, availability section and contract block added.

| Skill CCGS | Upstream | Owners | Identifiers checked | Only in 5.8.4 | Only in 5.7.4 |
|---|---|---|---|---|---|
| `ue-pcg-building-shape-grammar` | `ue5-pcg-building` | world-builder, tools-programmer, level-designer | 23 | - | - |
| `ue-world-interaction-pickups` | `ue5-world-interaction` | gameplay-programmer, level-designer, network-programmer | 7 | - | - |

Not adopted: `ue5-architecture`, `ue5-auto-assistant`, `ue5-module-router` (CCGS routing: `tools/skill_index.py` and agent skill-routing blocks), `ue5-blueprint-workflow`, `ue5-cpp-gameplay`, `ue5-debug-validation`, `ue5-performance-packaging`, `ue5-save-load-replication`, `ue5-ui-umg-slate` (covered by existing CCGS skills).

## Written for CCGS from Epic docs (2026-11-16)

36 knowledge skills for UE 5.7/5.8 features: see `docs/engine-reference/unreal/UE57-58-FEATURE-COVERAGE.md`.
