# GenreRacing

genre_id: racing

Racing genre of the CCGS AAA skeleton, a Game Feature plugin. Acceptance criteria: `.claude/docs/genres/genre-acceptance.json` of the CCGS kit (AC-C01..C14 and the RACING criteria).

## What the plugin adds

- UGenreRacingFeature: IMC (IA_Throttle, IA_Brake, IA_Steer, IA_Handbrake, IA_ResetVehicle, IA_CameraToggle) and HUD (speed, lap x/y, current lap time)
- AGenreRacingVehicle: Chaos wheeled vehicle pawn with 4 wheels (ChaosVehiclesPlugin), own procedural mesh SK_GenreRacingCar (wlasny_PP), chase and bumper camera
- UGenreRacingRace (world subsystem): ordered checkpoints, laps, lap times, race state (countdown, racing, finished); AGenreRacingCheckpoint
- Map /GenreRacing/Maps/L_GenreRacing_Test
- Tests: Genre.racing.Smoke, Genre.racing.Vehicle, Genre.racing.Input

The GameFeatureData adds the feature component to the core player controller (GameFeatureAction_AddComponents); the component adds the genre input mapping context and the HUD stub widget. Nothing genre-specific lives in the core module.

## Paired effects

Events of this genre resolve through the core effects subsystem (DT_FxEvents + DT_FxSlots built from effects-events.yaml). Template defaults are own procedural content (wlasny_PP).

Licence: wlasny_PP. Provenance: `Provenance/fx_provenance.csv` of the project.
