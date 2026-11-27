# GenreRpg

genre_id: rpg

RPG genre of the CCGS AAA skeleton, a Game Feature plugin. Acceptance criteria: `.claude/docs/genres/genre-acceptance.json` of the CCGS kit (AC-C01..C14 and the RPG criteria).

## What the plugin adds

- UGenreRpgFeature: IMC (IA_Move, IA_Look, IA_Interact, IA_Inventory, IA_QuestLog, IA_Pause) and HUD (health, XP bar, quest tracker)
- AGenreRpgCharacter: third-person character, spring-arm camera
- UGenreRpgStatsComponent (Health, Level, XP; GAS-ready attribute names; levels from DT_RpgLevels)
- UGenreRpgInventoryComponent (items from DT_RpgItems; add/remove/equip), UGenreRpgQuestComponent (NotStarted/Active/Completed)
- AGenreRpgNpc: interactable with a string-table line (GenreRpg.Npc)
- Save through the core save subsystem
- Map /GenreRpg/Maps/L_GenreRpg_Test
- Tests: Genre.rpg.Smoke, Genre.rpg.Inventory, Genre.rpg.Save, Genre.rpg.Input

The GameFeatureData adds the feature component to the core player controller (GameFeatureAction_AddComponents); the component adds the genre input mapping context and the HUD stub widget. Nothing genre-specific lives in the core module.

## Paired effects

Events of this genre resolve through the core effects subsystem (DT_FxEvents + DT_FxSlots built from effects-events.yaml). Template defaults are own procedural content (wlasny_PP).

Licence: wlasny_PP. Provenance: `Provenance/fx_provenance.csv` of the project.
