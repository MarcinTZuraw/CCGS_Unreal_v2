# Spec: UE C++ skills imported from quodsoler/unreal-engine-skills (MIT)

Upstream written for UE 5.8; project pins UE 5.7.4 and UE 5.8.4. License: `docs/third-party-licenses/LICENSE-quodsoler-unreal-engine-skills-MIT.txt`.

## Contract
- `user-invocable: false`; `allowed-tools: Read, Glob, Grep`.
- Frontmatter: `name`, `description`, `owners`, `source`, `license: MIT`, `copyright`, `upstream-name`, `engine-pin`.
- The section "CCGS: availability per engine pin" lists 5.8-only identifiers (on the 5.7 pin = `NOT ASSESSED`).
- Upstream content unchanged (attribution in the header); the skill does not add a mechanic, an asset, or lore.

## List in this entry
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

- `ue-cpp-actor-components`
- `ue-cpp-character-movement`
- `ue-cpp-gameplay-framework`
- `ue-cpp-level-streaming`
- `ue-cpp-ai-navigation`
- `ue-cpp-networking-replication`
- `ue-pcg-building-shape-grammar`
- `ue-world-interaction-pickups`

Added 2026-11-17: the six `ue-cpp-*` entries above from quodsoler (topics CCGS lacked or covered thinly) and two from UnrealXu/UnrealEngine5-Skills (MIT, commit `c21bb876a128a7c06e2782769bda524a3301aa99`, licence `docs/third-party-licenses/LICENSE-UnrealXu-UnrealEngine5-Skills-MIT.txt`): `ue-pcg-building-shape-grammar`, `ue-world-interaction-pickups`. Same contract; identifier presence checked in both installed trees.

Merged on 2026-11-16 into one canonical skill per topic (content kept in the canonical skill's `references/`): `ue-cpp-mover` -> `ue-mover`, `ue-cpp-physics-collision` -> `ue-physics-chaos`, `ue-cpp-procedural-generation` -> `ue-pcg-framework`.
