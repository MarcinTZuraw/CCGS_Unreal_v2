# GenreFps

genre_id: fps

First-person shooter genre of the CCGS AAA skeleton, a Game Feature plugin. Acceptance criteria: `.claude/docs/genres/genre-acceptance.json` of the CCGS kit (AC-C01..C14 and the FPS criteria).

## What the plugin adds

- UGenreFpsFeature: IMC (IA_Move, IA_Look, IA_Jump, IA_Crouch, IA_Sprint, IA_Fire, IA_Aim, IA_Reload, IA_Interact; keyboard+mouse and gamepad) and HUD (crosshair, ammo magazine/reserve, hit marker)
- AGenreFpsCharacter: first-person camera at eye height, walk/sprint/crouch/jump, ADS FOV from a curve
- UGenreFpsWeaponComponent: hitscan line trace, fixed-clock fire rate (independent of frame time), magazine + reserve, reload
- AGenreFpsTargetDummy: target with health
- Map /GenreFps/Maps/L_GenreFps_Test, experience /GenreFps/Experiences/DA_Exp_fps, GameFeatureData /GenreFps/GenreFps
- Tests: Genre.fps.Smoke, Genre.fps.FireRate, Genre.fps.Input

The GameFeatureData adds the feature component to the core player controller (GameFeatureAction_AddComponents); the component adds the genre input mapping context and the HUD stub widget. Nothing genre-specific lives in the core module.

## Paired effects

Events of this genre resolve through the core effects subsystem (DT_FxEvents + DT_FxSlots built from effects-events.yaml). Template defaults are own procedural content (wlasny_PP).

Licence: wlasny_PP. Provenance: `Provenance/fx_provenance.csv` of the project.
