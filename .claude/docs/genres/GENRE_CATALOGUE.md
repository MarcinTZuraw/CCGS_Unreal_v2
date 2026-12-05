# Genre catalogue (AAA template, UE 5.7.4 / 5.8.4)

Licence: `wlasny_PP`. Source of truth: `.claude/docs/genres/genres.json` (this page is its readable form). Acceptance criteria for the technical template: `.claude/docs/genres/genre-acceptance.json`. Effects events: `.claude/docs/genres/effects-events.yaml` and `EFFECTS_PAIRING.md`. GDD chapters: `.claude/docs/templates/game-design-document-genre.md`.

New game: `python tools/ue_run.py new --template aaa --name <Game> --dir <SCRATCH>/<folder>` (technical template, owned by devops-engineer / tools-programmer). The design path asks for the genre (and optional modifiers) in `/start` and `/brainstorm`, writes `genre_id` and `modifiers` into `design/gdd/game-concept.md`, uses the matching GDD chapters and seeds the backlog in `/create-epics` from `starter_backlog`.

Every catalogue entry has `kind`: **genre** (exactly one primary genre per game, plugin `Genre<Pascal>`, README line `genre_id: <id>`, tests `Genre.<id>.*`) or **modifier** (any number, combined with any genre, plugin `Mod<Pascal>`, README line `modifier_id: <id>`, tests `Mod.<id>.*`).

| id | kind | Name | Design skill | Game Feature plugin (proposal) |
|---|---|---|---|---|
| `fps` | genre | FPS (first-person shooter) | `genre-fps-shooter` | `GenreFps` |
| `tpp_action` | genre | TPP action (third-person) | none (use the system skills) | `GenreTppAction` |
| `rpg` | genre | RPG | `genre-rpg` | `GenreRpg` |
| `strategy` | genre | Strategy (RTS) | none (use the system skills) | `GenreStrategy` |
| `racing` | genre | Racing | none (use the system skills) | `GenreRacing` |
| `platformer` | genre | Platformer | `genre-platformer` | `GenrePlatformer` |
| `survival_horror` | genre | Survival / horror | `genre-survival-crafting` | `GenreSurvivalHorror` |
| `action_adventure` | genre | Action-adventure | none (use the system skills) | `GenreActionAdventure` |
| `fighting` | genre | Fighting | none (use the system skills) | `GenreFighting` |
| `sports` | genre | Sports | none (use the system skills) | `GenreSports` |
| `puzzle` | genre | Puzzle | `genre-puzzle` | `GenrePuzzle` |
| `sim_management` | genre | Simulation / management | none (use the system skills) | `GenreSimManagement` |
| `stealth` | genre | Stealth | none (use the system skills) | `GenreStealth` |
| `roguelike` | genre | Roguelike / roguelite | `genre-roguelike` | `GenreRoguelike` |
| `metroidvania` | genre | Metroidvania | `genre-platformer` | `GenreMetroidvania` |
| `narrative_adventure` | genre | Narrative adventure | `genre-visual-novel` | `GenreNarrativeAdventure` |
| `rhythm` | genre | Rhythm | none (use the system skills) | `GenreRhythm` |
| `sandbox_building` | genre | Sandbox / building | `genre-survival-crafting` | `GenreSandboxBuilding` |
| `card_deckbuilder` | genre | Card game / deckbuilder | `genre-card-game` | `GenreCardDeckbuilder` |
| `moba` | genre | MOBA (battle arena) | none (use the system skills) | `GenreMoba` |
| `open_world` | modifier | Open world | none (use the system skills) | `ModOpenWorld` |
| `multiplayer_online` | modifier | Multiplayer online | none (use the system skills) | `ModMultiplayerOnline` |
| `coop` | modifier | Co-op | none (use the system skills) | `ModCoop` |

Common skills for every entry: `ue-game-bootstrap`, `ue-cpp-game-features`, `ue-cpp-gameplay-framework`, `ue-gameplay-core`, `ue-enhanced-input`, `ue-umg-commonui`, `ue-cpp-savegames`, `ue-automation-tests`, `ue-headless-tests`, `ue-build-package`, `ue-vfx-audio-loop`.

Milestones (same ids for every entry, mapped to the studio milestones in `.claude/docs/scenario/scenario-pipeline.yaml`): M0 Prototype (grey box) (pre_production) - core loop playable in a grey-box test map, one of each core element, no final assets; M1 Vertical slice (vertical_slice) - one area at target quality: final-quality assets for the slice, VFX/SFX pairs for every base event, HUD, save/load; M2 Alpha (feature complete) (alpha) - all systems in, placeholder content allowed, automation tests per system, perf budget measured; M3 Beta (content complete) (beta) - all content in, balancing, accessibility pass, localisation gather, bug burn-down; M4 Release candidate (Win64 package) (release_candidate) - Shipping package Win64 on the pinned engine, packaged launch clean, release checklist signed.

## fps - FPS (first-person shooter)

**Kind:** genre. **Plugin:** `GenreFps`, README line `genre_id: fps`, tests `Genre.fps.*`.

**Core loop:** move -> spot -> aim -> shoot -> take cover / reload -> reward (ammo, score, progress) -> next encounter

| System | UE features | CCGS skills |
|---|---|---|
| First-person character and movement | Character + CharacterMovement, Enhanced Input | `ue-cpp-character-movement`, `ue-enhanced-input`, `ue-character-locomotion` |
| First-person camera and ADS | camera on the pawn, FOV curves | `ue-cpp-gameplay-cameras`, `disc-camera-systems` |
| Weapons: hitscan/projectile, fire rate, recoil, ammo | line traces, projectile actors, GAS abilities | `genre-fps-shooter`, `ue-gas-setup`, `ue-gas-ability-tasks` |
| Damage and health | GAS attribute sets and effects | `ue-gas-attribute-sets`, `ue-gas-effect-calculations` |
| Enemy AI: perception, cover, flanking | AIPerception, StateTree / Behavior Trees, NavMesh | `ue-cpp-state-trees`, `ue-behavior-trees`, `ue-cpp-ai-navigation`, `ue-npc-sector-ai` |
| HUD: crosshair, ammo, hit markers | CommonUI / UMG | `ue-umg-commonui`, `ue-ui-accessibility-hud` |
| Impact VFX and weapon audio | Niagara, MetaSounds, concurrency | `ue-niagara-vfx`, `ue-metasounds`, `ue-audio-concurrency-voices` |
| Multiplayer (optional) | replication, server-side hit validation | `ue-cpp-networking-replication`, `ue-sec-server-rpc-validation` |

**Typical assets:** first-person arms rig with idle/fire/reload/equip animations; 3-5 weapon meshes with muzzle and shell sockets; muzzle flash, tracer, shell casing and per-surface impact VFX; per-surface decals; fire / reload / dry-fire / tail SFX per weapon; 1-2 enemy characters with hit reactions; modular arena kit with cover pieces; crosshair and HUD icon set.

**Owners:**

- core loop, TTK, encounter pacing: `game-designer`
- weapon stats and balance tables: `systems-designer`
- weapons, movement, camera code: `gameplay-programmer`
- abilities and damage (GAS): `ue-gas-specialist`
- enemy AI: `ai-programmer`
- arenas and encounters: `level-designer`
- weapon/character art and VFX: `art-director`, `technical-artist`
- weapon and impact audio: `sound-designer`, `audio-director`
- HUD: `ue-umg-specialist`, `ux-designer`
- multiplayer: `ue-replication-specialist`, `network-programmer`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-combat`, `/team-level`, `/team-audio`, `/team-ui`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): one hitscan weapon, one target dummy, grey-box arena
- M1 Vertical slice: 3 weapons, 1 enemy type with AI, final arena slice, all fps events paired
- M2 Alpha (feature complete): full arsenal and enemy roster, optional multiplayer stub
- M3 Beta (content complete): all levels, TTK balance pass
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** gun feel (fire rate, recoil, feedback) not convincing; TTK imbalance between weapons; netcode and latency if multiplayer; frame rate in heavy combat (VFX/decals).

**Starter backlog** (seeded by `/create-epics`):

- [M0] Player movement and camera: First-person character with walk/sprint/crouch/jump (`gameplay-programmer`); ADS camera with FOV curve (`gameplay-programmer`)
- [M0] Weapon core: Hitscan weapon component with fixed-clock fire rate (`gameplay-programmer`); Ammo, magazine and reload (`gameplay-programmer`); Weapon stat table (damage, falloff, RPM) (`systems-designer`)
- [M0] Damage and health: Health attribute set and damage effect (GAS-ready) (`ue-gas-specialist`); Target dummy for tests (`gameplay-programmer`)
- [M1] Enemy AI: Enemy with perception and chase/shoot StateTree (`ai-programmer`)
- [M1] HUD: Crosshair, ammo counter, hit marker (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair shot/hit/reload VFX+SFX per effects-events.yaml (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `heal`, `weather_rain`, `weather_wind`, `weather_thunder`, `reload`, `dry_fire`, `shell_casing`, `bullet_whiz`, `item_equip`, `flashlight_toggle`, `threat_detect`, `door_open`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.fps`.

## tpp_action - TPP action (third-person)

**Kind:** genre. **Plugin:** `GenreTppAction`, README line `genre_id: tpp_action`, tests `Genre.tpp_action.*`.

**Core loop:** explore -> encounter -> fight (combo, dodge, block) -> reward -> upgrade -> harder encounter

| System | UE features | CCGS skills |
|---|---|---|
| Third-person locomotion | Character, Motion Matching, Motion Warping, IK Rig retarget chains | `ue-character-locomotion`, `ue-motion-matching`, `ue-motion-warping`, `ue-ik-rig-setup` |
| Third-person camera and lock-on | spring arm, camera modifiers, targeting | `ue-cpp-gameplay-cameras`, `disc-camera-systems`, `ue-aiinp-targeting` |
| Melee combo, dodge, block/parry | GAS abilities, ability tasks, anim montages, Contextual Animation scenes | `ue-gas-setup`, `ue-gas-ability-tasks`, `ue-cpp-animation-system`, `ue-motion-contextual-anim` |
| Hit reactions and ragdoll | Chaos ragdoll, physical animation | `ue-chaos-ragdoll`, `ue-gas-gameplay-cues` |
| Enemy AI archetypes | StateTree / Behavior Trees, NavMesh | `ue-cpp-state-trees`, `ue-behavior-trees`, `ue-cpp-ai-navigation` |
| Game feel: hit stop, camera shake | time dilation, camera shakes | `disc-game-feel` |
| HUD: health, stamina, lock-on marker | CommonUI / UMG | `ue-umg-commonui` |
| Combat VFX and audio | Niagara, MetaSounds | `ue-niagara-vfx`, `ue-metasounds` |

**Typical assets:** hero character with locomotion, attack chains, dodge, block, hit and death animations; 2-3 melee weapons; 2-3 enemy archetypes; combat arena kit; slash trails, hit sparks, blood-free impact VFX variants; whoosh / impact / parry / dodge SFX.

**Owners:**

- combat design and feel: `game-designer`
- combo and stamina tuning: `systems-designer`
- locomotion and combat code: `gameplay-programmer`
- abilities (GAS): `ue-gas-specialist`
- enemy AI: `ai-programmer`
- arenas: `level-designer`
- animation and VFX: `technical-artist`, `art-director`
- combat audio: `sound-designer`
- HUD: `ue-umg-specialist`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-combat`, `/team-level`, `/team-audio`, `/team-ui`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): hero with 3-hit combo and dodge vs a dummy
- M1 Vertical slice: lock-on, 2 enemy archetypes, final arena slice
- M2 Alpha (feature complete): full move set and roster
- M3 Beta (content complete): all encounters, combat balance pass
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** animation volume and cost; camera collision in tight spaces; combat readability with many enemies; lock-on target switching feel.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Locomotion and camera: Third-person character with orient-to-movement (`gameplay-programmer`); Spring-arm camera with collision (`gameplay-programmer`)
- [M0] Melee combat: Combo component with input window (`gameplay-programmer`); Dodge with invulnerability window (`gameplay-programmer`); Stamina attribute (GAS-ready) (`ue-gas-specialist`)
- [M0] Lock-on: Target selection and switching (`gameplay-programmer`)
- [M1] Enemies: Melee enemy StateTree (`ai-programmer`)
- [M1] HUD: Health/stamina bars and lock-on marker (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair melee_swing/hit/dodge VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `heal`, `weather_rain`, `weather_wind`, `weather_thunder`, `melee_swing`, `dodge`, `block_parry`, `lock_on`, `ability_cast`, `ability_impact`, `threat_detect`, `mantle`, `combo_hit`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.tpp_action`.

## rpg - RPG

**Kind:** genre. **Plugin:** `GenreRpg`, README line `genre_id: rpg`, tests `Genre.rpg.*`.

**Core loop:** take quest -> explore -> fight / talk -> loot -> gain XP -> level up / equip -> next quest (story advances)

| System | UE features | CCGS skills |
|---|---|---|
| Stats, levels and XP curve | GAS attribute sets, curve tables | `genre-rpg`, `ue-gas-attribute-sets`, `ue-cpp-data-assets-tables` |
| Inventory and equipment | data assets, data tables | `ue-cpp-data-assets-tables`, `ue-designops-loot-datatables` |
| Quests and dialogue | StateTree, gameplay tags, string tables | `disc-dialogue-systems`, `ue-cpp-state-trees`, `ue-cpp-gameplay-tags-messaging` |
| NPCs with schedules | Smart Objects, StateTree | `ue-smart-objects`, `ue-npc-sector-ai` |
| Abilities and combat | GAS | `ue-gas-setup`, `ue-gas-effect-calculations` |
| Save/load of character and world state | SaveGame, save integrity | `ue-cpp-savegames`, `disc-save-systems`, `ue-sec-save-integrity` |
| Open world streaming | World Partition, data layers | `ue-world-partition`, `ue-world-wp-streaming`, `ue-world-data-layers` |
| Menus: inventory, character, quest log | CommonUI, MVVM | `ue-umg-commonui`, `ue-ui-mvvm` |
| Localisation | string tables, gather | `ue-ui-string-tables`, `ue-ui-localization-gather` |
| Economy | sources and sinks | `ue-designops-source-sink` |

**Typical assets:** player character with equipment slots; NPC set; item icons and item meshes; ability VFX set; level-up / quest / loot SFX and VFX; world biome kits; dialogue UI and portraits (own work); music states explore/combat/tension.

**Owners:**

- progression and quest design: `game-designer`
- stats, loot and economy: `systems-designer`, `economy-designer`
- story and dialogue: `narrative-director`, `writer`
- world and lore within the game canon: `world-builder`
- systems code: `gameplay-programmer`
- abilities (GAS): `ue-gas-specialist`
- NPC AI: `ai-programmer`
- menus: `ue-umg-specialist`, `ux-designer`
- localisation: `localization-lead`
- art and VFX: `art-director`, `technical-artist`
- audio and music: `audio-director`, `sound-designer`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-narrative`, `/team-combat`, `/team-level`, `/team-ui`, `/team-audio`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): stats + XP + one quest + inventory in a grey-box town
- M1 Vertical slice: one region slice with dialogue, loot, save/load
- M2 Alpha (feature complete): all systems, main quest skeleton
- M3 Beta (content complete): all quests and content, balance and localisation gather
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** content scope (quests, dialogue, items); save compatibility across versions; progression balance; narrative branching cost; canon drift without design/narrative/canon.md.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Character progression: Stats component with Health/Level/XP (GAS-ready) (`ue-gas-specialist`); XP curve data table and level-up (`systems-designer`)
- [M0] Inventory: Inventory component with data-table items (`gameplay-programmer`); Equip/unequip with stat modifiers (`gameplay-programmer`)
- [M0] Quests and dialogue: Quest component with NotStarted/Active/Completed (`gameplay-programmer`); Dialogue stub from a string table (`writer`)
- [M1] Save/load: Character and quest state round-trip via the save subsystem (`gameplay-programmer`)
- [M1] Menus: Inventory and quest log screens (CommonUI) (`ue-umg-specialist`)
- [M1] Narrative canon: Create design/narrative/canon.md from the template (`narrative-director`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `heal`, `weather_rain`, `weather_wind`, `weather_thunder`, `melee_swing`, `block_parry`, `ability_cast`, `ability_impact`, `level_up`, `quest_update`, `item_equip`, `craft`, `door_creak`, `puzzle_solve`, `secret_found`, `door_open`, `swim_splash`, `dialogue_advance`, `choice_select`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.rpg`.

## strategy - Strategy (RTS)

**Kind:** genre. **Plugin:** `GenreStrategy`, README line `genre_id: strategy`, tests `Genre.strategy.*`.

**Core loop:** gather resources -> build -> produce units -> scout -> command / fight -> expand -> win condition

| System | UE features | CCGS skills |
|---|---|---|
| RTS camera pawn: pan, zoom, rotate, bounds | custom pawn, Enhanced Input | `ue-cpp-gameplay-cameras`, `ue-enhanced-input`, `disc-camera-systems` |
| Selection and commands (click, box, groups) | input, HUD hit testing | `disc-input-systems`, `ue-enhanced-input` |
| Units, pathfinding and crowds | NavMesh, Mass AI for large counts | `ue-cpp-ai-navigation`, `ue-mass-ai`, `ue-mass-spawning`, `ue-mass-representation-lod` |
| Resources and economy | data tables, sources and sinks | `ue-designops-source-sink`, `ue-cpp-data-assets-tables` |
| Building placement and tech tree | grid validation, data assets | `ue-cpp-data-assets-tables`, `ue-cpp-gameplay-tags-messaging` |
| AI opponent | utility AI / StateTree | `disc-game-ai`, `disc-ai-behavior-trees-utility-ai`, `ue-cpp-state-trees` |
| Fog of war and minimap | render targets, materials | `ue-cpp-materials-rendering` |
| Dense UI | CommonUI, invalidation | `ue-umg-commonui`, `ue-ui-widget-invalidation` |
| Performance at scale | Mass budgets | `ue-mass-perf-budgets`, `ue-frame-budget-gates` |

**Typical assets:** RTS camera rig; 3-5 unit types per faction with simple animation sets; building kit with construction stages; resource nodes; selection decals and command markers; unit acknowledgement SFX (own recordings or generated); alert and UI SFX; terrain biome materials.

**Owners:**

- economy, units and win conditions: `game-designer`, `systems-designer`, `economy-designer`
- camera, selection, commands code: `gameplay-programmer`
- unit AI and opponent AI: `ai-programmer`
- scale performance: `engine-programmer`, `performance-analyst`
- maps: `level-designer`
- UI: `ue-umg-specialist`, `ux-designer`
- art and VFX: `art-director`, `technical-artist`
- audio: `sound-designer`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-level`, `/team-ui`, `/team-audio`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): camera, box selection, move command on NavMesh, one resource
- M1 Vertical slice: one faction, building + production, AI opponent v1, final slice map
- M2 Alpha (feature complete): all factions and tech tree
- M3 Beta (content complete): all maps, balance pass
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** unit count vs frame rate; pathfinding congestion; AI opponent quality; UI density and readability; determinism if lockstep multiplayer.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Camera and input: RTS camera pawn with pan/zoom/rotate and bounds (`gameplay-programmer`)
- [M0] Selection and commands: Click and box selection (`gameplay-programmer`); Move/attack command to selected units (`gameplay-programmer`)
- [M0] Units: Unit actor with AIController move-to on NavMesh (`ai-programmer`)
- [M1] Economy and building: Resource component and gather loop (`gameplay-programmer`); Grid placement validation (`gameplay-programmer`); Resource/unit cost table (`economy-designer`)
- [M1] UI: Resource bar and selection panel (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair unit_select/unit_order/build_place VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `weather_rain`, `weather_wind`, `unit_select`, `unit_order`, `build_place`, `build_complete`, `resource_gather`, `alert_under_attack`, `door_open`, `money_income`, `turn_end`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.strategy`.

## racing - Racing

**Kind:** genre. **Plugin:** `GenreRacing`, README line `genre_id: racing`, tests `Genre.racing.*`.

**Core loop:** pick vehicle -> race (checkpoints, laps) -> place -> earn -> upgrade / unlock -> next event

| System | UE features | CCGS skills |
|---|---|---|
| Vehicle physics and handling | Chaos Vehicles (ChaosVehiclesPlugin, bundled in 5.7 and 5.8) | `ue-chaos-vehicles`, `disc-physics-tuning` |
| Input: gamepad triggers, wheel | Enhanced Input, input devices | `ue-enhanced-input`, `ue-aiinp-input-devices` |
| Chase and bumper cameras | camera rigs | `ue-cpp-gameplay-cameras`, `disc-camera-systems` |
| Tracks and splines | landscape splines, PCG splines | `ue-world-landscape-splines`, `ue-pcg-landscape-splines` |
| Checkpoints, laps, timing, race state | gameplay framework (GameState) | `ue-cpp-gameplay-framework` |
| AI drivers | spline following, StateTree | `disc-game-ai`, `ue-cpp-state-trees` |
| Ghosts and replays | replay system | `ue-rep-replays` |
| Engine audio and modulation | MetaSounds, Audio Modulation | `ue-metasounds`, `ue-audio-modulation` |
| Speed VFX | Niagara | `ue-niagara-vfx` |

**Typical assets:** 2-4 vehicles with wheel bones and damage-free collision; one closed-loop track with landmarks; tyre smoke, sparks, dust per surface VFX; engine loop layers (idle, low, mid, high), skid, collision SFX; HUD speedometer and lap widgets.

**Owners:**

- race design and progression: `game-designer`
- handling tuning: `systems-designer`, `gameplay-programmer`
- vehicle and race code: `gameplay-programmer`
- AI drivers: `ai-programmer`
- tracks: `level-designer`
- vehicles and VFX: `art-director`, `technical-artist`
- engine audio: `sound-designer`, `audio-director`
- HUD: `ue-umg-specialist`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-level`, `/team-audio`, `/team-ui`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): one Chaos vehicle on a grey-box loop with checkpoints and lap timer
- M1 Vertical slice: final slice track, AI drivers, engine audio layers
- M2 Alpha (feature complete): all vehicles and events, replays
- M3 Beta (content complete): all tracks, handling balance
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** handling feel; streaming at high speed; AI rubber-banding fairness; engine audio quality.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Vehicle: Chaos wheeled vehicle pawn with 4 wheels (`gameplay-programmer`); Throttle/brake/steer/handbrake input incl. gamepad (`gameplay-programmer`)
- [M0] Race rules: Ordered checkpoint and lap subsystem (`gameplay-programmer`); Race state: countdown, racing, finished (`gameplay-programmer`)
- [M0] Cameras: Chase and bumper camera toggle (`gameplay-programmer`)
- [M1] AI drivers: Spline-following AI driver (`ai-programmer`)
- [M1] HUD: Speed, lap x/y, lap time (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair vehicle_engine/skid/collision VFX+SFX per surface (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `weather_rain`, `weather_wind`, `vehicle_engine`, `vehicle_skid`, `vehicle_collision`, `vehicle_boost`, `countdown`, `lap_complete`, `checkpoint`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.racing`.

## platformer - Platformer

**Kind:** genre. **Plugin:** `GenrePlatformer`, README line `genre_id: platformer`, tests `Genre.platformer.*`.

**Core loop:** run -> jump -> overcome obstacle -> collect -> reach checkpoint -> finish level -> next level

| System | UE features | CCGS skills |
|---|---|---|
| Tuned movement: coyote time, jump buffer, variable jump | CharacterMovement or Mover | `genre-platformer`, `ue-cpp-character-movement`, `ue-mover` |
| Camera: 2.5D side or 3D follow with dead zone | camera rigs | `ue-cpp-gameplay-cameras`, `disc-camera-systems` |
| Input buffering and game feel | Enhanced Input | `ue-enhanced-input`, `disc-game-feel` |
| Collectibles, hazards, checkpoints | pickups, kill volumes | `ue-world-interaction-pickups` |
| Level kits and reuse | level instances, packed level actors | `disc-level-design`, `ue-world-level-instances`, `ue-world-packed-level-actors` |
| Progress save | SaveGame | `ue-cpp-savegames` |
| HUD | CommonUI / UMG | `ue-umg-commonui` |

**Typical assets:** hero with run/jump/double-jump/land/death animations; modular platform kit; collectible and checkpoint props; hazards (spikes, pits, moving platforms); jump/land/collect/checkpoint VFX and SFX; HUD counters.

**Owners:**

- movement feel and level design: `game-designer`, `level-designer`
- movement code: `gameplay-programmer`
- kits and VFX: `art-director`, `technical-artist`
- audio: `sound-designer`
- HUD: `ue-umg-specialist`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-level`, `/team-audio`, `/team-ui`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): tuned jump with coyote time and buffer in a grey-box course
- M1 Vertical slice: one final-quality level with collectibles and checkpoints
- M2 Alpha (feature complete): all mechanics (dash, moving platforms)
- M3 Beta (content complete): all levels, difficulty curve
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** jump feel; 3D depth perception and camera; level count and pacing.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Movement: Coyote time, jump buffer, variable jump height (`gameplay-programmer`); Movement tuning table (`game-designer`)
- [M0] Camera: Follow camera with dead zone, 2.5D option (`gameplay-programmer`)
- [M0] Level elements: Collectible, hazard kill volume, checkpoint respawn (`gameplay-programmer`)
- [M1] HUD: Collectible counter and lives (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair jump/land/collectible/checkpoint VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `weather_wind`, `double_jump`, `collectible`, `checkpoint`, `spring_bounce`, `hazard_kill`, `mantle`, `secret_found`, `level_complete`, `dash`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.platformer`.

## survival_horror - Survival / horror

**Kind:** genre. **Plugin:** `GenreSurvivalHorror`, README line `genre_id: survival_horror`, tests `Genre.survival_horror.*`.

**Core loop:** explore -> scavenge -> manage scarce resources (craft, ammo, light) -> avoid or fight the threat -> reach a safe room (save) -> progress

| System | UE features | CCGS skills |
|---|---|---|
| Scarce inventory and crafting | data tables, recipes | `genre-survival-crafting`, `ue-cpp-data-assets-tables` |
| Threat AI: perception, search, chase, lose | AIPerception, StateTree / Behavior Trees | `ue-cpp-ai-navigation`, `ue-cpp-state-trees`, `ue-behavior-trees` |
| Lighting and atmosphere | Lumen, MegaLights, volumetrics, exposure | `ue-lumen-gi`, `ue-megalights`, `ue-volumetrics`, `ue-render-exposure` |
| Tension audio | MetaSounds, spatial submixes, gameplay volumes | `ue-metasounds`, `ue-audio-submix-spatial`, `ue-audio-gameplay-volumes` |
| Interaction and pickups | interaction component | `ue-world-interaction-pickups` |
| Safe rooms and saving | SaveGame | `ue-cpp-savegames` |
| Scripted scares | Sequencer, gameplay cutscenes | `ue-cine-gameplay-cutscenes` |
| Health and status | GAS attribute sets | `ue-gas-attribute-sets` |
| Accessibility in the dark | HUD and visual options | `ue-ui-accessibility-hud` |

**Typical assets:** player character (first person or over-the-shoulder); threat creature with search/chase animations; interior kit with doors and safe room; flashlight and light props; stingers, heartbeat, ambience beds, door creaks; dust, breath, light flicker VFX; item and crafting icons.

**Owners:**

- tension pacing and resource scarcity: `game-designer`, `systems-designer`
- threat AI: `ai-programmer`
- systems code: `gameplay-programmer`
- lighting and atmosphere: `technical-artist`, `art-director`
- tension audio: `audio-director`, `sound-designer`
- story within the game canon: `narrative-director`, `writer`
- accessibility: `accessibility-specialist`
- HUD: `ue-umg-specialist`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-level`, `/team-audio`, `/team-narrative`, `/team-ui`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): dark grey-box level, flashlight with battery, one threat that hears and chases
- M1 Vertical slice: final-quality slice with safe room, crafting and scares
- M2 Alpha (feature complete): full item and threat set
- M3 Beta (content complete): all areas, pacing and accessibility pass
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** pacing (too scary vs too calm); AI predictability; readability and accessibility in dark scenes; lighting cost.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Survival core: Slot-limited inventory (`gameplay-programmer`); Crafting recipe table (combine two items) (`systems-designer`); Flashlight with battery drain (`gameplay-programmer`)
- [M0] Threat: Threat AI with sight and hearing, search and chase (`ai-programmer`)
- [M0] Safe room: Save point via the save subsystem (`gameplay-programmer`)
- [M1] Atmosphere: Lighting and fog setup for the test map (`technical-artist`)
- [M1] Feedback pairs: Pair horror_stinger/heartbeat/flashlight_toggle VFX+SFX (`sound-designer`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `heal`, `weather_rain`, `weather_wind`, `weather_thunder`, `reload`, `dry_fire`, `melee_swing`, `quest_update`, `item_equip`, `build_place`, `horror_stinger`, `heartbeat`, `flashlight_toggle`, `threat_detect`, `craft`, `door_creak`, `puzzle_solve`, `swim_splash`, `hide_enter`, `clue_found`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.survival_horror`.

## action_adventure - Action-adventure

**Kind:** genre. **Plugin:** `GenreActionAdventure`, README line `genre_id: action_adventure`, tests `Genre.action_adventure.*`.

**Core loop:** explore -> traverse (climb, mantle) -> solve puzzle -> fight -> unlock ability -> reach a new area (ability-gated)

| System | UE features | CCGS skills |
|---|---|---|
| Traversal: mantle, climb, ledge | traces, Motion Warping | `ue-character-locomotion`, `ue-motion-warping`, `ue-cpp-character-movement` |
| Combat (lighter than tpp_action) | GAS abilities | `ue-gas-setup`, `ue-gas-ability-tasks` |
| Puzzles and interactables | interaction, Smart Objects | `ue-world-interaction-pickups`, `ue-smart-objects` |
| Ability gating | gameplay tags | `ue-cpp-gameplay-tags-messaging` |
| World streaming | World Partition, data layers | `ue-world-partition`, `ue-world-wp-streaming`, `ue-world-data-layers` |
| Camera with context offsets | camera rigs | `ue-cpp-gameplay-cameras` |
| Story beats and cutscenes | Sequencer | `ue-cine-gameplay-cutscenes`, `ue-cpp-sequencer-cinematics`, `disc-dialogue-systems` |
| Save | SaveGame | `ue-cpp-savegames` |
| HUD and prompts | CommonUI | `ue-umg-commonui` |

**Typical assets:** hero with traversal and combat animations; climbable/mantle kit with clear affordances; puzzle props (switches, doors, plates); ability VFX; secret / puzzle-solve / door SFX and VFX; biome kits.

**Owners:**

- exploration, puzzles, gating: `game-designer`, `level-designer`
- traversal and systems code: `gameplay-programmer`
- abilities (GAS): `ue-gas-specialist`
- story within the game canon: `narrative-director`, `writer`, `world-builder`
- AI: `ai-programmer`
- art and VFX: `art-director`, `technical-artist`
- audio: `sound-designer`
- HUD: `ue-umg-specialist`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-level`, `/team-combat`, `/team-narrative`, `/team-audio`, `/team-ui`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): mantle + one puzzle door + ability-gated gate in grey box
- M1 Vertical slice: one final-quality area with traversal, puzzle, fight, cutscene
- M2 Alpha (feature complete): all abilities and puzzle types
- M3 Beta (content complete): all areas, pacing
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** world scope; traversal animation cost and edge cases; puzzle clarity; ability-gating soft locks.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Traversal: Mantle via ledge trace (`gameplay-programmer`); Climb affordance rules for level kit (`level-designer`)
- [M0] Ability gating: Ability tags open gates (`gameplay-programmer`)
- [M0] Puzzles: Switch/door interactable with state (`gameplay-programmer`)
- [M1] Combat: Basic melee ability reusing GAS-ready hooks (`ue-gas-specialist`)
- [M1] Story: Create design/narrative/canon.md from the template (`narrative-director`)
- [M1] Feedback pairs: Pair mantle/puzzle_solve/secret_found VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `heal`, `weather_rain`, `weather_wind`, `weather_thunder`, `melee_swing`, `dodge`, `block_parry`, `lock_on`, `ability_cast`, `ability_impact`, `level_up`, `quest_update`, `double_jump`, `checkpoint`, `threat_detect`, `door_creak`, `mantle`, `climb_grab`, `puzzle_solve`, `secret_found`, `door_open`, `swim_splash`, `ability_unlock`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.action_adventure`.

## fighting - Fighting

**Kind:** genre. **Plugin:** `GenreFighting`, README line `genre_id: fighting`, tests `Genre.fighting.*`.

**Core loop:** pick fighter -> read the opponent -> footsies / pressure -> combo on hit -> win the round -> best of three -> rematch / unlock

| System | UE features | CCGS skills |
|---|---|---|
| Fighter state machine with frame data (startup / active / recovery) | fixed-tick simulation, anim montages, gameplay tags | `ue-cpp-gameplay-tags-messaging`, `ue-cpp-animation-system`, `ue-cpp-state-trees` |
| Hitboxes / hurtboxes, hit, block and throw resolution | per-frame collision shapes on actor components, Contextual Animation scenes | `ue-cpp-actor-components`, `ue-physics-chaos`, `ue-motion-contextual-anim` |
| Input buffer, motion inputs, negative edge | Enhanced Input with a buffer | `ue-enhanced-input`, `disc-input-systems`, `ue-aiinp-input-devices` |
| Combos, juggle, damage scaling, meter | GAS attributes and effects | `ue-gas-attribute-sets`, `ue-gas-effect-calculations` |
| Versus camera and stage bounds | 2.5D camera framing both fighters | `ue-cpp-gameplay-cameras`, `disc-camera-systems` |
| CPU opponent | StateTree / utility AI | `ue-cpp-state-trees`, `disc-ai-behavior-trees-utility-ai` |
| Game feel: hit stop, shake, rumble | time dilation, camera shakes | `disc-game-feel` |
| Online versus with rollback (optional) | network prediction, replication | `ue-nianet-network-prediction`, `ue-cpp-networking-replication` |

**Typical assets:** 2+ fighter rigs with normals, specials, throws, hit and block reactions; one versus stage with bounds; hit sparks by strength and block sparks; KO effect; impact SFX by strength, whoosh per attack weight; HUD: health bars, meter, round timer, combo counter.

**Owners:**

- move sets and round rules: `game-designer`
- frame data and balance: `systems-designer`
- fighter code and input buffer: `gameplay-programmer`
- meter and damage (GAS): `ue-gas-specialist`
- CPU opponent: `ai-programmer`
- rollback netcode: `network-programmer`, `ue-replication-specialist`
- fighter animation and VFX: `technical-artist`, `art-director`
- impact audio: `sound-designer`, `audio-director`
- HUD: `ue-umg-specialist`, `ux-designer`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-combat`, `/team-ui`, `/team-audio`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): two grey-box fighters, 3 normals and 1 special each, round flow
- M1 Vertical slice: 2 fighters and 1 stage at target quality, all fighting events paired
- M2 Alpha (feature complete): full roster, CPU levels, training mode, online stub
- M3 Beta (content complete): frame-data balance pass, all stages
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** input latency and frame consistency; balance across the roster; rollback netcode cost; animation volume per fighter.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Fighter core: Fixed-tick fighter state machine driven by a frame data table (`gameplay-programmer`); Input buffer with motion inputs (`gameplay-programmer`)
- [M0] Hit resolution: Hitbox/hurtbox per frame with hit, block and throw resolution (`gameplay-programmer`); Damage scaling and meter attributes (`ue-gas-specialist`)
- [M0] Round flow: Round timer, best of three, KO (`gameplay-programmer`)
- [M1] HUD: Health bars, meter, timer, combo counter (`ue-umg-specialist`)
- [M1] CPU opponent: CPU with block and punish StateTree (`ai-programmer`)
- [M1] Feedback pairs: Pair hit/block/special/ko VFX+SFX per effects-events.yaml (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `block_parry`, `special_move`, `combo_hit`, `round_start`, `ko`, `guard_break`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.fighting`.

## sports - Sports

**Kind:** genre. **Plugin:** `GenreSports`, README line `genre_id: sports`, tests `Genre.sports.*`.

**Core loop:** possess -> pass / move -> create a chance -> shoot / score -> restart -> match result -> season progression

| System | UE features | CCGS skills |
|---|---|---|
| Player control and switching | Character movement, Enhanced Input | `ue-cpp-character-movement`, `ue-enhanced-input` |
| Ball physics and possession | Chaos physics, tuned contact | `ue-physics-chaos`, `disc-physics-tuning` |
| Team AI positioning and pressing | StateTree, NavMesh | `ue-cpp-state-trees`, `disc-game-ai`, `ue-cpp-ai-navigation` |
| Rules and match state | GameMode / GameState, gameplay tags | `ue-cpp-gameplay-framework`, `ue-cpp-gameplay-tags-messaging` |
| Broadcast camera | camera rigs following the ball | `ue-cpp-gameplay-cameras`, `ue-cine-camera-rigs` |
| Athlete animation | Motion Matching, IK Rig retarget chains | `ue-motion-matching`, `ue-character-locomotion`, `ue-ik-rig-setup` |
| Crowd and stadium audio | crowds, MetaSounds, audio volumes | `ue-metahuman-crowds`, `ue-metasounds`, `ue-audio-gameplay-volumes` |
| Scoreboard HUD | CommonUI / UMG | `ue-umg-commonui` |

**Typical assets:** athlete rigs with locomotion and ball-contact animations (motion matching database); ball; pitch / court and stadium kit; crowd with LODs; fictional team kits and colours; goal / net; kick, bounce, whistle and crowd SFX; scoreboard HUD.

**Owners:**

- rules and match flow: `game-designer`
- player ratings and balance: `systems-designer`
- player and ball code: `gameplay-programmer`
- team AI: `ai-programmer`
- athlete animation: `technical-artist`
- stadium: `level-designer`, `art-director`
- crowd and audio: `sound-designer`, `audio-director`
- broadcast HUD: `ue-umg-specialist`, `ux-designer`
- online matches: `network-programmer`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-combat`, `/team-level`, `/team-audio`, `/team-ui`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): 1v1 grey-box pitch, ball physics, scoring
- M1 Vertical slice: 5v5 with team AI, stadium slice at target quality, sports events paired
- M2 Alpha (feature complete): full teams, rules (fouls, restarts), season mode stub
- M3 Beta (content complete): ratings balance, all stadiums
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** ball physics vs animation sync; team AI positioning; animation volume; real names and likeness rights (use fictional teams by default).

**Starter backlog** (seeded by `/create-epics`):

- [M0] Player control: Athlete Character with sprint and player switching (`gameplay-programmer`); Ball possession and dribble (`gameplay-programmer`)
- [M0] Ball: Ball physics with kick power and spin (`gameplay-programmer`)
- [M0] Match rules: Match state: kick-off, goal, half-time, full-time (`gameplay-programmer`); Rules table (`game-designer`)
- [M1] Team AI: Positioning and pressing StateTree (`ai-programmer`)
- [M1] HUD: Scoreboard and match clock (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair ball_strike/score_goal/whistle VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `weather_rain`, `weather_wind`, `ball_strike`, `ball_bounce`, `whistle`, `score_goal`, `crowd_cheer`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.sports`.

## puzzle - Puzzle

**Kind:** genre. **Plugin:** `GenrePuzzle`, README line `genre_id: puzzle`, tests `Genre.puzzle.*`.

**Core loop:** observe the puzzle -> form a hypothesis -> manipulate pieces -> feedback -> solve -> next puzzle with one new rule

| System | UE features | CCGS skills |
|---|---|---|
| Board / grid state with undo | data assets, actor components | `ue-cpp-data-assets-tables`, `ue-cpp-actor-components` |
| Piece interaction | Enhanced Input, pointer and gamepad | `ue-enhanced-input`, `disc-input-systems` |
| Level data and authoring tools | data assets, editor utility widgets | `ue-cpp-data-assets-tables`, `ue-riged-editor-utility-widget` |
| Hints | hint steps per level | `genre-puzzle` |
| Solvability checks | automation tests per level | `ue-automation-tests` |
| Progress and save | SaveGame | `ue-cpp-savegames` |
| UI | CommonUI / UMG | `ue-umg-commonui` |
| Feedback VFX and audio | Niagara, MetaSounds | `ue-niagara-vfx`, `ue-metasounds` |

**Typical assets:** piece set; board / tiles; 2-3 background themes; solve celebration VFX; move, place, undo SFX; menu and level-select UI.

**Owners:**

- puzzle rules and level order: `game-designer`
- level authoring: `level-designer`
- board code: `gameplay-programmer`
- level editor tools: `tools-programmer`
- UI: `ue-umg-specialist`, `ux-designer`
- art: `art-director`
- audio: `sound-designer`
- solver tests: `qa-lead`

**Teams:** `/team-level`, `/team-ui`, `/team-audio`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): one rule, 5 grey-box levels with undo
- M1 Vertical slice: 3 rules, 20 levels at target look, puzzle events paired
- M2 Alpha (feature complete): all rules, level editor, hints
- M3 Beta (content complete): all levels, difficulty curve from playtests
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** difficulty spikes; unsolvable levels; content volume; rules not taught clearly.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Board: Grid board model with move validation (`gameplay-programmer`); Undo/redo stack (`gameplay-programmer`)
- [M0] Levels: Level data asset format and loader (`gameplay-programmer`); First 5 levels (`level-designer`)
- [M0] Solver: Automated solvability test per level (`qa-lead`)
- [M1] Hints: Hint step data and UI (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair piece_move/piece_place/puzzle_solve VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `collectible`, `puzzle_solve`, `piece_move`, `piece_place`, `undo`, `hint_reveal`, `level_complete`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.puzzle`.

## sim_management - Simulation / management

**Kind:** genre. **Plugin:** `GenreSimManagement`, README line `genre_id: sim_management`, tests `Genre.sim_management.*`.

**Core loop:** plan -> build / place -> simulate (agents, economy) -> read the metrics -> adjust -> expand

| System | UE features | CCGS skills |
|---|---|---|
| Placement and buildings | GameMode, data tables | `ue-cpp-gameplay-framework`, `ue-cpp-data-assets-tables` |
| Simulated agents with needs | Mass, Smart Objects | `ue-mass-ai`, `ue-mass-fragments-processors`, `ue-smart-objects` |
| Economy: sources and sinks | design ops tables | `ue-designops-source-sink`, `ue-designops-currency` |
| Time control and fixed-step simulation | subsystems | `ue-subsystems` |
| Overlays and data UI | MVVM, CommonUI | `ue-ui-mvvm`, `ue-umg-commonui` |
| Management camera | top-down camera pawn | `ue-cpp-gameplay-cameras` |
| Large-state save | SaveGame, async | `ue-cpp-savegames`, `ue-cpp-async-threading` |
| Scale and frame budget | Mass budgets | `ue-mass-perf-budgets` |

**Typical assets:** modular building set with construction stages; agent characters with crowd LODs; terrain and biome; UI icons and data overlays; build, income and alert SFX; ambient city / colony bed.

**Owners:**

- economy: `economy-designer`
- simulation rules: `systems-designer`
- scenarios and goals: `game-designer`
- agents: `ai-programmer`
- buildings and time code: `gameplay-programmer`
- UI and overlays: `ue-umg-specialist`, `ux-designer`
- scale and frame budget: `performance-analyst`
- art: `art-director`
- audio: `sound-designer`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-level`, `/team-ui`, `/team-audio`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): place 3 building types, one resource loop, time speeds
- M1 Vertical slice: agents with needs, art slice at target quality, simulation events paired
- M2 Alpha (feature complete): all buildings, overlays, scenarios
- M3 Beta (content complete): economy balance, scale target reached
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** runaway economy; simulation cost at scale; UI overload; save size.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Placement: Grid placement with validation and cost (`gameplay-programmer`); Building data table (`economy-designer`)
- [M0] Simulation: Time controller with pause, 1x, 2x, 3x (`gameplay-programmer`); Agents with needs using Mass and Smart Objects (`ai-programmer`)
- [M0] Economy: Income/upkeep tick and budget (`economy-designer`)
- [M1] UI: Budget panel and overlays (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair build_place/build_complete/money_income VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `weather_rain`, `weather_wind`, `build_place`, `build_complete`, `resource_gather`, `alert_under_attack`, `money_income`, `time_speed_change`, `alert_notification`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.sim_management`.

## stealth - Stealth

**Kind:** genre. **Plugin:** `GenreStealth`, README line `genre_id: stealth`, tests `Genre.stealth.*`.

**Core loop:** observe patrols -> plan a route -> move unseen / distract -> reach the objective or take down -> escape -> rating

| System | UE features | CCGS skills |
|---|---|---|
| Detection: sight cones, light level, hearing | AIPerception | `ue-npc-sector-ai`, `disc-game-ai` |
| Guard AI states (patrol, suspicious, search, alert) | StateTree / Behavior Trees, NavMesh | `ue-cpp-state-trees`, `ue-behavior-trees`, `ue-cpp-ai-navigation` |
| Stealth movement: crouch, cover, lean | CharacterMovement, locomotion, Motion Warping | `ue-cpp-character-movement`, `ue-character-locomotion`, `ue-motion-warping` |
| Noise and distraction | gameplay tags messaging, audio volumes | `ue-cpp-gameplay-tags-messaging`, `ue-audio-gameplay-volumes` |
| Takedowns | GAS abilities, anim warping, Contextual Animation scenes | `ue-gas-setup`, `ue-motion-anim-warping`, `ue-motion-contextual-anim` |
| Light and shadow readability | Lumen, MegaLights | `ue-lumen-gi`, `ue-megalights` |
| Detection HUD | CommonUI, accessible HUD | `ue-umg-commonui`, `ue-ui-accessibility-hud` |
| Routes in level design | level design rules | `disc-level-design` |

**Typical assets:** player rig with crouch, sneak, cover and takedown animations; guard characters with alert-state animations; level kit with cover, shadows and vents; switchable light sources; detection meter UI; footsteps per surface by speed; alert stingers.

**Owners:**

- detection rules and level goals: `game-designer`
- guard AI: `ai-programmer`
- player movement: `gameplay-programmer`
- takedowns: `ue-gas-specialist`, `technical-artist`
- levels and routes: `level-designer`
- lighting: `technical-artist`
- audio cues: `sound-designer`, `audio-director`
- HUD: `ue-umg-specialist`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-combat`, `/team-level`, `/team-audio`, `/team-ui`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): one guard with sight cone and patrol, crouch, grey-box room
- M1 Vertical slice: 3 guard states, noise, light, slice at target quality, stealth events paired
- M2 Alpha (feature complete): takedowns, distractions, all guard types
- M3 Beta (content complete): all levels, detection tuning
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** unreadable detection; AI that feels unfair; light cost; save-scumming as the only strategy.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Detection: AIPerception sight scaled by light level and noise hearing (`ai-programmer`); Detection meter values (`game-designer`)
- [M0] Guard AI: Patrol / suspicious / search / alert StateTree (`ai-programmer`)
- [M0] Player: Crouch and sneak speeds with noise radius (`gameplay-programmer`)
- [M1] Distraction: Throwable noise maker (`gameplay-programmer`)
- [M1] HUD: Detection indicator (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair threat_detect/detection_rise/alarm_raise VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `weather_rain`, `weather_wind`, `weather_thunder`, `melee_swing`, `heartbeat`, `flashlight_toggle`, `threat_detect`, `door_creak`, `mantle`, `climb_grab`, `door_open`, `detection_rise`, `takedown`, `noise_distract`, `alarm_raise`, `hide_enter`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.stealth`.

## roguelike - Roguelike / roguelite

**Kind:** genre. **Plugin:** `GenreRoguelike`, README line `genre_id: roguelike`, tests `Genre.roguelike.*`.

**Core loop:** start a run -> procedural rooms -> fight / pick rewards -> build synergies -> die or win -> meta unlocks -> next run

| System | UE features | CCGS skills |
|---|---|---|
| Procedural layout from a seed | PCG, level streaming | `disc-procedural-gen`, `ue-pcg-framework`, `ue-cpp-level-streaming` |
| Run state and seed | subsystems, SaveGame | `ue-subsystems`, `ue-cpp-savegames` |
| Items and relics with synergies | GAS effects, loot tables | `ue-gas-setup`, `ue-gas-effect-calculations`, `ue-designops-loot-datatables` |
| Combat | GAS ability tasks, game feel | `ue-gas-ability-tasks`, `disc-game-feel` |
| Enemies and bosses | StateTree | `ue-cpp-state-trees` |
| Meta progression | SaveGame, currency | `ue-cpp-savegames`, `ue-designops-currency` |
| Reward choice UI | CommonUI | `ue-umg-commonui` |

**Typical assets:** modular room kit tagged by room type; enemy roster and bosses; item and relic icons; reward VFX by rarity; run start and death SFX; meta hub.

**Owners:**

- run structure and rewards: `game-designer`
- synergy balance: `systems-designer`, `economy-designer`
- generator: `gameplay-programmer`
- items (GAS): `ue-gas-specialist`
- enemies: `ai-programmer`
- rooms: `level-designer`
- UI: `ue-umg-specialist`
- art: `art-director`
- audio: `sound-designer`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-combat`, `/team-level`, `/team-ui`, `/team-audio`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): seeded 5-room run, one weapon, death restarts
- M1 Vertical slice: 3 room types, 10 items, one biome at target quality, roguelike events paired
- M2 Alpha (feature complete): all biomes, meta progression, bosses
- M3 Beta (content complete): synergy balance, run length target
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** dominant builds; procedural sameness; run length; seed reproducibility bugs.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Generator: Seeded room-graph generator (`gameplay-programmer`); Room templates (`level-designer`)
- [M0] Run: Run state subsystem with seed (`gameplay-programmer`)
- [M0] Items: Item effects as GAS effects plus loot table (`ue-gas-specialist`)
- [M1] Meta: Meta currency and unlock save (`gameplay-programmer`)
- [M1] UI: Reward choice screen (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair run_start/room_clear/relic_acquire VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `heal`, `melee_swing`, `dodge`, `ability_cast`, `ability_impact`, `level_up`, `item_equip`, `secret_found`, `door_open`, `run_start`, `room_clear`, `relic_acquire`, `meta_unlock`, `dash`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.roguelike`.

## metroidvania - Metroidvania

**Kind:** genre. **Plugin:** `GenreMetroidvania`, README line `genre_id: metroidvania`, tests `Genre.metroidvania.*`.

**Core loop:** explore an interconnected map -> hit a gate -> find an ability -> backtrack to open gates -> new area -> boss

| System | UE features | CCGS skills |
|---|---|---|
| Side-scrolling movement (2.5D plane) | CharacterMovement or Mover | `ue-cpp-character-movement`, `ue-mover` |
| Ability gating by tags | gameplay tags, GAS | `ue-cpp-gameplay-tags-messaging`, `ue-gas-setup` |
| Interconnected world streaming | level streaming, World Partition | `ue-cpp-level-streaming`, `ue-world-partition` |
| Map with fog reveal and markers | CommonUI, MVVM | `ue-umg-commonui`, `ue-ui-mvvm` |
| Combat | GAS ability tasks, game feel | `ue-gas-ability-tasks`, `disc-game-feel` |
| Save rooms | SaveGame | `ue-cpp-savegames` |
| 2D sprite option | PaperZD | `plugin-paperzd-anim-blueprints` |
| Bosses | StateTree | `ue-cpp-state-trees` |

**Typical assets:** player rig or sprites with traversal abilities; area kits / tilesets per biome; enemies and bosses; ability pickup VFX; map UI; save point.

**Owners:**

- world map and gating graph: `level-designer`, `game-designer`
- abilities: `gameplay-programmer`, `ue-gas-specialist`
- room streaming: `engine-programmer`
- map UI: `ue-umg-specialist`
- bosses: `ai-programmer`
- art: `art-director`, `technical-artist`
- audio: `sound-designer`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-level`, `/team-combat`, `/team-ui`, `/team-audio`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): 3 connected rooms, one ability gate, save point
- M1 Vertical slice: one area with 2 abilities at target quality, metroidvania events paired
- M2 Alpha (feature complete): all areas and abilities, bosses, map
- M3 Beta (content complete): backtracking flow polish, no soft locks
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** soft locks; players getting lost; streaming hitches; map scope.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Movement: Platform movement with coyote time and dash (`gameplay-programmer`)
- [M0] Gating: Ability tags open gates (`gameplay-programmer`); Gating graph of the world (`level-designer`)
- [M0] World: Room streaming with seamless transitions (`engine-programmer`)
- [M1] Map: Map reveal and markers (`ue-umg-specialist`)
- [M1] Save: Save rooms (`gameplay-programmer`)
- [M1] Feedback pairs: Pair ability_unlock/map_reveal/save_point VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `heal`, `melee_swing`, `dodge`, `block_parry`, `ability_cast`, `ability_impact`, `level_up`, `quest_update`, `double_jump`, `collectible`, `checkpoint`, `spring_bounce`, `hazard_kill`, `mantle`, `climb_grab`, `puzzle_solve`, `secret_found`, `swim_splash`, `ability_unlock`, `dash`, `map_reveal`, `save_point`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.metroidvania`.

## narrative_adventure - Narrative adventure

**Kind:** genre. **Plugin:** `GenreNarrativeAdventure`, README line `genre_id: narrative_adventure`, tests `Genre.narrative_adventure.*`.

**Core loop:** explore a scene -> talk / find clues -> choose -> the consequence is remembered -> next chapter

| System | UE features | CCGS skills |
|---|---|---|
| Dialogue graphs with choices and conditions | dialogue runtime | `disc-dialogue-systems`, `plugin-mountea-dialogue-graphs` |
| Story state flags | gameplay tags, SaveGame | `ue-cpp-gameplay-tags-messaging`, `ue-cpp-savegames` |
| Cutscenes | Sequencer | `ue-cine-gameplay-cutscenes`, `ue-cine-sequencer-authoring` |
| Characters and faces | MetaHuman | `ue-metahuman-creator`, `ue-metahuman-animator` |
| Interaction with objects | interaction components | `plugin-mountea-interaction-components` |
| Subtitles and localisation | subtitles, string tables, gather | `ue-audio-subtitles`, `ue-ui-localization-gather` |
| Dialogue and journal UI | CommonUI | `ue-umg-commonui` |

**Typical assets:** main characters with facial animation; scene sets per location; dialogue VO (optional); cutscenes; clue and item props; dialogue and journal UI.

**Owners:**

- story structure (from the approved author scenario): `narrative-director`
- dialogue: `writer`
- choice consequences: `game-designer`
- dialogue system: `gameplay-programmer`
- cutscenes: `technical-artist`
- characters: `art-director`
- localisation: `localization-lead`
- UI: `ue-umg-specialist`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-narrative`, `/team-level`, `/team-ui`, `/team-audio`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): one scene with dialogue and one choice stored as a flag
- M1 Vertical slice: one chapter at target quality with a cutscene, narrative events paired
- M2 Alpha (feature complete): all chapters in placeholder, branch coverage
- M3 Beta (content complete): VO and localisation, all branches tested
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** branch explosion; inconsistent story flags; VO and localisation cost; pacing.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Dialogue: Dialogue graph runtime with choices and conditions (`gameplay-programmer`); Dialogue data format (`writer`)
- [M0] Story state: Persistent story flags (`gameplay-programmer`)
- [M0] Scenes: Interactables and clues (`gameplay-programmer`)
- [M1] Cutscenes: Chapter intro sequence (`technical-artist`)
- [M1] UI: Dialogue box, choice list, journal (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair choice_select/clue_found/chapter_transition VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `quest_update`, `door_creak`, `puzzle_solve`, `door_open`, `hint_reveal`, `dialogue_advance`, `choice_select`, `choice_consequence`, `clue_found`, `chapter_transition`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.narrative_adventure`.

## rhythm - Rhythm

**Kind:** genre. **Plugin:** `GenreRhythm`, README line `genre_id: rhythm`, tests `Genre.rhythm.*`.

**Core loop:** pick a song -> read the note chart -> hit inputs on the beat -> combo / score -> grade -> unlock songs

| System | UE features | CCGS skills |
|---|---|---|
| Audio clock and quantisation | Quartz, MetaSounds, Harmonix music clock | `ue-audio-quartz`, `ue-metasounds`, `ue-harmonix-music-clock` |
| Note charts and chart editor | data assets, editor utility widgets | `ue-cpp-data-assets-tables`, `ue-riged-editor-utility-widget` |
| Judgement windows and latency calibration | Enhanced Input, input devices | `ue-enhanced-input`, `ue-aiinp-input-devices` |
| Score and combo | GameMode / GameState | `ue-cpp-gameplay-framework` |
| Note highway visuals | Niagara, CommonUI | `ue-niagara-vfx`, `ue-umg-commonui` |
| Song import | WAV import | `ue-audio-import-wav` |
| Accessibility: timing assists, visual cues | accessibility plugins, HUD | `plugin-accessibility-input-assists`, `ue-ui-accessibility-hud` |

**Typical assets:** songs (wlasny_PP or licensed for the game); note charts per difficulty; note highway visuals; hit and miss VFX; hit SFX per lane; results screen.

**Owners:**

- charts and difficulty: `game-designer`
- music: `audio-director`, `sound-designer`
- timing code: `gameplay-programmer`
- audio clock integration: `engine-programmer`
- chart editor: `tools-programmer`
- UI and visuals: `ue-umg-specialist`, `technical-artist`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-audio`, `/team-ui`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): one song, one chart, judgement windows, latency offset
- M1 Vertical slice: 3 songs with final visuals, rhythm events paired
- M2 Alpha (feature complete): song list, difficulties, chart editor
- M3 Beta (content complete): calibration and accessibility, all charts
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** audio and input latency; frame-time jitter against the audio clock; music rights; chart quality.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Clock: Quartz clock driving the song position (`gameplay-programmer`)
- [M0] Charts: Note chart asset and loader (`gameplay-programmer`); First charts (`game-designer`)
- [M0] Judgement: Perfect / good / miss windows with a latency offset (`gameplay-programmer`)
- [M1] Score: Combo and score multiplier (`gameplay-programmer`)
- [M1] UI: Note highway and results screen (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair note_hit/note_miss/combo_milestone VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `countdown`, `note_hit`, `note_miss`, `combo_milestone`, `beat_tick`, `song_complete`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.rhythm`.

## sandbox_building - Sandbox / building

**Kind:** genre. **Plugin:** `GenreSandboxBuilding`, README line `genre_id: sandbox_building`, tests `Genre.sandbox_building.*`.

**Core loop:** gather -> craft -> build -> explore -> new materials -> bigger builds

| System | UE features | CCGS skills |
|---|---|---|
| Piece building with snapping | actor components, runtime PCG | `ue-cpp-actor-components`, `ue-pcg-runtime-generation` |
| World and terrain generation | PCG, World Partition | `ue-pcg-framework`, `ue-world-partition` |
| Gathering and destruction | Chaos destruction, pickups | `ue-chaos-destruction`, `ue-world-interaction-pickups` |
| Inventory and crafting | data tables, inventory | `ue-cpp-data-assets-tables`, `plugin-simpleinventory-bag-shop` |
| World-edit save | SaveGame, save integrity | `ue-cpp-savegames`, `ue-sec-save-integrity` |
| Day and night | time of day | `ue-sky-time-of-day` |
| Build-count budgets | world budgets | `ue-world-perf-budgets` |

**Typical assets:** building piece set with snap sockets; material variants; tools; resource nodes; terrain biomes; place / break VFX and SFX per material.

**Owners:**

- building rules and recipes: `game-designer`, `systems-designer`
- economy: `economy-designer`
- building system code: `gameplay-programmer`
- world generation: `engine-programmer`
- destruction: `technical-artist`
- inventory UI: `ue-umg-specialist`
- build-count budget: `performance-analyst`
- art: `art-director`
- audio: `sound-designer`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-level`, `/team-ui`, `/team-audio`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): gather one resource, craft one piece, place and remove with snapping
- M1 Vertical slice: 10 pieces, 3 materials, biome slice at target quality, building events paired
- M2 Alpha (feature complete): all pieces, world generation, day and night
- M3 Beta (content complete): economy and build-count budget
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** cost at high build counts; save size and corruption; physics of large structures; griefing when multiplayer.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Building: Piece placement with snap sockets and validity (`gameplay-programmer`); Piece data table (`systems-designer`)
- [M0] Gathering: Resource nodes with yield (`gameplay-programmer`)
- [M0] Crafting: Recipe table and crafting (`gameplay-programmer`)
- [M1] Save: World-edit save and load (`gameplay-programmer`)
- [M1] UI: Inventory and build menu (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair block_place/block_break/craft VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `weather_rain`, `weather_wind`, `weather_thunder`, `melee_swing`, `quest_update`, `item_equip`, `build_place`, `build_complete`, `resource_gather`, `craft`, `mantle`, `swim_splash`, `alert_notification`, `block_place`, `block_break`, `tool_use`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.sandbox_building`.

## card_deckbuilder - Card game / deckbuilder

**Kind:** genre. **Plugin:** `GenreCardDeckbuilder`, README line `genre_id: card_deckbuilder`, tests `Genre.card_deckbuilder.*`.

**Core loop:** draw a hand -> spend energy to play cards -> resolve effects -> enemy turn -> reward card -> refine the deck

| System | UE features | CCGS skills |
|---|---|---|
| Card data and ordered effects | data assets, GAS effect calculations | `ue-cpp-data-assets-tables`, `ue-gas-effect-calculations` |
| Deck, hand, discard with seeded shuffle | subsystems | `ue-subsystems` |
| Turn system with energy | StateTree, GameMode | `ue-cpp-state-trees`, `ue-cpp-gameplay-framework` |
| Enemy intent AI | utility AI | `disc-ai-behavior-trees-utility-ai` |
| Card UI: drag and target | CommonUI, MVVM, UI actions | `ue-umg-commonui`, `ue-ui-mvvm`, `ue-ui-commonui-actions` |
| Run and meta progression | SaveGame | `ue-cpp-savegames` |
| Card animation and VFX | Niagara, motion design | `ue-niagara-vfx`, `ue-motion-design` |

**Typical assets:** card frame templates; card art; enemy portraits or models; effect VFX; draw, play and shuffle SFX; table background.

**Owners:**

- card design and balance: `game-designer`, `systems-designer`
- rewards economy: `economy-designer`
- card engine: `gameplay-programmer`
- enemy AI: `ai-programmer`
- card UI: `ue-umg-specialist`, `ux-designer`
- art: `art-director`
- audio: `sound-designer`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-ui`, `/team-audio`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): 10 cards, one enemy, turn loop
- M1 Vertical slice: 40 cards, 5 enemies, final card UI, card events paired
- M2 Alpha (feature complete): all cards, run map, relics
- M3 Beta (content complete): balance with simulated runs
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** dominant combos; effect ordering bugs; UI clarity; content volume.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Card engine: Card data asset and effect pipeline (`gameplay-programmer`); Deck/hand/discard with seeded shuffle (`gameplay-programmer`)
- [M0] Turns: Turn state machine with energy (`gameplay-programmer`)
- [M0] Enemy: Enemy intent selection (`ai-programmer`)
- [M1] UI: Hand, drag-to-target, intent display (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair card_draw/card_play/turn_end VFX+SFX (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `heal`, `ability_cast`, `relic_acquire`, `meta_unlock`, `card_draw`, `card_play`, `card_shuffle`, `turn_end`, `deck_add`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.card_deckbuilder`.

## moba - MOBA (battle arena)

**Kind:** genre. **Plugin:** `GenreMoba`, README line `genre_id: moba`, tests `Genre.moba.*`.

**Core loop:** pick a hero -> lane phase: last-hit minions for gold and XP -> level abilities -> skirmish and gank -> take towers and objectives -> buy items -> team fight -> destroy the enemy core

| System | UE features | CCGS skills |
|---|---|---|
| Hero kit: 4 abilities with cooldowns, mana and levels | GAS abilities, attributes, effects and cues | `ue-gas-setup`, `ue-gas-attribute-sets`, `ue-gas-ability-tasks`, `ue-gas-gameplay-cues` |
| Click-to-move and attack-move on a navmesh | navigation, path following, Enhanced Input | `ue-cpp-ai-navigation`, `ue-enhanced-input`, `disc-input-systems` |
| Lanes, minion waves and jungle camps | wave spawner, StateTree minions on lane splines | `ue-cpp-state-trees`, `disc-ai-behavior-trees-utility-ai`, `disc-game-ai` |
| Towers, inhibitors and core with target priority | actor components, gameplay tags | `ue-cpp-actor-components`, `ue-cpp-gameplay-tags-messaging` |
| Gold, XP, levels and the item shop | GAS attributes, data tables | `ue-gas-effect-calculations`, `ue-cpp-data-assets-tables` |
| Fog of war and vision | team visibility grid; replication relevancy | `ue-cpp-networking-replication`, `ue-iris-replication` |
| Top-down camera with edge scroll and camera lock | gameplay camera | `ue-cpp-gameplay-cameras`, `disc-camera-systems` |
| 5v5 match flow, bots and sessions | GameMode / GameState, sessions and lobbies | `ue-cpp-gameplay-framework`, `ue-onlgeo-sessions-lobbies` |
| HUD: ability bar, minimap, scoreboard, shop | CommonUI, MVVM | `ue-umg-commonui`, `ue-ui-mvvm` |

**Typical assets:** 3+ hero rigs with 4 ability animations each; one 3-lane map with jungle, towers, inhibitors and cores; melee, ranged and siege minions; ability VFX per hero with team colours; tower shot and destruction VFX; ability, tower and announcer-free UI SFX; HUD: ability bar with cooldowns, minimap, scoreboard, shop.

**Owners:**

- heroes, abilities and match rules: `game-designer`
- ability numbers and balance: `systems-designer`
- gold, XP and item economy: `economy-designer`
- map and lanes: `level-designer`
- hero code and click-to-move: `gameplay-programmer`
- abilities (GAS): `ue-gas-specialist`
- minions, towers and bots: `ai-programmer`
- netcode, fog of war relevancy, sessions: `network-programmer`, `ue-replication-specialist`
- hero animation and VFX: `technical-artist`, `art-director`
- audio: `sound-designer`, `audio-director`
- HUD and shop: `ue-umg-specialist`, `ux-designer`
- tests and packaging: `qa-lead`, `devops-engineer`

**Teams:** `/team-combat`, `/team-ui`, `/team-audio`, `/team-qa`, `/team-polish`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): grey-box lane, one hero with 4 abilities, minion waves, one tower, click-to-move
- M1 Vertical slice: 3 heroes and the 3-lane map at target quality, fog of war, moba events paired
- M2 Alpha (feature complete): hero roster, items and shop, bots, 5v5 online match on a dedicated server
- M3 Beta (content complete): hero and economy balance from bot matches and playtests
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** hero balance across the roster; netcode and server cost for 10 players; fog of war leaking through replication; matchmaking and player population (live service outside the template); toxicity and reporting tools.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Hero core: Click-to-move and attack-move on the navmesh (`gameplay-programmer`); 4-ability hero kit with cooldowns and mana in GAS (`ue-gas-specialist`)
- [M0] Lane: Minion wave spawner and lane StateTree (`ai-programmer`); Tower target priority and damage (`gameplay-programmer`)
- [M0] Economy: Gold and XP on last hit, levels, item shop (`economy-designer`)
- [M1] Vision: Team fog of war with replication relevancy (`network-programmer`)
- [M1] HUD: Ability bar, minimap, scoreboard, shop (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair minion/tower/ability/respawn VFX+SFX per effects-events.yaml (`technical-artist`)

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `ability_cast`, `ability_impact`, `level_up`, `item_equip`, `minion_wave_spawn`, `tower_shot`, `structure_destroyed`, `cooldown_ready`, `hero_respawn`, `last_hit_gold`, `ping_marker`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.moba`.

# Modifiers

A modifier adds an outer loop or a mode to any genre; the genre pawn, camera and input stay. a game has exactly one primary genre, optionally further genres in precedence order, and any number of modifiers (open_world, multiplayer_online, coop); a set without a genre is invalid.

## open_world - Open world

**Kind:** modifier. **Plugin:** `ModOpenWorld`, README line `modifier_id: open_world`, tests `Mod.open_world.*`.

**Core loop:** outer loop added to the genre: see a landmark -> travel -> discover a point of interest -> activity of the genre -> reward -> more of the map opens

| System | UE features | CCGS skills |
|---|---|---|
| World Partition streaming and HLOD | World Partition, HLOD | `ue-world-partition`, `ue-world-wp-streaming`, `ue-world-hlod` |
| Data layers and points of interest | data layers, level instances | `ue-world-data-layers`, `ue-world-level-instances` |
| Landscape, foliage and PCG | Landscape, PCG | `ue-landscape-and-foliage`, `ue-pcg-framework`, `ue-pcg-partitioned-world` |
| Time of day and weather | sky, weather state | `ue-sky-time-of-day`, `ue-weather-state-system` |
| World map and fast travel | CommonUI, SaveGame | `ue-umg-commonui`, `ue-cpp-savegames` |
| Ambient life | Mass | `ue-mass-ai`, `ue-mass-city-population` |
| World budgets | world and PCG budgets | `ue-world-perf-budgets`, `ue-pcg-perf-budgets` |

**Typical assets:** landscape and biome materials; foliage; point-of-interest kits; HLOD setup; world map UI; sky and weather.

**Owners:**

- world layout: `level-designer`, `world-builder`
- streaming: `engine-programmer`
- PCG: `technical-artist`
- world budget: `performance-analyst`
- map UI: `ue-umg-specialist`
- tests: `qa-lead`

**Teams:** `/team-level`, `/team-ui`, `/team-qa`, `/team-polish`.

**Milestones:**

- M0 Prototype (grey box): 2 x 2 km grey-box streaming map with 3 points of interest
- M1 Vertical slice: one region at target quality, fast travel, open-world events paired
- M2 Alpha (feature complete): full map in placeholder, all point-of-interest types
- M3 Beta (content complete): streaming and budget pass
- M4 Release candidate (Win64 package): Win64 Shipping package with World Partition cooked

**Risks:** streaming hitches; empty world; content volume; memory.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Streaming: World Partition grid and streaming source on the player (`engine-programmer`)
- [M0] Points of interest: POI actor with discovery state (`gameplay-programmer`)
- [M0] Travel: Fast travel between discovered POIs (`gameplay-programmer`)
- [M1] Map: World map with fog and markers (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair poi_discover/fast_travel VFX+SFX (`technical-artist`)

**Effects events:** `weather_rain`, `weather_wind`, `weather_thunder`, `swim_splash`, `map_reveal`, `poi_discover`, `fast_travel`, `day_night_change`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `modifiers.open_world`.

## multiplayer_online - Multiplayer online

**Kind:** modifier. **Plugin:** `ModMultiplayerOnline`, README line `modifier_id: multiplayer_online`, tests `Mod.multiplayer_online.*`.

**Core loop:** outer loop added to the genre: find a match -> lobby -> play the genre loop with others -> results -> progression -> queue again

| System | UE features | CCGS skills |
|---|---|---|
| Replication of genre systems (server authoritative) | replication, Iris | `ue-cpp-networking-replication`, `ue-iris-replication` |
| Sessions and lobbies | online sessions | `ue-onlgeo-sessions-lobbies`, `ue-onlgeo-null-testing` |
| Dedicated server build | server target | `ue-build-dedicated-server` |
| Server-side validation | RPC validation | `ue-sec-server-rpc-validation` |
| Prediction | network prediction | `ue-nianet-network-prediction` |
| Network tests and budgets | network emulation, net budgets | `ue-rep-network-emulation-tests`, `ue-nianet-net-perf` |

**Typical assets:** scoreboard and lobby UI; player name plates; join, leave and match SFX.

**Owners:**

- network architecture: `network-programmer`, `ue-replication-specialist`
- validation and anti-cheat: `security-engineer`
- servers and CI: `devops-engineer`
- match flow: `live-ops-designer`, `game-designer`
- lobby UI: `ue-umg-specialist`
- tests: `qa-lead`

**Teams:** `/team-ui`, `/team-qa`, `/team-live-ops`, `/team-release`.

**Milestones:**

- M0 Prototype (grey box): 2 clients and a listen server, replicated movement
- M1 Vertical slice: dedicated server, sessions, multiplayer events paired
- M2 Alpha (feature complete): matchmaking, every genre system replicated
- M3 Beta (content complete): network budget and cheat validation
- M4 Release candidate (Win64 package): Win64 client and server packages

**Risks:** latency and desync; cheating; server cost; dependency on an online backend.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Replication: Server-authoritative genre components (`network-programmer`)
- [M0] Sessions: Create/find/join over the Null subsystem for tests (`network-programmer`)
- [M0] Server: Dedicated server target and CI build (`devops-engineer`)
- [M1] Validation: Server-side validation of gameplay RPCs (`security-engineer`)
- [M1] Feedback pairs: Pair player_join/match_start/ping_marker VFX+SFX (`technical-artist`)

**Effects events:** `player_join`, `player_leave`, `match_start`, `match_end`, `ping_marker`, `chat_notify`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `modifiers.multiplayer_online`.

## coop - Co-op

**Kind:** modifier. **Plugin:** `ModCoop`, README line `modifier_id: coop`, tests `Mod.coop.*`.

**Core loop:** outer loop added to the genre: join -> share the objective -> split roles -> revive and support -> shared reward

| System | UE features | CCGS skills |
|---|---|---|
| Shared objectives, downed and revive | GAS, GameState | `ue-gas-setup`, `ue-cpp-gameplay-framework` |
| Local split-screen and device assignment | local multiplayer, input devices | `plugin-gamepadcoop-local-multiplayer`, `ue-aiinp-input-devices` |
| Online co-op | replication | `ue-cpp-networking-replication` |
| Difficulty scaling by player count | data tables | `ue-cpp-data-assets-tables` |
| Ping and communication | CommonUI | `ue-umg-commonui` |
| Drop-in / drop-out | sessions | `ue-onlgeo-sessions-lobbies` |

**Typical assets:** ally markers and name plates; revive and downed VFX; ping markers; split-screen HUD layout.

**Owners:**

- co-op design: `game-designer`
- scaling tables: `systems-designer`
- split-screen and join: `gameplay-programmer`, `ui-programmer`
- online co-op: `network-programmer`
- HUD: `ue-umg-specialist`
- tests: `qa-lead`

**Teams:** `/team-combat`, `/team-ui`, `/team-qa`, `/team-polish`.

**Milestones:**

- M0 Prototype (grey box): 2-player local with shared camera or split-screen
- M1 Vertical slice: revive, ping, online 2 players, co-op events paired
- M2 Alpha (feature complete): 4 players, drop-in / drop-out, scaling
- M3 Beta (content complete): balance by player count
- M4 Release candidate (Win64 package): Win64 Shipping package

**Risks:** split-screen cost; scaling balance; griefing; input device assignment.

**Starter backlog** (seeded by `/create-epics`):

- [M0] Join: Local player join with device assignment (`gameplay-programmer`)
- [M0] Revive: Downed state and revive by an ally (`gameplay-programmer`)
- [M0] Scaling: Enemy scaling table by player count (`systems-designer`)
- [M1] HUD: Ally health, ping markers, revive prompt (`ue-umg-specialist`)
- [M1] Feedback pairs: Pair ally_down/revive/ping_marker VFX+SFX (`technical-artist`)

**Effects events:** `player_join`, `player_leave`, `ping_marker`, `ally_down`, `revive`, `shared_objective`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `modifiers.coop`.

# Presets

A preset is a named starting combination built only from catalogue ids: one main genre (alternatives allowed), optional further genres and modifiers. presets never introduce new ids; main_genre and every alternative are genres, modifiers are modifiers; choosing a preset writes genre_id = main_genre (or a chosen alternative), the other genres and the modifiers into design/gdd/game-concept.md

| id | Label | main_genre | Alternatives | Other genres | Modifiers | Scope |
|---|---|---|---|---|---|---|
| `online_shooter` | Online shooter | `fps` | `tpp_action` | - | `multiplayer_online` | session-based PvP matches; tpp_action for a third-person shooter |
| `battle_royale` | Battle royale | `fps` | `tpp_action` | - | `multiplayer_online`, `open_world` | shrinking zone from skill plugin-das-shrinking-zone; 100-player server scale is a project risk |
| `moba_online` | Online MOBA | `moba` | - | - | `multiplayer_online` | 5v5 on a dedicated server; matchmaking and ranked need an external backend |
| `coop_shooter` | Co-op shooter | `fps` | `tpp_action` | - | `coop` | PvE against AI; online co-op also adds multiplayer_online |
| `coop_survival` | Co-op survival | `sandbox_building` | `survival_horror` | - | `open_world`, `coop` | crafting survival in a shared world for a small group |
| `open_world_rpg` | Open-world RPG | `rpg` | - | - | `open_world` | single-player by default |
| `open_world_action_adventure` | Open-world action-adventure | `action_adventure` | `tpp_action` | - | `open_world` | single-player by default |
| `roguelite_coop` | Co-op roguelite | `roguelike` | - | - | `coop` | seeded runs shared by 2-4 players |
| `mmo_lite` | Session shared world (not an MMO) | `rpg` | - | - | `open_world`, `multiplayer_online`, `coop` | session-based shared world for a few dozen players on one server; persistent shards, MMO backend and live economy stay outside the template |

# Market coverage

Method: qualitative mapping of common Steam store tags to catalogue ids; no market-share figures are claimed.

**Covered** (Steam tags -> ids):

- FPS / Shooter: `fps`
- Third-Person Shooter: `tpp_action`, `fps`
- Hack and Slash / Souls-like: `tpp_action`
- Action: `tpp_action`, `fps`, `action_adventure`
- RPG / Action RPG / JRPG: `rpg`
- Strategy / RTS: `strategy`
- Racing / Driving: `racing`
- Platformer (2D, 3D, precision): `platformer`
- Survival Horror / Horror: `survival_horror`
- Action-Adventure / Adventure: `action_adventure`, `narrative_adventure`
- Fighting / 2D Fighter: `fighting`
- Sports / Football (Soccer) / Basketball: `sports`
- Puzzle / Logic: `puzzle`
- Puzzle Platformer: `puzzle`, `platformer`
- Simulation / City Builder / Colony Sim / Management / Tycoon: `sim_management`
- Stealth: `stealth`
- Roguelike / Roguelite / Action Roguelike: `roguelike`
- Metroidvania: `metroidvania`
- Story Rich / Choices Matter / Interactive Fiction / Walking Simulator: `narrative_adventure`
- Rhythm / Music: `rhythm`
- Sandbox / Building / Crafting / Base Building: `sandbox_building`
- Survival (crafting): `sandbox_building`, `survival_horror`
- Card Game / Deckbuilding / Card Battler: `card_deckbuilder`
- Open World: `open_world`
- Multiplayer / Online PvP: `multiplayer_online`
- Co-op / Online Co-op / Local Co-op / Split Screen: `coop`
- MOBA: `moba`, `multiplayer_online`

**Partially covered** (combination of entries, with the gap stated):

- Battle Royale: `fps`, `tpp_action`, `multiplayer_online`, `open_world` - preset battle_royale combines the entries; shrinking zone comes from skill plugin-das-shrinking-zone, 100-player server scale is a project risk
- Tower Defense: `strategy` - no dedicated genre entry; skill genre-tower-defense exists
- Turn-Based Strategy / Tactics / 4X / Grand Strategy: `strategy`, `card_deckbuilder` - the strategy entry is real-time; turn structure only in card_deckbuilder
- Visual Novel: `narrative_adventure` - covered as a narrative adventure without free movement
- Life Sim / Farming Sim: `sim_management`, `sandbox_building` - no relationship or farming systems as such
- Hero Shooter / Extraction Shooter: `fps`, `multiplayer_online` - no hero kit or extraction loop entry
- Beat 'em up: `fighting`, `tpp_action` - no side-scrolling crowd combat entry
- Party / Local Multiplayer: `coop` - no party minigame entry

**Outside the template** (stated as such):

- VR: no VR genre or modifier in the template; skill ue-xr-openxr exists for a later modifier
- MMO / MMORPG: persistent shards, backend and live economy at MMO scale are outside the template; preset mmo_lite is a session-based shared world, not an MMO
- Flight and space simulation: no flight model entry
- Mobile free-to-play / gacha monetisation: target platform is Windows 10/11; monetisation design not in the catalogue
- Matchmaking, ranked ladders and live-service backend: the template has sessions and lobbies only; MOBA and online presets need an external backend
- Idle / clicker: no entry
- Trivia / educational: no entry
- AR: no entry
- Text-only / MUD: no entry
