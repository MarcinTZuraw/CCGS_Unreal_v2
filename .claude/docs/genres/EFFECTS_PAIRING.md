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

| Event | Genres | Surface | VFX intent | SFX intent | Sync | Prio | Concurrency | Attenuation |
|---|---|---|---|---|---|---|---|---|
| `footstep` | all | yes | small dust/splash/snow puff per surface, only for running or landing-weight steps | surface step, 4+ random variations, pitch +-3% | anim_notify | 30 | cc_footstep | att_near |
| `jump` | all | yes | optional take-off dust per surface | cloth/effort whoosh, no voice by default | same_trigger | 35 | cc_footstep | att_near |
| `land` | all | yes | impact dust ring scaled by fall speed, per surface | surface land thud scaled by fall speed | same_trigger | 40 | cc_footstep | att_near |
| `hit` | all | yes | impact spark/chip/splash per surface; flesh uses a no-gore default | surface impact, layered transient + body | same_trigger | 60 | cc_impact | att_mid |
| `shot` | all | no | muzzle flash, light pulse, smoke wisp; no VFX for genres without weapons | fire transient + mechanical layer + distance tail | same_trigger | 70 | cc_weapon | att_far |
| `explosion` | all | no | fireball, shockwave, debris, scorch decal, light | close crack + body + debris + long tail | distance_delay | 85 | cc_explosion | att_huge |
| `pickup` | all | no | short sparkle/glint at the item, item-category colour | short positive chime, category variant | same_trigger | 45 | cc_feedback | att_2d |
| `death` | all | yes | dissolve or collapse puff, no gore by default | final hit + body fall per surface; no scream by default | same_trigger | 75 | cc_impact | att_mid |
| `ui_click` | all | no | button press state (UI animation, not Niagara) | short neutral click | same_trigger | 90 | cc_ui | att_2d |
| `ui_confirm` | all | no | confirm flash on the widget | positive confirm tone | same_trigger | 90 | cc_ui | att_2d |
| `ui_error` | all | no | shake/red pulse on the widget | soft negative buzz, never harsh | same_trigger | 90 | cc_ui | att_2d |
| `ambient` | all | no | biome particles (dust motes, leaves, snowflakes, insects) | biome bed loop + random one-shots | loop_bound | 15 | cc_ambient | att_bed |
| `music_state_explore` | all | no | none | exploration music layer | state_change | 10 | cc_music | att_2d |
| `music_state_combat` | all | no | none | combat music layer | state_change | 12 | cc_music | att_2d |
| `music_state_tension` | all | no | none | tension layer (low pulse) | state_change | 12 | cc_music | att_2d |
| `music_state_victory` | all | no | optional confetti/flare on win screen | victory sting then outro | state_change | 14 | cc_music | att_2d |
| `music_state_defeat` | all | no | optional desaturation post-process | defeat sting then silence | state_change | 14 | cc_music | att_2d |
| `damage_taken` | fps, tpp_action, rpg, survival_horror, action_adventure, platformer | no | screen-edge vignette pulse (post-process), not a Niagara system | player hurt layer, no voice by default | same_trigger | 65 | cc_feedback | att_2d |
| `heal` | fps, tpp_action, rpg, survival_horror, action_adventure | no | soft green/white rise on the character | warm rising tone | same_trigger | 50 | cc_feedback | att_near |
| `weather_rain` | fps, tpp_action, rpg, racing, survival_horror, action_adventure, strategy | no | rain sheets, splashes on surfaces | rain bed, intensity parameter, surface layer | loop_bound | 18 | cc_ambient | att_bed |
| `weather_wind` | fps, tpp_action, rpg, racing, survival_horror, action_adventure, strategy, platformer | no | wind-driven particles | wind bed with gust one-shots | loop_bound | 16 | cc_ambient | att_bed |
| `weather_thunder` | fps, tpp_action, rpg, survival_horror, action_adventure | no | lightning flash (light + sky) | thunder crack and roll | distance_delay | 55 | cc_world_oneshot | att_huge |
| `reload` | fps, survival_horror | no | none (animation carries it) | mag out / mag in / bolt, synced to anim | anim_notify | 55 | cc_weapon | att_near |
| `dry_fire` | fps, survival_horror | no | none | empty click | same_trigger | 60 | cc_weapon | att_near |
| `shell_casing` | fps | yes | ejected casing mesh particle | casing bounce per surface | same_trigger | 25 | cc_impact | att_near |
| `bullet_whiz` | fps | no | optional tracer | near-miss whiz past the listener | same_trigger | 58 | cc_weapon | att_near |
| `melee_swing` | tpp_action, action_adventure, rpg, survival_horror | no | weapon trail | whoosh scaled by swing speed | anim_notify | 55 | cc_weapon | att_near |
| `dodge` | tpp_action, action_adventure | yes | short afterimage or dust burst per surface | cloth whoosh + surface scuff | same_trigger | 50 | cc_footstep | att_near |
| `block_parry` | tpp_action, action_adventure, rpg | no | spark burst; brighter for a perfect parry | metal clash; perfect parry adds a bright layer | same_trigger | 72 | cc_impact | att_mid |
| `lock_on` | tpp_action, action_adventure | no | target marker (UI) | soft lock tone | same_trigger | 80 | cc_ui | att_2d |
| `ability_cast` | rpg, tpp_action, action_adventure | no | cast charge + release, element colour | charge + release, element variant | same_trigger | 68 | cc_ability | att_mid |
| `ability_impact` | rpg, tpp_action, action_adventure | yes | element burst at the target | element impact | same_trigger | 70 | cc_ability | att_mid |
| `level_up` | rpg, action_adventure | no | rising column/glow around the character | level-up fanfare (short) | same_trigger | 80 | cc_feedback | att_2d |
| `quest_update` | rpg, action_adventure, survival_horror | no | UI toast animation | quest chime | same_trigger | 78 | cc_ui | att_2d |
| `item_equip` | rpg, survival_horror, fps | no | none (UI) | equip foley per item category | same_trigger | 70 | cc_ui | att_2d |
| `unit_select` | strategy | no | selection ring decal | unit acknowledgement (non-verbal by default) | same_trigger | 75 | cc_ui | att_2d |
| `unit_order` | strategy | no | command marker at the target point | order acknowledgement | same_trigger | 76 | cc_ui | att_2d |
| `build_place` | strategy, survival_horror | yes | placement dust + ghost-to-solid transition | placement thud per surface | same_trigger | 55 | cc_world_oneshot | att_mid |
| `build_complete` | strategy | no | completion sparkle | completion sting | same_trigger | 70 | cc_feedback | att_2d |
| `resource_gather` | strategy | no | small resource particle toward the collector | gather tick per resource type | same_trigger | 35 | cc_world_oneshot | att_near |
| `alert_under_attack` | strategy | no | minimap ping (UI) | alert horn | same_trigger | 88 | cc_stinger | att_2d |
| `vehicle_engine` | racing | no | exhaust heat/smoke scaled by RPM | engine loop layers by RPM and load | loop_bound | 65 | cc_vehicle_loop | att_far |
| `vehicle_skid` | racing | yes | tyre smoke/dust/spray per surface + skid decal | tyre squeal/scrub per surface | loop_bound | 62 | cc_vehicle_loop | att_mid |
| `vehicle_collision` | racing | yes | sparks/debris per surface | crash layered by impulse | same_trigger | 78 | cc_impact | att_far |
| `vehicle_boost` | racing | no | exhaust flame, speed lines | boost whoosh | same_trigger | 66 | cc_vehicle_loop | att_mid |
| `countdown` | racing | no | UI countdown animation | 3-2-1-go beeps | same_trigger | 92 | cc_ui | att_2d |
| `lap_complete` | racing | no | checkpoint gate flash | lap chime | same_trigger | 82 | cc_feedback | att_2d |
| `double_jump` | platformer, action_adventure | no | air puff ring | air whoosh, higher pitch than jump | same_trigger | 42 | cc_footstep | att_near |
| `collectible` | platformer | no | pop + sparkle | collect chime with pitch ladder on streaks | same_trigger | 48 | cc_feedback | att_2d |
| `checkpoint` | platformer, action_adventure, racing | no | flag/light activation burst | checkpoint chime | same_trigger | 70 | cc_feedback | att_2d |
| `spring_bounce` | platformer | no | spring squash puff | spring boing | same_trigger | 45 | cc_world_oneshot | att_near |
| `hazard_kill` | platformer | no | poof/dissolve | short fail sound | same_trigger | 74 | cc_feedback | att_2d |
| `horror_stinger` | survival_horror | no | brief light flicker or fog pulse | stinger; music and ambient ducked | sfx_lead +80 ms | 95 | cc_stinger | att_2d |
| `heartbeat` | survival_horror | no | subtle vignette pulse synced to beats | heartbeat loop, rate from tension | loop_bound | 40 | cc_feedback | att_2d |
| `flashlight_toggle` | survival_horror, fps | no | light cone on/off (light, not Niagara) | switch click | same_trigger | 55 | cc_feedback | att_near |
| `threat_detect` | survival_horror, fps, tpp_action, action_adventure | no | none or subtle eye glint | detection cue (low swell) | sfx_lead +50 ms | 88 | cc_stinger | att_2d |
| `craft` | survival_horror, rpg | no | UI crafting sparkle | crafting foley per recipe type | same_trigger | 60 | cc_ui | att_2d |
| `door_creak` | survival_horror, action_adventure, rpg | yes | dust fall from the frame | creak per door material | same_trigger | 50 | cc_world_oneshot | att_mid |
| `mantle` | action_adventure, tpp_action, platformer | yes | small dust at the hand contact | grab + effort scuff per surface | anim_notify | 40 | cc_footstep | att_near |
| `climb_grab` | action_adventure | yes | dust/chips at the grip | grip scuff per surface | anim_notify | 38 | cc_footstep | att_near |
| `puzzle_solve` | action_adventure, rpg, survival_horror | no | mechanism glow + dust | solve sting + mechanism | same_trigger | 80 | cc_feedback | att_2d |
| `secret_found` | action_adventure, platformer, rpg | no | reveal sparkle | secret sting | same_trigger | 82 | cc_feedback | att_2d |
| `door_open` | action_adventure, rpg, strategy, fps | yes | dust from the frame | door mechanism per material | same_trigger | 48 | cc_world_oneshot | att_mid |
| `swim_splash` | action_adventure, rpg, survival_horror | no | water splash and ripples | water entry/exit splash | same_trigger | 45 | cc_footstep | att_near |

## Genre hybrids

- **active_set:** any non-empty subset of genre_order (255 combinations); every rule below is a pure function of the set and the primary genre
- **primary_genre:** the config value primary genre if it is in the active set, else the first active id in genre_order
- **precedence:** primary genre first, then the other active genres in genre_order
- **event_set:** union of the events of all active genres; an event id exists once (one record, one priority, one concurrency class, one bus)
- **slot_resolution:** events with genre_override_allowed=true use the variant slot <event>@<genre> of the highest-precedence active genre that defines a variant; otherwise, and for all other events, the shared slot <event>[.<surface>]
- **surface_resolution:** surface-dependent events use the surface of the hit physical material; missing surface id or missing slot -> the default surface slot
- **priority:** fixed per event (not per genre); voice stealing: higher priority wins, then nearer source, then newer
- **concurrency:** per event class (concurrency_classes); global cap 64 voices and 24 simultaneous Niagara bursts of the impact category
- **music:** one music controller; music_state_* use the music set of the primary genre; state changes are quantised (state_change)
- **ambient_weather:** driven by biome/weather volumes, not by genre; union, never duplicated
- **ducking:** bus-based table above, independent of genres; ui is never ducked; stinger has the highest duck authority
- **tie_break:** equal precedence cannot occur (genre_order is total); equal priority voices: nearer, then newer

The rules make every one of the 255 genre combinations resolve to one slot per event; `tools/test_genre_catalogue.py` checks this for all combinations.

## Asset inventory manifest

`.claude/docs/genres/effects-asset-manifest.csv` lists existing VFX, SFX, material and texture files (read-only inventory of plugin content catalogued by the studio's external test tool) with licence tag, detected type, size and the slot they could fill (`<event>[.<surface>].vfx|sfx`, `surface.<id>.material`, or `do_oceny.*` when the name gives no event). Column `cel`: `repo_szablonu_LFS` only for `wlasny_PP` or explicitly redistributable files (e.g. CC0); `tylko_projekt_gry` for everything else allowed in a game, including producer files with a valid licence (the import copies them only into the generated game project, with provenance); `tylko_testy` for `licencja_nieznana` (blocked in Shipping). Paths use `<UE_ROOT_5_7>` / `<UE_ROOT_5_8>` placeholders. Importing is the technical side's decision.
