# GenreStrategy

genre_id: strategy

Strategy (RTS) genre of the CCGS AAA skeleton, a Game Feature plugin. Acceptance criteria: `.claude/docs/genres/genre-acceptance.json` of the CCGS kit (AC-C01..C14 and the STRATEGY criteria).

## What the plugin adds

- UGenreStrategyFeature: IMC (IA_CameraPan, IA_CameraZoom, IA_CameraRotate, IA_Select, IA_SelectBox, IA_Command, IA_Cancel) and HUD (resources, selected unit count, minimap placeholder)
- AGenreStrategyCameraPawn: RTS camera pawn (edge scroll, keyboard pan, zoom, rotate, map bounds), top-down perspective camera
- UGenreStrategySelection (world subsystem): click and box selection, resources
- AGenreStrategyUnit: AIController move-to on the NavMesh (direct steering without a NavMesh)
- UGenreStrategyResourceComponent: gather tick; grid placement validation
- Map /GenreStrategy/Maps/L_GenreStrategy_Test (NavMeshBoundsVolume)
- Tests: Genre.strategy.Smoke, Genre.strategy.Gather, Genre.strategy.Input

The GameFeatureData adds the feature component to the core player controller (GameFeatureAction_AddComponents); the component adds the genre input mapping context and the HUD stub widget. Nothing genre-specific lives in the core module.

## Paired effects

Events of this genre resolve through the core effects subsystem (DT_FxEvents + DT_FxSlots built from effects-events.yaml). Template defaults are own procedural content (wlasny_PP).

Licence: wlasny_PP. Provenance: `Provenance/fx_provenance.csv` of the project.
