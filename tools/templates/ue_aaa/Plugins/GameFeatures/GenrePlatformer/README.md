# GenrePlatformer

genre_id: platformer

Platformer genre of the CCGS AAA skeleton, a Game Feature plugin. Acceptance criteria: `.claude/docs/genres/genre-acceptance.json` of the CCGS kit (AC-C01..C14 and the PLATFORMER criteria).

## What the plugin adds

- UGenrePlatformerFeature: IMC (IA_Move, IA_Jump, IA_Dash, IA_Pause) and HUD (collectible count, lives)
- AGenrePlatformerCharacter: coyote time, jump buffer, variable jump height, air control, double jump; follow camera with a dead zone; 2.5D side mode in config (UGenrePlatformerSettings)
- UGenrePlatformerCheckpointComponent, AGenrePlatformerCheckpoint, AGenrePlatformerCollectible, AGenrePlatformerHazardVolume, AGenrePlatformerSpring
- Map /GenrePlatformer/Maps/L_GenrePlatformer_Test
- Tests: Genre.platformer.Smoke, Genre.platformer.Checkpoint, Genre.platformer.Input

The GameFeatureData adds the feature component to the core player controller (GameFeatureAction_AddComponents); the component adds the genre input mapping context and the HUD stub widget. Nothing genre-specific lives in the core module.

## Paired effects

Events of this genre resolve through the core effects subsystem (DT_FxEvents + DT_FxSlots built from effects-events.yaml). Template defaults are own procedural content (wlasny_PP).

Licence: wlasny_PP. Provenance: `Provenance/fx_provenance.csv` of the project.
