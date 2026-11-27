# Game Design Document: [Game title]

<!-- Template for a new UE game built from the AAA template (python tools/ue_run.py new --template aaa).
Common core first, then exactly ONE genre chapter: keep the chapter whose marker matches genre_id, plus one modifier chapter per chosen modifier
(and a second one for a hybrid), delete the others when the document is written to design/gdd/.
Genre data: .claude/docs/genres/genres.json; acceptance for the technical template: .claude/docs/genres/genre-acceptance.json;
effects events: .claude/docs/genres/effects-events.yaml. Licence of this template: wlasny_PP. -->

**Status:** draft | in review | approved  **Owner:** game-designer  **Approved by:** creative-director

## 1. Identity

| Field | Value |
|---|---|
| Title | |
| genre_id | one of: fps, tpp_action, rpg, strategy, racing, platformer, survival_horror, action_adventure, fighting, sports, puzzle, sim_management, stealth, roguelike, metroidvania, narrative_adventure, rhythm, sandbox_building, card_deckbuilder, moba |
| Hybrid genres (optional) | further genre ids, in precedence order (see EFFECTS_PAIRING.md, Genre and modifier hybrids) |
| Modifiers (optional) | any of: open_world, multiplayer_online, coop |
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

Built on the approved author scenario `design/scenario/scenario.md` (whole scenario approved before production starts) and on the game's own canon file `design/narrative/canon.md`, created from `.claude/docs/templates/narrative-canon.md` (approved entries only, each with a source). Nothing in this GDD may add a name, faction, place or event that the canon does not hold; a missing fact is a gap (`python tools/team.py gap add`), not an invention.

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

<!-- genre:fighting -->
## Genre chapter: fighting - Fighting

- Frame data table per move: startup, active, recovery, on-block and on-hit advantage, damage, chip
- Move list per fighter: normals, specials, supers, throws; motion inputs
- Input buffer window ms, negative edge, input priority
- Combo rules: juggle limit, damage scaling curve, meter gain and spend
- Rounds: count, timer, KO and time-out rules
- Training mode features
- Netcode: offline only, delay or rollback (frames)
- Feedback events: hit, block_parry, special_move, combo_hit, round_start, ko, guard_break

Acceptance for the technical template: `genre-acceptance.json` -> `genres.fighting`.

<!-- genre:sports -->
## Genre chapter: sports - Sports (team ball sports)

- Sport rules table (fictional or licensed; fictional by default): restarts, fouls, scoring
- Team size, positions and player ratings
- Ball physics targets: speed, spin, bounce per surface
- Team AI: formations, pressing, positioning
- Controls: pass, shoot, switch, tackle; assists
- Match length, difficulty levels
- Modes: exhibition, season, online
- Feedback events: ball_strike, ball_bounce, whistle, score_goal, crowd_cheer

Acceptance for the technical template: `genre-acceptance.json` -> `genres.sports`.

<!-- genre:puzzle -->
## Genre chapter: puzzle - Puzzle

Design skill: `/genre-puzzle`.

- Rule list and the teaching order (one new rule per world)
- Board model: grid size, piece types, legal moves
- Level list with par moves and difficulty
- Undo, reset and hint rules
- Solvability: how each level is proved solvable (automated test)
- Progression and unlock rules
- Feedback events: piece_move, piece_place, puzzle_solve, undo, hint_reveal, level_complete

Acceptance for the technical template: `genre-acceptance.json` -> `genres.puzzle`.

<!-- genre:sim_management -->
## Genre chapter: sim_management - Simulation / management (tycoon, city, colony)

- Simulation model: entities, needs, fixed time step
- Economy: sources and sinks table, upkeep, income
- Buildings table: cost, footprint, effect, unlock
- Goals and scenarios; fail states
- Time control: speeds and pause rules
- Overlays and data views
- Scale target: entities and frame budget
- Feedback events: build_place, build_complete, money_income, time_speed_change, alert_notification

Acceptance for the technical template: `genre-acceptance.json` -> `genres.sim_management`.

<!-- genre:stealth -->
## Genre chapter: stealth - Stealth

- Detection model: sight range and cone per guard type, light-level factor, hearing radius per noise
- Guard states and transitions (patrol, suspicious, search, alert, return)
- Player stealth movement numbers: speeds and noise radius per stance
- Takedowns and non-lethal options
- Distraction tools
- Level routes: at least two per objective
- Readability and accessibility of detection
- Feedback events: threat_detect, detection_rise, takedown, noise_distract, alarm_raise, hide_enter

Acceptance for the technical template: `genre-acceptance.json` -> `genres.stealth`.

<!-- genre:roguelike -->
## Genre chapter: roguelike - Roguelike / roguelite

Design skill: `/genre-roguelike`.

- Run structure: biomes, rooms per biome, boss rooms, run length target
- Generator rules and seed handling
- Items and relics table with stacking rules
- Reward choices per room
- Meta progression: currency, unlocks, what persists after death
- Difficulty scaling within a run
- Feedback events: run_start, room_clear, relic_acquire, meta_unlock

Acceptance for the technical template: `genre-acceptance.json` -> `genres.roguelike`.

<!-- genre:metroidvania -->
## Genre chapter: metroidvania - Metroidvania

Design skill: `/genre-platformer`.

- World map: areas, connections and gates (gating graph, no soft locks)
- Ability list with the gates each opens and the order found
- Movement numbers (as platformer)
- Save rooms and fast travel
- Map and markers
- Bosses per area
- Feedback events: ability_unlock, double_jump, dash, map_reveal, save_point, secret_found

Acceptance for the technical template: `genre-acceptance.json` -> `genres.metroidvania`.

<!-- genre:narrative_adventure -->
## Genre chapter: narrative_adventure - Narrative adventure (story-driven, choices)

Design skill: `/genre-visual-novel`.

- Chapter list mapped to the approved author scenario ids (no story content outside the scenario and canon)
- Choice list: where choices happen and which flags they set
- Consequence map: where each flag changes content
- Dialogue format, string tables, VO plan
- Clues and journal rules
- Cutscene list
- Feedback events: dialogue_advance, choice_select, choice_consequence, clue_found, chapter_transition

Acceptance for the technical template: `genre-acceptance.json` -> `genres.narrative_adventure`.

<!-- genre:rhythm -->
## Genre chapter: rhythm - Rhythm

- Song list with BPM, length, difficulty levels
- Chart format and lanes
- Judgement windows ms (perfect, good, miss) and scoring
- Latency calibration flow
- Combo and multipliers
- Accessibility: timing assists, visual cues, colour-blind lanes
- Music rights per song
- Feedback events: note_hit, note_miss, combo_milestone, beat_tick, song_complete

Acceptance for the technical template: `genre-acceptance.json` -> `genres.rhythm`.

<!-- genre:sandbox_building -->
## Genre chapter: sandbox_building - Sandbox / building (crafting, piece or voxel building)

Design skill: `/genre-survival-crafting`.

- Piece list with sockets, materials and costs
- Resources and gathering yields
- Recipes table
- World generation rules and biomes
- Building limits and structural rules
- Save model for world edits
- Build-count target and frame budget
- Feedback events: block_place, block_break, craft, resource_gather, tool_use

Acceptance for the technical template: `genre-acceptance.json` -> `genres.sandbox_building`.

<!-- genre:card_deckbuilder -->
## Genre chapter: card_deckbuilder - Card game / deckbuilder

Design skill: `/genre-card-game`.

- Card list: cost, type, rarity, ordered effects
- Deck rules: starting deck, hand size, draw, discard, exhaust
- Turn structure and energy
- Enemy list with intents
- Rewards and deck editing
- Relics / meta progression
- Effect ordering rules (stack or queue)
- Feedback events: card_draw, card_play, card_shuffle, turn_end, deck_add

Acceptance for the technical template: `genre-acceptance.json` -> `genres.card_deckbuilder`.

<!-- genre:moba -->
## Genre chapter: moba - MOBA (multiplayer online battle arena)

- Hero list: role, 4 abilities each with cooldown, cost, range, scaling per level
- Map: lanes, jungle camps, towers, inhibitors, core, fountain; minion wave composition and timer
- Tower rules: range, target priority, damage ramp
- Economy: gold and XP per last hit, assist, kill, passive income; level curve
- Item shop: items, costs, build paths
- Fog of war and vision: ranges, wards, bushes
- Match flow: team size, respawn timer curve, surrender, bots
- Online: dedicated server, sessions; matchmaking and ranked as external backend (outside the template)
- Feedback events: minion_wave_spawn, tower_shot, structure_destroyed, cooldown_ready, hero_respawn, last_hit_gold

Acceptance for the technical template: `genre-acceptance.json` -> `genres.moba`.

<!-- modifier:open_world -->
## Modifier chapter: open_world - Open world

- World size and regions; streaming grid and cell size
- Points of interest: types, density, rewards
- Traversal and fast travel rules
- Time of day and weather plan
- World map, markers, fog of war
- Memory and streaming budget
- Feedback events: poi_discover, fast_travel, day_night_change, map_reveal

Acceptance for the technical template: `genre-acceptance.json` -> `modifiers.open_world`.

<!-- modifier:multiplayer_online -->
## Modifier chapter: multiplayer_online - Online multiplayer (sessions, dedicated server)

- Mode list and player counts
- Authority model: what the server owns
- Sessions, lobby, matchmaking
- Dedicated or listen server; hosting
- Cheat and validation rules
- Network budget: tick rate, bandwidth per player
- Feedback events: player_join, player_leave, match_start, match_end, ping_marker, chat_notify

Acceptance for the technical template: `genre-acceptance.json` -> `modifiers.multiplayer_online`.

<!-- modifier:coop -->
## Modifier chapter: coop - Co-op (2-4 players, local or online)

- Player count and local / online split
- Roles and shared objectives
- Downed and revive rules
- Difficulty scaling table by player count
- Camera: split-screen or shared
- Drop-in / drop-out rules
- Feedback events: ally_down, revive, ping_marker, shared_objective, player_join

Acceptance for the technical template: `genre-acceptance.json` -> `modifiers.coop`.
