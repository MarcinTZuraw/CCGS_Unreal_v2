# GenreSurvivalHorror

genre_id: survival_horror

Survival horror genre of the CCGS AAA skeleton, a Game Feature plugin. Acceptance criteria: `.claude/docs/genres/genre-acceptance.json` of the CCGS kit (AC-C01..C14 and the SURVIVAL_HORROR criteria).

## What the plugin adds

- UGenreSurvivalHorrorFeature: IMC (IA_Move, IA_Look, IA_Interact, IA_Flashlight, IA_Inventory, IA_Crouch, IA_Run) and HUD (health state, flashlight battery)
- AGenreSurvivalHorrorCharacter: first person or over the shoulder (config), low sway, GAS stamina
- UGenreSurvivalHorrorInventory (slot limited, crafting from DT_HorrorRecipes), UGenreSurvivalHorrorFlashlight (battery drain)
- AGenreSurvivalHorrorThreat + controller: AIPerception sight + hearing; search, chase, lose
- AGenreSurvivalHorrorSaveRoom: saves through the core save subsystem
- Map /GenreSurvivalHorror/Maps/L_GenreSurvivalHorror_Test
- Tests: Genre.survival_horror.Smoke, Genre.survival_horror.Battery, Genre.survival_horror.Hearing, Genre.survival_horror.Input

The GameFeatureData adds the feature component to the core player controller (GameFeatureAction_AddComponents); the component adds the genre input mapping context and the HUD stub widget. Nothing genre-specific lives in the core module.

## Paired effects

Events of this genre resolve through the core effects subsystem (DT_FxEvents + DT_FxSlots built from effects-events.yaml). Template defaults are own procedural content (wlasny_PP).

Licence: wlasny_PP. Provenance: `Provenance/fx_provenance.csv` of the project.
