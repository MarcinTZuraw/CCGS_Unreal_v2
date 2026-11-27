# GenreActionAdventure

genre_id: action_adventure

Action-adventure genre of the CCGS AAA skeleton, a Game Feature plugin. Acceptance criteria: `.claude/docs/genres/genre-acceptance.json` of the CCGS kit (AC-C01..C14 and the ACTION_ADVENTURE criteria).

## What the plugin adds

- UGenreActionAdventureFeature: IMC (IA_Move, IA_Look, IA_Jump, IA_Interact, IA_Attack, IA_Traverse, IA_UseAbility) and HUD (health, interaction prompt)
- AGenreActionAdventureCharacter: ledge-trace mantle and climb, spring-arm camera with context offsets (traversal, combat), melee on the GAS-ready hooks
- AGenreActionAdventureGate (ability gating by gameplay tag), AGenreActionAdventureSwitch + AGenreActionAdventureDoor (puzzle element with state), AGenreActionAdventureShrine (grants the ability tag)
- Map /GenreActionAdventure/Maps/L_GenreActionAdventure_Test
- Tests: Genre.action_adventure.Smoke, Genre.action_adventure.Mantle, Genre.action_adventure.Puzzle, Genre.action_adventure.Input

The GameFeatureData adds the feature component to the core player controller (GameFeatureAction_AddComponents); the component adds the genre input mapping context and the HUD stub widget. Nothing genre-specific lives in the core module.

## Paired effects

Events of this genre resolve through the core effects subsystem (DT_FxEvents + DT_FxSlots built from effects-events.yaml). Template defaults are own procedural content (wlasny_PP).

Licence: wlasny_PP. Provenance: `Provenance/fx_provenance.csv` of the project.
