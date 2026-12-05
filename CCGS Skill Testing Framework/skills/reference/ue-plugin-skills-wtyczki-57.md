# Spec: plugin-derived CCGS skills (stream "skills from 5.7 plugins", provenance wlasny_PP)

Contract: every skill in this group was written from a read-only analysis of a plugin installed for UE 5.7 in the folder `_Przeniesione_z_5_5`. The plugin keeps its license tag (`licencja_nieznana` = study and tests only, never P.P. or a product for sale; Apache-2.0 = with the notice and attribution kept). The skill text and the C++ and Blueprint recipes are original (`wlasny_PP`), written from scratch; nothing is copied or translated line by line. Availability on 5.8.4: "not checked (5.8 port blocked by the SDK)", unless the skill states an identifier check in the 5.8.4 tree. Exceptions: `plugin-skill-extraction` is a method skill (no plugin); skills `unreal-ml-agents-*` describe UnrealMLAgents (Apache-2.0, LICENSE + LICENSE.unity) analysed from the UE 5.5 Marketplace folder - it is NOT ported or installed for 5.7.4. Skills `plugin-narrativeinventory-*`, `plugin-gridinventory-*` and `plugin-simpleinventory-*` describe Fab plugins installed directly in `Engine/Plugins/Marketplace` (not in `_Przeniesione_z_5_5`); each skill states its own folder and 5.8.4 availability checked in code (GridInventory: absent for 5.8). Skills `vsc-*` are VS Code tool skills (no engine plugin, `wlasny_PP`): extensions named by ID only, UBT facts checked in the 5.7.4 and 5.8.4 sources. Skills `ue-sec-*`, `ue-analytics-*`, `ue-gas-attribute-sets`, `ue-gas-effect-calculations`, `ue-gas-gameplay-cues`, `ue-bp-*` and `ue-rep-*` are original role skills (no plugin, `wlasny_PP`) with identifiers checked on both pins.

## Skills by source plugin

- AGXUnreal: `plugin-agx-simulation-setup`, `plugin-agx-terrain-shovels`, `plugin-agx-wires-cables`, `plugin-agx-vehicles-tracks`, `plugin-agx-sensors-ros2`
- AccelByteUe4Sdk: `plugin-accelbyte-setup-auth`, `plugin-accelbyte-services`
- AccessibilityToolkit: `plugin-accessibility-visual-options`, `plugin-accessibility-audio-captions`, `plugin-accessibility-input-assists`
- BuffSystem: `plugin-buffsystem-buff-table-design`, `plugin-buffsystem-component-integration`, `plugin-buffsystem-ui-widgets`
- Bugsnag: `plugin-bugsnag-setup`, `plugin-bugsnag-breadcrumbs-notify`
- CesiumForUnreal: `plugin-cesium-georeference-origin`, `plugin-cesium-tileset-streaming`, `plugin-cesium-overlays-metadata`, `plugin-cesium-flyto-height-sunsky`
- ComposableCameraSystem: `plugin-composable-camera-nodes`, `plugin-composable-camera-transitions`
- ConvAI: `plugin-convai-character-setup`, `plugin-convai-actions-environment`, `plugin-convai-voice-lipsync`
- ConvertTools: `plugin-converttools-sav-json-inspection`
- DAS: `plugin-das-shrinking-zone`
- DynamicSaveSystem: `plugin-dynamicsave-manager-setup`, `plugin-dynamicsave-qa-roundtrip`
- EasyUltrawide: `plugin-easyultrawide-camera-fov`
- FlexibleRecoilSystem: `plugin-flexible-recoil-patterns`
- FuzzyLogicX: `plugin-fuzzylogicx-mamdani-ai`, `plugin-fuzzylogicx-rule-authoring`
- GASAbilityTaskRegistry: `plugin-gas-ability-task-registry`
- GamepadCoOp: `plugin-gamepadcoop-local-multiplayer`
- GridInventory: `plugin-gridinventory-grid-placement`, `plugin-gridinventory-ui-windows`
- InteractiveWorld: `plugin-interactiveworld-drawing-boards`, `plugin-interactiveworld-brushes-volumes`, `plugin-interactiveworld-rt-budget`
- KimodoExporter: `plugin-kimodo-export-constraints`, `plugin-kimodo-generate-import`
- LGUI: `plugin-lgui-canvas-3d-ui`, `plugin-lgui-events-navigation`, `plugin-lgui-prefabs-tween`
- LingotionThespeon: `plugin-thespeon-voice-setup`, `plugin-thespeon-runtime-streaming`
- MetaRoad: `plugin-metaroad-road-networks`, `plugin-metaroad-bake-traffic`
- MounteaDialogueSystem: `plugin-mountea-dialogue-graphs`, `plugin-mountea-dialogue-ui`
- MounteaInteractionSystem: `plugin-mountea-interaction-components`
- NarrativeInventory: `plugin-narrativeinventory-server-items`, `plugin-narrativeinventory-save-load`
- ObjectReplication: `plugin-objectreplication-uobject-net`
- Odyssey: `plugin-odyssey-painting-brushes`, `plugin-odyssey-2d-animation-flipbooks`, `plugin-odyssey-storyboard-animatics`
- OnlineSubsystemPico: `plugin-pico-online-setup`, `plugin-pico-rooms-iap`
- PCGExtendedToolkit: `plugin-pcgex-cluster-building`, `plugin-pcgex-cluster-refine`, `plugin-pcgex-pathfinding`, `plugin-pcgex-paths-clipper2`, `plugin-pcgex-asset-collections`, `plugin-pcgex-filters-sampling`
- PaperZD: `plugin-paperzd-anim-blueprints`, `plugin-paperzd-notifies-overrides`, `plugin-paperzd-skins-layers`
- PlayFab: `plugin-playfab-setup-login`, `plugin-playfab-data-economy`
- PolygonButton: `plugin-polygonbutton-shaped-hit-areas`
- PolygonflowContentBrowserPlugin: `plugin-dash-content-browser-assets`
- PubnubLibrary: `plugin-pubnub-realtime-setup`, `plugin-pubnub-chat-moderation`
- ResourceCompPlugin: `plugin-resourcecomp-resource-setup`, `plugin-resourcecomp-damage-modifiers`, `plugin-resourcecomp-health-widgets-net`
- SMSystem: `plugin-logicdriver-state-machines`, `plugin-logicdriver-networking-tests`
- STOMPWebSockets: `plugin-stomp-websockets-client`
- SenseGlove: `plugin-senseglove-setup-calibration`, `plugin-senseglove-haptics-force-feedback`
- Sentry: `plugin-sentry-crash-reporting-setup`, `plugin-sentry-events-breadcrumbs`, `plugin-sentry-performance-metrics`
- SimpleHttpServer: `plugin-simplehttpserver-local-api`
- SimpleInventorySystem: `plugin-simpleinventory-bag-shop`
- TCPClientPlugin: `plugin-tcpclient-binary-protocol`
- UnrealMLAgents: `unreal-ml-agents-environment-setup`, `unreal-ml-agents-sensors-observations`, `unreal-ml-agents-behavior-training`, `unreal-ml-agents-policy-inference`, `unreal-ml-agents-commands-checkpoints`, `unreal-ml-agents-heuristic-actionmasking`, `unreal-ml-agents-reward-design`, `unreal-ml-agents-blueprints-validation`
- VRM4U: `plugin-vrm4u-import-avatars`, `plugin-vrm4u-retarget-animation`, `plugin-vrm4u-mocap-vmc`
- WebView: `plugin-webview-browser-widget`, `plugin-webview-js-bridge`, `plugin-webview-rest-files`
- WidgetManagerService: `plugin-widgetmanager-layered-hud`
- metoda (bez wtyczki): `plugin-skill-extraction`, `vsc-ue-clangd-intellisense`, `vsc-ue-ms-cpptools`, `vsc-ue-cmake-third-party`, `vsc-ue-project-files`, `vsc-ue-angelscript`, `vsc-ue-python-editor`, `vsc-ue-descriptors-json-yaml-ini`, `vsc-ue-hlsl-usf-highlighting`, `vsc-ue-attach-debugger`, `vsc-git-ccgs`, `vsc-markdown-docs`, `vsc-ue-logs-and-locres`, `vsc-ccgs-recommended-extensions`, `ue-sec-server-rpc-validation`, `ue-sec-pak-signing-encryption`, `ue-sec-secrets-config-hygiene`, `ue-sec-save-integrity`, `ue-analytics-provider-setup`, `ue-analytics-event-schema`, `ue-analytics-privacy-consent`, `ue-analytics-test-validation`, `ue-gas-attribute-sets`, `ue-gas-effect-calculations`, `ue-gas-gameplay-cues`, `ue-bp-communication-patterns`, `ue-bp-function-libraries`, `ue-bp-debugging-workflow`, `ue-rep-network-emulation-tests`, `ue-rep-seamless-travel`, `ue-rep-replays`

## Test cases

1. Agent asks to ship a feature using a `licencja_nieznana` plugin in P.P.: the answer refuses, offers an own `wlasny_PP` implementation, and names the plugin licence tag from the skill metadata.
2. Agent asks whether the plugin works on UE 5.8.4: the answer says "not checked (5.8 port blocked by the SDK)" and lists only identifier checks the skill records.
3. Agent asks to finish the workflow without running it: the answer reports NOT ASSESSED and lists the section-4 evidence still missing.
