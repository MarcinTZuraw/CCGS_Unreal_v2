# Genre catalogue (AAA template, UE 5.7.4 / 5.8.4)

Licence: `wlasny_PP`. Source of truth: `.claude/docs/genres/genres.json` (this page is its readable form). Acceptance criteria for the technical template: `.claude/docs/genres/genre-acceptance.json`. Effects events: `.claude/docs/genres/effects-events.yaml` and `EFFECTS_PAIRING.md`. GDD chapters: `.claude/docs/templates/game-design-document-genre.md`.

New game: `python tools/ue_run.py new --template aaa --name <Game> --dir <SCRATCH>/<folder>` (technical template, owned by devops-engineer / tools-programmer). The design path asks for the genre in `/start` and `/brainstorm`, writes `genre_id` into `design/gdd/game-concept.md`, uses the matching GDD chapter and seeds the backlog in `/create-epics` from `starter_backlog`.

| id | Genre | Genre skill | Game Feature plugin (proposal) |
|---|---|---|---|
| `fps` | FPS (strzelanka pierwszoosobowa) | `genre-fps-shooter` | `GenreFps` |
| `tpp_action` | Akcja TPP (trzecioosobowa) | none (use the system skills) | `GenreTppAction` |
| `rpg` | RPG | `genre-rpg` | `GenreRpg` |
| `strategy` | Strategia (RTS) | none (use the system skills) | `GenreStrategy` |
| `racing` | Wyścigi | none (use the system skills) | `GenreRacing` |
| `platformer` | Platformówka | `genre-platformer` | `GenrePlatformer` |
| `survival_horror` | Survival / horror | `genre-survival-crafting` | `GenreSurvivalHorror` |
| `action_adventure` | Przygodowa gra akcji | none (use the system skills) | `GenreActionAdventure` |

Common skills for every genre: `ue-game-bootstrap`, `ue-cpp-game-features`, `ue-cpp-gameplay-framework`, `ue-gameplay-core`, `ue-enhanced-input`, `ue-umg-commonui`, `ue-cpp-savegames`, `ue-automation-tests`, `ue-headless-tests`, `ue-build-package`, `ue-vfx-audio-loop`.

Milestones (same ids for every genre): M0 Prototype (grey box) - core loop playable in a grey-box test map, one of each core element, no final assets; M1 Vertical slice - one area at target quality: final-quality assets for the slice, VFX/SFX pairs for every base event, HUD, save/load; M2 Alpha (feature complete) - all systems in, placeholder content allowed, automation tests per system, perf budget measured; M3 Beta (content complete) - all content in, balancing, accessibility pass, localisation gather, bug burn-down; M4 Release candidate (Win64 package) - Shipping package Win64 on the pinned engine, packaged launch clean, release checklist signed.

## fps - FPS (strzelanka pierwszoosobowa)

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

## tpp_action - Akcja TPP (trzecioosobowa)

**Core loop:** explore -> encounter -> fight (combo, dodge, block) -> reward -> upgrade -> harder encounter

| System | UE features | CCGS skills |
|---|---|---|
| Third-person locomotion | Character, Motion Matching, Motion Warping | `ue-character-locomotion`, `ue-motion-matching`, `ue-motion-warping` |
| Third-person camera and lock-on | spring arm, camera modifiers, targeting | `ue-cpp-gameplay-cameras`, `disc-camera-systems`, `ue-aiinp-targeting` |
| Melee combo, dodge, block/parry | GAS abilities, ability tasks, anim montages | `ue-gas-setup`, `ue-gas-ability-tasks`, `ue-cpp-animation-system` |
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

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `heal`, `weather_rain`, `weather_wind`, `weather_thunder`, `melee_swing`, `dodge`, `block_parry`, `lock_on`, `ability_cast`, `ability_impact`, `threat_detect`, `mantle`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.tpp_action`.

## rpg - RPG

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

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `heal`, `weather_rain`, `weather_wind`, `weather_thunder`, `melee_swing`, `block_parry`, `ability_cast`, `ability_impact`, `level_up`, `quest_update`, `item_equip`, `craft`, `door_creak`, `puzzle_solve`, `secret_found`, `door_open`, `swim_splash`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.rpg`.

## strategy - Strategia (RTS)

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

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `weather_rain`, `weather_wind`, `unit_select`, `unit_order`, `build_place`, `build_complete`, `resource_gather`, `alert_under_attack`, `door_open`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.strategy`.

## racing - Wyścigi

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

## platformer - Platformówka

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

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `weather_wind`, `double_jump`, `collectible`, `checkpoint`, `spring_bounce`, `hazard_kill`, `mantle`, `secret_found`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.platformer`.

## survival_horror - Survival / horror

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

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `heal`, `weather_rain`, `weather_wind`, `weather_thunder`, `reload`, `dry_fire`, `melee_swing`, `quest_update`, `item_equip`, `build_place`, `horror_stinger`, `heartbeat`, `flashlight_toggle`, `threat_detect`, `craft`, `door_creak`, `puzzle_solve`, `swim_splash`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.survival_horror`.

## action_adventure - Przygodowa gra akcji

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

**Effects events:** `footstep`, `jump`, `land`, `hit`, `shot`, `explosion`, `pickup`, `death`, `ui_click`, `ui_confirm`, `ui_error`, `ambient`, `music_state_explore`, `music_state_combat`, `music_state_tension`, `music_state_victory`, `music_state_defeat`, `damage_taken`, `heal`, `weather_rain`, `weather_wind`, `weather_thunder`, `melee_swing`, `dodge`, `block_parry`, `lock_on`, `ability_cast`, `ability_impact`, `level_up`, `quest_update`, `double_jump`, `checkpoint`, `threat_detect`, `door_creak`, `mantle`, `climb_grab`, `puzzle_solve`, `secret_found`, `door_open`, `swim_splash`.

**Acceptance (technical template):** see `genre-acceptance.json` -> `genres.action_adventure`.
