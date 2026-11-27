# Game Design Document: [Game title]

<!-- Template for a new UE game built from the AAA template (python tools/ue_run.py new --template aaa).
Common core first, then exactly ONE genre chapter: keep the chapter whose marker matches genre_id
(and a second one for a hybrid), delete the others when the document is written to design/gdd/.
Genre data: .claude/docs/genres/genres.json; acceptance for the technical template: .claude/docs/genres/genre-acceptance.json;
effects events: .claude/docs/genres/effects-events.yaml. Licence of this template: wlasny_PP. -->

**Status:** draft | in review | approved  **Owner:** game-designer  **Approved by:** creative-director

## 1. Identity

| Field | Value |
|---|---|
| Title | |
| genre_id | one of: fps, tpp_action, rpg, strategy, racing, platformer, survival_horror, action_adventure |
| Hybrid genres (optional) | further genre ids, in precedence order (see EFFECTS_PAIRING.md, Genre hybrids) |
| Elevator pitch | one sentence |
| Target platform | Windows 10/11 (Win64) |
| Engine pin | UE 5.7.4 or 5.8.4 (project.yaml engine.version) |
| Player count | single player / co-op / PvP |
| Rating target | |

## 2. Pillars

Three to five pillars, each with a design test ("if a feature does not serve X, cut it").

## 3. Core loop

Moment-to-moment, session and long-term loops. Start from the genre core loop in the catalogue and change it explicitly.

## 4. Systems index

| System | Genre catalogue row | GDD file (design/gdd/<system>.md) | Owner agent | Priority |
|---|---|---|---|---|

## 5. Controls and input

Input actions (names match the genre acceptance list), keyboard+mouse and gamepad, remapping, accessibility.

## 6. Camera

## 7. Progression and economy

Sources and sinks, curves, unlocks.

## 8. UI and HUD

Main menu, pause, loading screen (CommonUI), HUD values from the genre acceptance list.

## 9. Audio and visual feedback

Use the event ids from `.claude/docs/genres/effects-events.yaml`. For each genre event: what the VFX and the SFX must convey; surface variants; music states (music_state_explore, _combat, _tension, _victory, _defeat).

## 10. Art direction

Link the art bible (`/art-bible`).

## 11. Narrative

Built on the game's own canon file `design/narrative/canon.md`, created from `.claude/docs/templates/narrative-canon.md` (approved entries only, each with a source). Nothing in this GDD may add a name, faction, place or event that the canon does not hold; a missing fact is a gap (`python tools/team.py gap add`), not an invention.

| Item | Canon section | Status |
|---|---|---|
| Premise | Premise | |
| Main characters | Characters | |
| Factions | Factions | |
| Places | Places | |
| Timeline | Timeline | |
| Dialogue rules | Dialogue rules | |

## 12. Levels and world

## 13. Accessibility

Subtitles, remapping, colour-blind options, difficulty/assists, readability.

## 14. Technical frame

AAA template from `python tools/ue_run.py new --template aaa`; genre as a Game Feature plugin (proposed name from genres.json); acceptance per `.claude/docs/genres/genre-acceptance.json`; engine and bundled plugins present in both 5.7.4 and 5.8.4 only.

## 15. Scope and milestones

M0 prototype, M1 vertical slice, M2 alpha, M3 beta, M4 release candidate (Win64 package); genre deliverables from the catalogue.

## 16. Risks

Start from the genre risks in the catalogue.

## 17. Open questions

<!-- genre:fps -->
## Genre chapter: fps - First-person shooter

Design skill: `/genre-fps-shooter`.

- Weapon roster table: id, role, fire mode (hitscan/projectile), RPM, damage near/far, falloff range, magazine, reload time, recoil pattern
- Time-to-kill targets per weapon class and enemy type (formula and table)
- Movement: walk/sprint/crouch speeds, slide (yes/no), jump height
- ADS: FOV per weapon, sensitivity multiplier, transition time
- Enemy archetypes and encounter design (cover, flanking, spawn rules)
- Feedback: hit markers, damage direction, kill confirmation (events: shot, hit, reload, dry_fire, shell_casing, bullet_whiz)
- Multiplayer scope (none / co-op / PvP) and server-side hit validation

Acceptance for the technical template: `genre-acceptance.json` -> `genres.fps`.

<!-- genre:tpp_action -->
## Genre chapter: tpp_action - Third-person action

- Move set: light/heavy chains, launchers, finishers; input windows in ms
- Dodge and block/parry: invulnerability and parry windows, stamina costs
- Lock-on rules: acquisition range, switching, breaking
- Enemy archetypes: attack telegraphs, recovery windows, group attack tokens
- Game feel targets: hit stop ms, camera shake scale, rumble
- Feedback events: melee_swing, hit, dodge, block_parry, lock_on, death

Acceptance for the technical template: `genre-acceptance.json` -> `genres.tpp_action`.

<!-- genre:rpg -->
## Genre chapter: rpg - Role-playing game

Design skill: `/genre-rpg`.

- Attributes and derived stats (names match the GAS-ready attribute set)
- XP curve and level cap (curve table)
- Classes / builds / skill trees
- Items: categories, rarity, affixes, loot tables, vendor economy (sources and sinks)
- Quest structure: main / side, states, rewards, failure
- Dialogue: format, branching depth, string tables, localisation
- NPC schedules and factions (from the game canon)
- Save model: what persists, versioning
- Feedback events: level_up, pickup, item_equip, quest_update, ability_cast, ability_impact

Acceptance for the technical template: `genre-acceptance.json` -> `genres.rpg`.

<!-- genre:strategy -->
## Genre chapter: strategy - Strategy / RTS

- Factions and asymmetry
- Resources: types, gather rates, caps
- Units: cost, build time, stats, counters (rock-paper-scissors table)
- Buildings and tech tree (prerequisites table)
- Win/lose conditions and match length
- AI opponent levels and behaviours
- Camera and controls: pan/zoom limits, control groups, hotkeys
- Scale targets: max units on screen and frame budget
- Feedback events: unit_select, unit_order, build_place, build_complete, resource_gather, alert_under_attack

Acceptance for the technical template: `genre-acceptance.json` -> `genres.strategy`.

<!-- genre:racing -->
## Genre chapter: racing - Racing

- Vehicle classes and handling targets (top speed, acceleration, grip, drift)
- Tracks: length, surfaces, checkpoints, shortcuts
- Race modes: circuit, sprint, time trial; lap counts
- AI drivers: difficulty levels, catch-up rules (fair, documented)
- Progression: currency, upgrades, unlocks
- Controls: gamepad triggers, wheel support, assists
- Replays and ghosts
- Feedback events: vehicle_engine, vehicle_skid, vehicle_collision, vehicle_boost, countdown, lap_complete, checkpoint

Acceptance for the technical template: `genre-acceptance.json` -> `genres.racing`.

<!-- genre:platformer -->
## Genre chapter: platformer - Platformer

Design skill: `/genre-platformer`.

- Movement numbers: run speed, jump height (min/max), gravity up/down, coyote time ms, jump buffer ms, air control
- Abilities: double jump, dash, wall jump (unlock order)
- Camera mode: 2.5D side or 3D follow, dead zone
- Level structure: worlds, levels per world, length in minutes, checkpoints per level
- Collectibles and secrets, completion percentage
- Hazards and enemies
- Difficulty curve and assist options
- Feedback events: jump, double_jump, land, collectible, checkpoint, hazard_kill, spring_bounce

Acceptance for the technical template: `genre-acceptance.json` -> `genres.platformer`.

<!-- genre:survival_horror -->
## Genre chapter: survival_horror - Survival horror

Design skill: `/genre-survival-crafting`.

- Threat design: perception (sight/hearing ranges), search and chase behaviour, how the player loses it
- Resource scarcity targets: ammo, healing, light per area
- Inventory size and management rules
- Crafting recipes table
- Safe rooms and save rules
- Pacing chart: tension and release beats per area
- Lighting and audio direction for fear (readability and accessibility options)
- Content rating limits (gore off by default)
- Feedback events: horror_stinger, heartbeat, flashlight_toggle, threat_detect, craft, door_creak

Acceptance for the technical template: `genre-acceptance.json` -> `genres.survival_horror`.

<!-- genre:action_adventure -->
## Genre chapter: action_adventure - Action-adventure

- Traversal verbs and their level-kit rules (mantle height, climbable markup, gaps)
- Ability list and the gates each opens (no soft locks)
- Puzzle types and their teaching sequence
- Combat scope (lighter than tpp_action): enemies, abilities
- World structure: areas, streaming, backtracking
- Story beats and cutscenes (from the game canon)
- Feedback events: mantle, climb_grab, puzzle_solve, secret_found, door_open, ability_cast

Acceptance for the technical template: `genre-acceptance.json` -> `genres.action_adventure`.
