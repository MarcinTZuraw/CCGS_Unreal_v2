# Spec: skille C++ UE zaimportowane z quodsoler/unreal-engine-skills (MIT)

Upstream pisany pod UE 5.8; piny projektu UE 5.7.4 i UE 5.8.4. Licencja: `docs/third-party-licenses/LICENSE-quodsoler-unreal-engine-skills-MIT.txt`.

## Kontrakt
- `user-invocable: false`; `allowed-tools: Read, Glob, Grep`.
- Frontmatter: `name`, `description`, `owners`, `source`, `license: MIT`, `copyright`, `upstream-name`, `engine-pin`.
- Sekcja "CCGS: availability per engine pin" wylicza identyfikatory tylko-5.8 (na pinie 5.7 = `NOT ASSESSED`).
- Treść upstream bez zmian (atrybucja w nagłówku); skill nie dodaje mechaniki, assetu ani lore.

## Lista w tym wpisie
- `ue-cpp-animation-system`
- `ue-cpp-gameplay-cameras`
- `ue-cpp-game-features`
- `ue-cpp-sequencer-cinematics`
- `ue-cpp-savegames`
- `ue-cpp-state-trees`
- `ue-cpp-async-threading`
- `ue-cpp-project-context`
- `ue-cpp-data-assets-tables`
- `ue-cpp-gameplay-tags-messaging`
- `ue-cpp-module-build-system`
- `ue-cpp-editor-tools`
- `ue-cpp-materials-rendering`

Merged on 2026-11-16 into one canonical skill per topic (content kept in the canonical skill's `references/`): `ue-cpp-mover` -> `ue-mover`, `ue-cpp-physics-collision` -> `ue-physics-chaos`, `ue-cpp-procedural-generation` -> `ue-pcg-framework`.
