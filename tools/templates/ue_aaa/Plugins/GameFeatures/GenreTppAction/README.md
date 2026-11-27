# GenreTppAction

genre_id: tpp_action

Third-person action genre of the CCGS AAA skeleton, a Game Feature plugin. Acceptance criteria: `.claude/docs/genres/genre-acceptance.json` of the CCGS kit (AC-C01..C14 and the TPP_ACTION criteria).

## What the plugin adds

- UGenreTppActionFeature: IMC (IA_Move, IA_Look, IA_Jump, IA_Dodge, IA_LightAttack, IA_HeavyAttack, IA_Block, IA_LockOn) and HUD (health bar, stamina bar, lock-on marker)
- AGenreTppActionCharacter: orient rotation to movement, spring-arm camera with collision probe, lock-on keeps the target framed
- UGenreTppActionComboComponent: input window, overlap hit detection, stamina cost; dodge with an invulnerability window
- AGenreTppActionDummy: target with health
- Map /GenreTppAction/Maps/L_GenreTppAction_Test
- Tests: Genre.tpp_action.Smoke, Genre.tpp_action.Dodge, Genre.tpp_action.Input

The GameFeatureData adds the feature component to the core player controller (GameFeatureAction_AddComponents); the component adds the genre input mapping context and the HUD stub widget. Nothing genre-specific lives in the core module.

## Paired effects

Events of this genre resolve through the core effects subsystem (DT_FxEvents + DT_FxSlots built from effects-events.yaml). Template defaults are own procedural content (wlasny_PP).

Licence: wlasny_PP. Provenance: `Provenance/fx_provenance.csv` of the project.
