# Studio Map — map specification: [Map name]

*Owner: level-designer (with world-builder, game-designer, art-director, unreal-specialist)*
*Status: [Draft / Greybox / Confirmed / Implemented in UE]*
*Related: `level-design-document.md`, `world-location-sheet.md` (place lore — from the author only), `studio-terenowe.md` (terrain)*

> **Fill rule (mandatory):**
> - Every field starts EMPTY (`—`). *Italic* text is only an instruction; replace `—` with a value, and do not remove anything.
> - An empty field = a QUESTION to the author: `python tools/ask.py find "<words>"`; if there is no answer → `python tools/ask.py ask --section <section> --question "..." --by <agent> --why "..."` and the field stays empty until an answer. Do not invent plot, lore, characters, or data from outside the project.
> - Every filled field has a confirmation: `[confirmed: <author|agent> YYYY-MM-DD, Q-<ID>]`. A value without confirmation counts as empty.
> - Before working on an asset: `python tools/toolchain.py require --agent <agent> --category <category>`; code 3 = do not start, log a GAP (`python tools/team.py gap add`) and report it to the producer.
> - Engine versions: the document must be valid for **UE 5.7.4 and UE 5.8.4**; write version differences in the "Version notes" field, and do not guess.

## 1. Map specification tree

```
Map
├── World
│   ├── type            — (linear / open / arena / battle / dungeon / special)
│   ├── size            — (m × m or km²; total area)
│   ├── style           — (keywords from the art bible)
│   └── boundary        — (what stops the player and why)
├── Terrain
│   ├── biome           — (biome list)
│   └── playable_area   — (m × m; % of the whole)
├── Gameplay
│   ├── Team A spawn           — (coordinates/area)
│   ├── Team B respawn         — (coordinates/area)
│   ├── Neutral zone           — (area, function)
│   └── Boss zone              — (area, entrance/exit)
├── Routes
│   ├── main_route       — (description, length, traversal time)
│   └── alt_route        — (description, risk/reward)
└── Environment
    ├── rocks        — (asset set, density)
    ├── vegetation   — (PCG/Foliage species, density)
    └── props        — (list, function: cover/orientation/decor)
```

## 2. Fields to fill

### 2.1 World
- **Type**: — [confirmed: ]
- **Size**: — [confirmed: ]
- **Style**: — [confirmed: ]
- **Boundary**: — *(wall, water, cliff, death zone, narrative)* [confirmed: ]

### 2.2 Terrain
- **Biome**: — [confirmed: ]
- **Playable area**: — [confirmed: ]

### 2.3 Gameplay
| Zone | Position | Size | Function | Confirmed |
|---|---|---|---|---|
| Team A spawn | — | — | — | |
| Team B respawn | — | — | — | |
| Neutral zone | — | — | — | |
| Boss zone | — | — | — | |

*Mark zones unused in a given mode "not applicable" with confirmation from the game-designer.*

### 2.4 Routes
- **main_route**: — *(length m, traversal time s at the walk/run speed from the GDD)* [confirmed: ]
- **alt_route**: — [confirmed: ]

### 2.5 Environment
- **Rocks**: — [confirmed: ]
- **Vegetation**: — [confirmed: ]
- **Props**: — [confirmed: ]

## 3. Map types — profiles

| Type | Character | Typical scale | Key risk | UE — starting point |
|---|---|---|---|---|
| **Open world** | free exploration, many goals at once | km² | emptiness between points, streaming | World Partition + Data Layers + HLOD, PCG for buildings/plants |
| **Closed arena** | combat in a limited space, repetition | 30–150 m | monotony, camera against walls | one level without WP, cover every 5–10 m, readable sightlines |
| **Battle map** | teams, front lines, zone control | 200 m – 2 km | unequal spawn chances | symmetry or balanced asymmetry, WP for large maps, A/B travel-time tests |
| **Linear world** | guided path, directed pacing | a corridor of hundreds of m – a few km | a "tube" feeling | Level Streaming/WP, sequences, save points, pacing gates |
| **Dungeon** | rooms + corridors, loop exploration | rooms 8–40 m | disorientation, backtracking | modules on a grid (for example 4 m), PCG or a hand-built kit, map/landmarks |
| **Special** | unique modes (race, puzzle, vertical) | depends on the mode | no patterns | greybox prototype before art; the game-designer completes the profile |

*Scales are orienting — the game-designer/level-designer confirms the values for the project.*

## 4. Implementation in Unreal Engine (5.7.4 / 5.8.4)
- **World Partition**: — *(enabled? cell size, loading range; often unnecessary for maps < ~1 km)* [confirmed: ]
- **Data Layers**: — *(for example Gameplay, Decor, Time_of_day, Story_stage; runtime vs editor)* [confirmed: ]
- **HLOD**: — *(HLOD layers, method: Instancing/Merged/Simplified; build locally)* [confirmed: ]
- **PCG**: — *(graphs: scatter of rocks, plants, props; seed saved; exclusion rules along routes and zones 2.3)* [confirmed: ]
- **One File Per Actor**: — *(required with WP; work with local Git + LFS)* [confirmed: ]
- **Version notes 5.7.4 vs 5.8.4**: — [confirmed: ]

### 4.1 Greybox metrics (1 uu = 1 cm)
| Element | Default value (to be confirmed) | Confirmed |
|---|---|---|
| Character height | 180 cm (capsule ~ r 34 / hh 88) | |
| Door | 100 × 210 cm (team/passage 200 cm wide) | |
| Corridor | min. 200 cm wide, 300 cm high | |
| Stair step | 15–20 cm high, 30 cm deep | |
| Low / high cover | 100 cm / 200 cm | |
| Max walkable slope | 44° (Walkable Floor Angle CMC; change only deliberately) | |
| Max step-up height (Step Height) | 45 cm | |
| Jump (height/length) | — *(from the GDD)* | |
| Car (ref.) | 450 × 180 × 150 cm | |

## 5. Tools and agents
| Task | Tool | Toolchain category | Agent |
|---|---|---|---|
| Greybox, WP, Data Layers, HLOD | Unreal Engine (Modeling Mode, WP) | other | level-designer, unreal-specialist |
| Environment scatter | PCG (UE) | other | level-designer, technical-artist |
| Modules/props | Blender | modeling | technical-artist |
| Moodboard | PureRef | concept-art | art-director |
| Terrain | see `studio-terenowe.md` | — | level-designer |

## 6. Sign-off
- [ ] Tree from section 1 complete, or "not applicable" with confirmation
- [ ] Greybox matches 4.1, main-route traversal measured
- [ ] Spawns A/B tested for balance (travel time to the neutral zone)
- [ ] WP/Data Layers/HLOD built locally with no errors
- [ ] Checked in UE 5.7.4 and 5.8.4
- [ ] Review: level-designer, game-designer, technical-director (performance)

## 7. Recipe: terrain map

*Goal: UE 5.7.4 and 5.8.4. Every step ends with a `[confirmed: ]` entry; the level-designer/technical-director confirms numeric values, do not guess.*

**Excluded (paid/cloud, we do not recommend them):** World Machine, Houdini, Adobe Firefly, Polycam, Substance.

1. **Heightmap** — min. 4K (for example 4033 × 4033), 16-bit `.raw` or `.png`. Source: UE Landscape (sculpt), Gaea free edition (licence to be checked before commercial use) or Blender (displace/sculpt + 16-bit export). Z scale computed from the height range. — [confirmed: ]
2. **Automatic Landscape Material** — layers blended by slope and height (rock on slopes, grass on flat ground, snow/gravel by height); PBR: albedo, normal, roughness (ORM). Textures: Material Maker, Krita, local ComfyUI + Flux (127.0.0.1 only). — [confirmed: ]
3. **PCG vegetation** — scatter by slope and height, density rules per biome, exclusions on player routes (spline/mask of main_route and alt_route), saved seed. — [confirmed: ]
4. **Nanite** — for rocks and plants; Nanite handles LODs. Note: Nanite foliage and World Position Offset (wind) have a cost and limits that depend on the version — check in 5.7.4 and 5.8.4, measure the WPO cost, set the WPO disable distance. — [confirmed: ]
5. **Lighting** — Lumen GI, Sky Atmosphere, Volumetric Clouds, day cycle (directional light + Sky Light real-time capture). — [confirmed: ]
6. **Navigation** — NavMesh over the whole playable area, dynamic rebuilds around destructible objects (Runtime Generation: Dynamic Modifiers Only or Dynamic — a performance decision), Nav Modifier Volumes for forbidden zones (deep water), AI tests in difficult terrain (steep slopes, dense vegetation). — [confirmed: ]
7. **Spawns** — enemy and loot spawn rules tied to the zone difficulty (`studio-map.md` 2.3); no spawn inside geometry (EQS + line/shape trace + NavMesh test); unique resources per biome — the list comes from the GDD only. — [confirmed: ]
8. **Audio and effects** — Audio Volumes with reverb per zone, ambient in MetaSounds synced to the time of day, Niagara: dust, leaves, weather fog. — [confirmed: ]
9. **Automatic profiling** — `stat unit`, `stat gpu`, Unreal Insights (local capture), bot passes looking for invisible walls and collision traps, VRAM budget. **Running UE/builds only with the project owner's consent** — the agent prepares the commands and does not start them. — [confirmed: ]
10. **Post Process Volume** — color grading (LUT), white balance, bloom, DoF; style consistency with the art bible in every biome and time of day. — [confirmed: ]

### 7.1 Sign-off: terrain map
- [ ] Heightmap ≥ 4K, 16-bit, source and licence in the register (`studio-grip.md`)
- [ ] Auto material works on slopes/heights, PBR complete
- [ ] PCG deterministic, player routes free of vegetation
- [ ] Nanite/WPO measured on both UE versions
- [ ] Day cycle, Lumen, clouds with no artifacts
- [ ] NavMesh with no holes, forbidden zones marked, AI crosses difficult terrain
- [ ] No spawns inside geometry; zone difficulty table confirmed
- [ ] Audio/Niagara match the time of day and the zone
- [ ] Profiling done with the owner's consent; budgets met
- [ ] Post process consistent; review: level-designer, technical-artist, technical-director

## Open questions
- —
