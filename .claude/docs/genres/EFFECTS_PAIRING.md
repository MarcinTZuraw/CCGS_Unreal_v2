# VFX/SFX pairing spec (design)

Licence: `wlasny_PP`. Machine-readable spec: `.claude/docs/genres/effects-events.yaml`. This is the design side; the technical effects layer (one subsystem firing VFX+SFX together, the genre x event x surface table, default effects, imports) matches its table to this spec.

## Surfaces

`concrete`, `metal`, `wood`, `dirt`, `grass`, `water`, `sand`, `snow`, `glass`, `flesh`, `asphalt`, `stone`, `mud`, `gravel`, `ice`, `fabric`, `plastic`, `default`. `default` is the fallback slot.

## Sync rules

- `same_trigger`: VFX and SFX are spawned by the same gameplay event in the same frame, offset 0 ms
- `anim_notify`: both fired from one animation notify (footsteps, swings); offset 0 ms
- `distance_delay`: VFX at the trigger; SFX delayed by distance / 343 m/s, capped at 400 ms (explosions, thunder)
- `sfx_lead`: SFX starts first; VFX follows after offset_ms (stingers, tension cues)
- `loop_bound`: looping VFX and SFX start and stop together, bound to a state; fade out <= 250 ms
- `state_change`: music/ambient state switch on a quantised boundary (bar or 1 s); VFX optional
- `beat_quantised`: VFX and SFX fire on the audio clock (Quartz) at the next quantised beat; frame time never decides the timing (rhythm)

## Concurrency and attenuation

- `cc_ui`: max 4 voices, steal `stop_oldest`
- `cc_footstep`: max 8 voices, steal `stop_farthest`
- `cc_weapon`: max 16 voices, steal `stop_farthest`
- `cc_impact`: max 24 voices, steal `stop_quietest`
- `cc_explosion`: max 6 voices, steal `stop_lowest_priority`
- `cc_vehicle_loop`: max 12 voices, steal `stop_farthest`
- `cc_ability`: max 12 voices, steal `stop_oldest`
- `cc_ambient`: max 4 voices, steal `stop_lowest_priority`
- `cc_music`: max 1 voices, steal `crossfade`
- `cc_stinger`: max 1 voices, steal `stop_lowest_priority`
- `cc_world_oneshot`: max 16 voices, steal `stop_farthest`
- `cc_feedback`: max 6 voices, steal `stop_oldest`

- `att_2d`: no spatialisation (UI, music, player-only feedback)
- `att_near`: 0-15 m
- `att_mid`: 0-40 m
- `att_far`: 0-150 m
- `att_huge`: 0-500 m (explosions, thunder)
- `att_bed`: volume-based ambient bed, 2D inside the volume

## Ducking (bus based)

- `stinger` ducks `music` by -6 dB
- `stinger` ducks `ambient` by -4 dB
- `dialogue` ducks `music` by -6 dB
- `dialogue` ducks `ambient` by -4 dB
- `dialogue` ducks `combat` by -3 dB
- `combat` ducks `ambient` by -3 dB
- `explosion` ducks `foley` by -4 dB
- `vehicle` ducks `ambient` by -2 dB

## Events

| Event | Genres | Modifiers | Surface | VFX intent | SFX intent | Sync | Prio | Concurrency | Attenuation |
|---|---|---|---|---|---|---|---|---|---|
| `footstep` | all | - | yes | small dust/splash/snow puff per surface, only for running or landing-weight steps | surface step, 4+ random variations, pitch +-3% | anim_notify | 30 | cc_footstep | att_near |
| `jump` | all | - | yes | optional take-off dust per surface | cloth/effort whoosh, no voice by default | same_trigger | 35 | cc_footstep | att_near |
| `land` | all | - | yes | impact dust ring scaled by fall speed, per surface | surface land thud scaled by fall speed | same_trigger | 40 | cc_footstep | att_near |
| `hit` | all | - | yes | impact spark/chip/splash per surface; flesh uses a no-gore default | surface impact, layered transient + body | same_trigger | 60 | cc_impact | att_mid |
| `shot` | all | - | no | muzzle flash, light pulse, smoke wisp; no VFX for genres without weapons | fire transient + mechanical layer + distance tail | same_trigger | 70 | cc_weapon | att_far |
| `explosion` | all | - | no | fireball, shockwave, debris, scorch decal, light | close crack + body + debris + long tail | distance_delay | 85 | cc_explosion | att_huge |
| `pickup` | all | - | no | short sparkle/glint at the item, item-category colour | short positive chime, category variant | same_trigger | 45 | cc_feedback | att_2d |
| `death` | all | - | yes | dissolve or collapse puff, no gore by default | final hit + body fall per surface; no scream by default | same_trigger | 75 | cc_impact | att_mid |
| `ui_click` | all | - | no | button press state (UI animation, not Niagara) | short neutral click | same_trigger | 90 | cc_ui | att_2d |
| `ui_confirm` | all | - | no | confirm flash on the widget | positive confirm tone | same_trigger | 90 | cc_ui | att_2d |
| `ui_error` | all | - | no | shake/red pulse on the widget | soft negative buzz, never harsh | same_trigger | 90 | cc_ui | att_2d |
| `ambient` | all | - | no | biome particles (dust motes, leaves, snowflakes, insects) | biome bed loop + random one-shots | loop_bound | 15 | cc_ambient | att_bed |
| `music_state_explore` | all | - | no | none | exploration music layer | state_change | 10 | cc_music | att_2d |
| `music_state_combat` | all | - | no | none | combat music layer | state_change | 12 | cc_music | att_2d |
| `music_state_tension` | all | - | no | none | tension layer (low pulse) | state_change | 12 | cc_music | att_2d |
| `music_state_victory` | all | - | no | optional confetti/flare on win screen | victory sting then outro | state_change | 14 | cc_music | att_2d |
| `music_state_defeat` | all | - | no | optional desaturation post-process | defeat sting then silence | state_change | 14 | cc_music | att_2d |
| `damage_taken` | fps, tpp_action, rpg, platformer, survival_horror, action_adventure, stealth, roguelike, metroidvania, sandbox_building | - | no | screen-edge vignette pulse (post-process), not a Niagara system | player hurt layer, no voice by default | same_trigger | 65 | cc_feedback | att_2d |
| `heal` | fps, tpp_action, rpg, survival_horror, action_adventure, roguelike, metroidvania, card_deckbuilder | - | no | soft green/white rise on the character | warm rising tone | same_trigger | 50 | cc_feedback | att_near |
| `weather_rain` | fps, tpp_action, rpg, strategy, racing, survival_horror, action_adventure, sports, sim_management, stealth, sandbox_building | open_world | no | rain sheets, splashes on surfaces | rain bed, intensity parameter, surface layer | loop_bound | 18 | cc_ambient | att_bed |
| `weather_wind` | fps, tpp_action, rpg, strategy, racing, platformer, survival_horror, action_adventure, sports, sim_management, stealth, sandbox_building | open_world | no | wind-driven particles | wind bed with gust one-shots | loop_bound | 16 | cc_ambient | att_bed |
| `weather_thunder` | fps, tpp_action, rpg, survival_horror, action_adventure, stealth, sandbox_building | open_world | no | lightning flash (light + sky) | thunder crack and roll | distance_delay | 55 | cc_world_oneshot | att_huge |
| `reload` | fps, survival_horror | - | no | none (animation carries it) | mag out / mag in / bolt, synced to anim | anim_notify | 55 | cc_weapon | att_near |
| `dry_fire` | fps, survival_horror | - | no | none | empty click | same_trigger | 60 | cc_weapon | att_near |
| `shell_casing` | fps | - | yes | ejected casing mesh particle | casing bounce per surface | same_trigger | 25 | cc_impact | att_near |
| `bullet_whiz` | fps | - | no | optional tracer | near-miss whiz past the listener | same_trigger | 58 | cc_weapon | att_near |
| `melee_swing` | tpp_action, rpg, survival_horror, action_adventure, stealth, roguelike, metroidvania, sandbox_building | - | no | weapon trail | whoosh scaled by swing speed | anim_notify | 55 | cc_weapon | att_near |
| `dodge` | tpp_action, action_adventure, roguelike, metroidvania | - | yes | short afterimage or dust burst per surface | cloth whoosh + surface scuff | same_trigger | 50 | cc_footstep | att_near |
| `block_parry` | tpp_action, rpg, action_adventure, fighting, metroidvania | - | no | spark burst; brighter for a perfect parry | metal clash; perfect parry adds a bright layer | same_trigger | 72 | cc_impact | att_mid |
| `lock_on` | tpp_action, action_adventure | - | no | target marker (UI) | soft lock tone | same_trigger | 80 | cc_ui | att_2d |
| `ability_cast` | tpp_action, rpg, action_adventure, roguelike, metroidvania, card_deckbuilder, moba | - | no | cast charge + release, element colour | charge + release, element variant | same_trigger | 68 | cc_ability | att_mid |
| `ability_impact` | tpp_action, rpg, action_adventure, roguelike, metroidvania, moba | - | yes | element burst at the target | element impact | same_trigger | 70 | cc_ability | att_mid |
| `level_up` | rpg, action_adventure, roguelike, metroidvania, moba | - | no | rising column/glow around the character | level-up fanfare (short) | same_trigger | 80 | cc_feedback | att_2d |
| `quest_update` | rpg, survival_horror, action_adventure, metroidvania, narrative_adventure, sandbox_building | - | no | UI toast animation | quest chime | same_trigger | 78 | cc_ui | att_2d |
| `item_equip` | fps, rpg, survival_horror, roguelike, sandbox_building, moba | - | no | none (UI) | equip foley per item category | same_trigger | 70 | cc_ui | att_2d |
| `unit_select` | strategy | - | no | selection ring decal | unit acknowledgement (non-verbal by default) | same_trigger | 75 | cc_ui | att_2d |
| `unit_order` | strategy | - | no | command marker at the target point | order acknowledgement | same_trigger | 76 | cc_ui | att_2d |
| `build_place` | strategy, survival_horror, sim_management, sandbox_building | - | yes | placement dust + ghost-to-solid transition | placement thud per surface | same_trigger | 55 | cc_world_oneshot | att_mid |
| `build_complete` | strategy, sim_management, sandbox_building | - | no | completion sparkle | completion sting | same_trigger | 70 | cc_feedback | att_2d |
| `resource_gather` | strategy, sim_management, sandbox_building | - | no | small resource particle toward the collector | gather tick per resource type | same_trigger | 35 | cc_world_oneshot | att_near |
| `alert_under_attack` | strategy, sim_management | - | no | minimap ping (UI) | alert horn | same_trigger | 88 | cc_stinger | att_2d |
| `vehicle_engine` | racing | - | no | exhaust heat/smoke scaled by RPM | engine loop layers by RPM and load | loop_bound | 65 | cc_vehicle_loop | att_far |
| `vehicle_skid` | racing | - | yes | tyre smoke/dust/spray per surface + skid decal | tyre squeal/scrub per surface | loop_bound | 62 | cc_vehicle_loop | att_mid |
| `vehicle_collision` | racing | - | yes | sparks/debris per surface | crash layered by impulse | same_trigger | 78 | cc_impact | att_far |
| `vehicle_boost` | racing | - | no | exhaust flame, speed lines | boost whoosh | same_trigger | 66 | cc_vehicle_loop | att_mid |
| `countdown` | racing, rhythm | - | no | UI countdown animation | 3-2-1-go beeps | same_trigger | 92 | cc_ui | att_2d |
| `lap_complete` | racing | - | no | checkpoint gate flash | lap chime | same_trigger | 82 | cc_feedback | att_2d |
| `double_jump` | platformer, action_adventure, metroidvania | - | no | air puff ring | air whoosh, higher pitch than jump | same_trigger | 42 | cc_footstep | att_near |
| `collectible` | platformer, puzzle, metroidvania | - | no | pop + sparkle | collect chime with pitch ladder on streaks | same_trigger | 48 | cc_feedback | att_2d |
| `checkpoint` | racing, platformer, action_adventure, metroidvania | - | no | flag/light activation burst | checkpoint chime | same_trigger | 70 | cc_feedback | att_2d |
| `spring_bounce` | platformer, metroidvania | - | no | spring squash puff | spring boing | same_trigger | 45 | cc_world_oneshot | att_near |
| `hazard_kill` | platformer, metroidvania | - | no | poof/dissolve | short fail sound | same_trigger | 74 | cc_feedback | att_2d |
| `horror_stinger` | survival_horror | - | no | brief light flicker or fog pulse | stinger; music and ambient ducked | sfx_lead +80 ms | 95 | cc_stinger | att_2d |
| `heartbeat` | survival_horror, stealth | - | no | subtle vignette pulse synced to beats | heartbeat loop, rate from tension | loop_bound | 40 | cc_feedback | att_2d |
| `flashlight_toggle` | fps, survival_horror, stealth | - | no | light cone on/off (light, not Niagara) | switch click | same_trigger | 55 | cc_feedback | att_near |
| `threat_detect` | fps, tpp_action, survival_horror, action_adventure, stealth | - | no | none or subtle eye glint | detection cue (low swell) | sfx_lead +50 ms | 88 | cc_stinger | att_2d |
| `craft` | rpg, survival_horror, sandbox_building | - | no | UI crafting sparkle | crafting foley per recipe type | same_trigger | 60 | cc_ui | att_2d |
| `door_creak` | rpg, survival_horror, action_adventure, stealth, narrative_adventure | - | yes | dust fall from the frame | creak per door material | same_trigger | 50 | cc_world_oneshot | att_mid |
| `mantle` | tpp_action, platformer, action_adventure, stealth, metroidvania, sandbox_building | - | yes | small dust at the hand contact | grab + effort scuff per surface | anim_notify | 40 | cc_footstep | att_near |
| `climb_grab` | action_adventure, stealth, metroidvania | - | yes | dust/chips at the grip | grip scuff per surface | anim_notify | 38 | cc_footstep | att_near |
| `puzzle_solve` | rpg, survival_horror, action_adventure, puzzle, metroidvania, narrative_adventure | - | no | mechanism glow + dust | solve sting + mechanism | same_trigger | 80 | cc_feedback | att_2d |
| `secret_found` | rpg, platformer, action_adventure, roguelike, metroidvania | - | no | reveal sparkle | secret sting | same_trigger | 82 | cc_feedback | att_2d |
| `door_open` | fps, rpg, strategy, action_adventure, stealth, roguelike, narrative_adventure | - | yes | dust from the frame | door mechanism per material | same_trigger | 48 | cc_world_oneshot | att_mid |
| `swim_splash` | rpg, survival_horror, action_adventure, metroidvania, sandbox_building | open_world | no | water splash and ripples | water entry/exit splash | same_trigger | 45 | cc_footstep | att_near |
| `special_move` | fighting | - | no | charge flash and motion trail, element colour | special whoosh plus layered impact on hit | same_trigger | 72 | cc_ability | att_mid |
| `combo_hit` | tpp_action, fighting | - | no | hit spark scaled by combo step | impact layer pitched up per combo step | same_trigger | 66 | cc_impact | att_mid |
| `round_start` | fighting | - | no | round banner (UI) | round call / bell | same_trigger | 92 | cc_ui | att_2d |
| `ko` | fighting | - | no | slow-motion flash and KO burst | heavy KO impact; music ducked | same_trigger | 94 | cc_stinger | att_2d |
| `guard_break` | fighting | - | no | shatter flash on the guard | guard crack | same_trigger | 76 | cc_impact | att_mid |
| `ball_strike` | sports | - | yes | small kick-up at contact, per surface | ball strike by power | same_trigger | 64 | cc_impact | att_mid |
| `ball_bounce` | sports | - | yes | dust / splash per surface | bounce thud per surface by speed | same_trigger | 40 | cc_impact | att_mid |
| `whistle` | sports | - | no | none | referee whistle (short / long) | same_trigger | 90 | cc_feedback | att_far |
| `score_goal` | sports | - | no | net ripple and flare | goal horn and crowd swell; music ducked | same_trigger | 93 | cc_stinger | att_2d |
| `crowd_cheer` | sports | - | no | crowd wave (crowd animation, not Niagara) | crowd reaction layer by intensity | loop_bound | 30 | cc_ambient | att_bed |
| `piece_move` | puzzle | - | no | subtle slide trail | soft slide / tick per piece material | same_trigger | 45 | cc_ui | att_2d |
| `piece_place` | puzzle | - | no | snap pulse | snap click | same_trigger | 55 | cc_ui | att_2d |
| `undo` | puzzle | - | no | rewind shimmer on the board | reverse whoosh | same_trigger | 60 | cc_ui | att_2d |
| `hint_reveal` | puzzle, narrative_adventure | - | no | highlight glow on the hint target | gentle hint chime | same_trigger | 70 | cc_feedback | att_2d |
| `level_complete` | platformer, puzzle | - | no | board celebration burst | completion jingle | same_trigger | 85 | cc_feedback | att_2d |
| `money_income` | strategy, sim_management | - | no | coin pop over the building | soft coin tick | same_trigger | 30 | cc_world_oneshot | att_near |
| `time_speed_change` | sim_management | - | no | speed icon pulse (UI) | speed tick, pitch up / down | same_trigger | 88 | cc_ui | att_2d |
| `alert_notification` | sim_management, sandbox_building | - | no | notification toast (UI) | notification ping by severity | same_trigger | 86 | cc_ui | att_2d |
| `detection_rise` | stealth | - | no | detection meter fill (UI) and guard eye glint | rising tension tone bound to the meter | loop_bound | 84 | cc_stinger | att_2d |
| `takedown` | stealth | - | no | small dust puff at the takedown | muffled struggle, no gore | anim_notify | 70 | cc_impact | att_near |
| `noise_distract` | stealth | - | yes | small debris puff at the landing point, per surface | object clatter per surface | same_trigger | 58 | cc_world_oneshot | att_far |
| `alarm_raise` | stealth | - | no | beacon lights flash | alarm siren loop; music to combat | loop_bound | 92 | cc_stinger | att_far |
| `hide_enter` | survival_horror, stealth | - | no | screen-edge vignette (post-process) | cloth rustle and muffled ambience | same_trigger | 52 | cc_feedback | att_2d |
| `run_start` | roguelike | - | no | portal flash at the spawn | run start sting | same_trigger | 86 | cc_feedback | att_2d |
| `room_clear` | roguelike | - | no | door unlock glow | room clear sting | same_trigger | 82 | cc_feedback | att_2d |
| `relic_acquire` | roguelike, card_deckbuilder | - | no | rarity-coloured burst | pickup fanfare by rarity | same_trigger | 84 | cc_feedback | att_2d |
| `meta_unlock` | roguelike, card_deckbuilder | - | no | unlock card flip (UI) | unlock chime | same_trigger | 80 | cc_ui | att_2d |
| `ability_unlock` | action_adventure, metroidvania | - | no | ability pickup burst and light column | ability fanfare; music ducked | same_trigger | 90 | cc_stinger | att_2d |
| `dash` | platformer, roguelike, metroidvania | - | no | dash streak / afterimage | dash whoosh | same_trigger | 46 | cc_footstep | att_near |
| `map_reveal` | metroidvania | open_world | no | map fog clears (UI) | map reveal tick | same_trigger | 70 | cc_ui | att_2d |
| `save_point` | metroidvania | - | no | save shrine glow | save chime | same_trigger | 80 | cc_feedback | att_near |
| `dialogue_advance` | rpg, narrative_adventure | - | no | text box advance (UI) | soft page tick | same_trigger | 85 | cc_ui | att_2d |
| `choice_select` | rpg, narrative_adventure | - | no | choice highlight (UI) | choice confirm tone | same_trigger | 88 | cc_ui | att_2d |
| `choice_consequence` | narrative_adventure | - | no | subtle screen-edge shimmer and UI note | consequence chime (distinct, low) | sfx_lead +40 ms | 86 | cc_stinger | att_2d |
| `clue_found` | survival_horror, narrative_adventure | - | no | clue glint on the object | discovery chime | same_trigger | 78 | cc_feedback | att_2d |
| `chapter_transition` | narrative_adventure | - | no | fade and title card (UI, post-process) | chapter sting | state_change | 89 | cc_stinger | att_2d |
| `note_hit` | rhythm | - | no | hit burst coloured by judgement | lane hit sound, layer by judgement | same_trigger | 95 | cc_feedback | att_2d |
| `note_miss` | rhythm | - | no | lane dim / crack | soft miss thud, never harsh | same_trigger | 94 | cc_feedback | att_2d |
| `combo_milestone` | rhythm | - | no | highway flare | combo sting on the beat | beat_quantised | 90 | cc_stinger | att_2d |
| `beat_tick` | rhythm | - | no | beat pulse on the highway | optional metronome tick | beat_quantised | 20 | cc_ui | att_2d |
| `song_complete` | rhythm | - | no | results screen burst | song end sting, then results loop | state_change | 88 | cc_stinger | att_2d |
| `block_place` | sandbox_building | - | yes | placement dust per material | place thud per material | same_trigger | 55 | cc_world_oneshot | att_mid |
| `block_break` | sandbox_building | - | yes | break debris per material | break crunch per material | same_trigger | 60 | cc_impact | att_mid |
| `tool_use` | sandbox_building | - | yes | tool impact chips per surface | tool hit per surface | anim_notify | 50 | cc_impact | att_near |
| `card_draw` | card_deckbuilder | - | no | card slide trail (UI) | card slide | same_trigger | 70 | cc_ui | att_2d |
| `card_play` | card_deckbuilder | - | no | card flare toward the target | card snap and effect cue | same_trigger | 80 | cc_feedback | att_2d |
| `card_shuffle` | card_deckbuilder | - | no | riffle animation (UI) | riffle shuffle | same_trigger | 60 | cc_ui | att_2d |
| `turn_end` | strategy, card_deckbuilder | - | no | turn banner (UI) | soft turn gong | same_trigger | 85 | cc_ui | att_2d |
| `deck_add` | card_deckbuilder | - | no | card flies into the deck | deck add chime | same_trigger | 75 | cc_ui | att_2d |
| `minion_wave_spawn` | moba | - | no | spawn portal pulse at the base, team colour | wave horn (short, distant) | same_trigger | 70 | cc_world_oneshot | att_far |
| `tower_shot` | moba | - | no | tower beam / bolt from the tower to its target, team colour | tower charge and fire | same_trigger | 72 | cc_weapon | att_far |
| `structure_destroyed` | moba | - | no | tower collapse with debris and dust | heavy collapse; music ducked | same_trigger | 92 | cc_stinger | att_far |
| `cooldown_ready` | moba | - | no | ability icon flash (UI) | soft ready tick | same_trigger | 60 | cc_ui | att_2d |
| `hero_respawn` | moba | - | no | respawn column at the fountain | respawn swell | same_trigger | 84 | cc_feedback | att_mid |
| `last_hit_gold` | moba | - | no | gold coins pop over the minion (UI) | coin clink | same_trigger | 66 | cc_feedback | att_2d |
| `poi_discover` | - | open_world | no | landmark reveal shimmer and map ping | discovery sting | sfx_lead +30 ms | 84 | cc_stinger | att_2d |
| `fast_travel` | - | open_world | no | fade-out swirl (post-process) | travel whoosh | same_trigger | 86 | cc_feedback | att_2d |
| `day_night_change` | - | open_world | no | sky transition (light, not Niagara) | ambient bed crossfade day / night | state_change | 12 | cc_ambient | att_bed |
| `player_join` | - | multiplayer_online, coop | no | spawn shimmer at the new player | join chime | same_trigger | 80 | cc_ui | att_2d |
| `player_leave` | - | multiplayer_online, coop | no | fade-out at the leaving player | leave tone | same_trigger | 78 | cc_ui | att_2d |
| `match_start` | - | multiplayer_online | no | match banner (UI) | match start horn | same_trigger | 92 | cc_stinger | att_2d |
| `match_end` | - | multiplayer_online | no | results banner (UI) | match end sting | same_trigger | 92 | cc_stinger | att_2d |
| `ping_marker` | moba | multiplayer_online, coop | no | world marker at the pinged point | ping blip | same_trigger | 82 | cc_ui | att_2d |
| `chat_notify` | - | multiplayer_online | no | chat line toast (UI) | soft chat tick | same_trigger | 70 | cc_ui | att_2d |
| `ally_down` | - | coop | no | downed marker over the ally | ally down alert | same_trigger | 90 | cc_stinger | att_2d |
| `revive` | - | coop | no | revive progress ring and rise glow | revive rising tone | same_trigger | 75 | cc_feedback | att_near |
| `shared_objective` | - | coop | no | objective marker pulse | objective update chime | same_trigger | 80 | cc_ui | att_2d |

## Genre and modifier hybrids

- **active_set:** one or more genres from genre_order plus any subset of modifier_order; a set without a genre is invalid and rejected; every rule below is a pure function of the active set and the primary genre
- **primary_genre:** the config value primary genre if it is in the active set, else the first active id in genre_order
- **precedence:** primary genre first, then the other active genres in genre_order, then the active modifiers in modifier_order
- **event_set:** base events, plus the union of the events of all active genres (genres field) and all active modifiers (modifiers field); an event id exists once (one record, one priority, one concurrency class, one bus)
- **slot_resolution:** events with genre_override_allowed=true use the variant slot <event>@<genre> of the highest-precedence active genre that lists the event and defines a variant; modifiers never define variants; otherwise, and for all other events, the shared slot <event>[.<surface>]
- **surface_resolution:** surface-dependent events use the surface of the hit physical material; missing surface id or missing slot -> the default surface slot
- **priority:** fixed per event (not per genre or modifier); voice stealing: higher priority wins, then nearer source, then newer
- **concurrency:** per event class (concurrency_classes); global cap 64 voices and 24 simultaneous Niagara bursts of the impact category
- **music:** one music controller; music_state_* use the music set of the primary genre; state changes are quantised (state_change); rhythm events on the audio clock (beat_quantised)
- **ambient_weather:** driven by biome/weather volumes, not by genre or modifier; union, never duplicated
- **ducking:** bus-based table above, independent of genres and modifiers; ui is never ducked; stinger has the highest duck authority
- **tie_break:** equal precedence cannot occur (genre_order and modifier_order are total); equal priority voices: nearer, then newer
- **verification:** never enumerate all 2^20-1 genre subsets x 8 modifier subsets; check every set of 1-3 ids over the 23 ids with every genre as primary, a seeded sample of larger sets, and the structural properties: order independence and locality (an event's slot depends only on the primary genre and the active genres that list it)

Every combination resolves to one slot per event without enumerating all sets; `tools/test_genre_catalogue.py` checks all sets of one to three ids over the 20 genres and 3 modifiers with every genre as primary, a seeded sample of larger sets, and order independence and locality.

## Asset inventory manifest

`.claude/docs/genres/effects-asset-manifest.csv` lists existing VFX, SFX, material and texture files (read-only inventory of plugin content catalogued by the studio's external test tool) with licence tag, detected type, size and the slot they could fill (`<event>[.<surface>].vfx|sfx`, `surface.<id>.material`, or `do_oceny.*` when the name gives no event). Column `cel`: `repo_szablonu_LFS` only for `wlasny_PP` or explicitly redistributable files (e.g. CC0); `tylko_projekt_gry` for everything else allowed in a game, including producer files with a valid licence (the import copies them only into the generated game project, with provenance); `tylko_testy` for `licencja_nieznana` (blocked in Shipping). Paths use `<UE_ROOT_5_7>` / `<UE_ROOT_5_8>` placeholders. Importing is the technical side's decision.
