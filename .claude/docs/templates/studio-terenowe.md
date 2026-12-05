# Studio Terrain — terrain workflow: [Terrain name]

*Owner: level-designer (with technical-artist, art-director, unreal-specialist)*
*Status: [Draft / Blockout / Detail / Implemented in UE]*
*Related: `studio-map.md`, `art-bible.md`, `studio-grip.md` (licence register)*

> **Fill rule (mandatory):**
> - Every field starts EMPTY (`—`). *Italic* text is only an instruction; replace `—` with a value, and do not remove anything.
> - An empty field = a QUESTION to the author: `python tools/ask.py find "<words>"`; if there is no answer → `python tools/ask.py ask --section <section> --question "..." --by <agent> --why "..."` and the field stays empty until an answer. Do not invent plot, lore, characters, or data from outside the project.
> - Every filled field has a confirmation: `[confirmed: <author|agent> YYYY-MM-DD, Q-<ID>]`. A value without confirmation counts as empty.
> - Before working on an asset: `python tools/toolchain.py require --agent <agent> --category <category>`; code 3 = do not start, log a GAP (`python tools/team.py gap add`) and report it to the producer.
> - Engine versions: the document must be valid for **UE 5.7.4 and UE 5.8.4**; write version differences in the "Version notes" field, and do not guess.

**Tool rule:** programs with no subscription and no cloud only. Excluded: World Creator, World Machine (paid), SpeedTree (replaced by PCG/Foliage), Substance (replaced by Material Maker + Krita), Miro (cloud).

## 1. Tool set
| Stage | Tool | Licence / flag | Toolchain category | Agent |
|---|---|---|---|---|
| Moodboard | PureRef | free ("pay what you want" version), local — the owner downloads it | concept-art | art-director |
| Height references | OpenTopography, Terrain.Party | **data licence to be checked per dataset** — reference only | other | level-designer |
| Heightmap generation | Gaea (free edition) | **licence to be checked before commercial use**; free-edition resolution limits | other | level-designer |
| Terrain in the engine | UE Landscape + Landmass + Water | bundled with UE | other | level-designer, unreal-specialist |
| Vegetation | UE PCG + Foliage Mode | bundled with UE | other | level-designer, technical-artist |
| Models (rocks, props) | Blender | free (GPL) | modeling | technical-artist |
| Procedural textures | Material Maker | free (MIT) — the owner downloads it if it is missing | texturing | technical-artist |
| Painting / masks | Krita | free (GPL) — the owner downloads it if it is missing | texturing | technical-artist |
| Scans | Quixel Megascans through Fab | **free only for use inside Unreal, the project owner's Epic account** | texturing | technical-artist |

## 2. Step-by-step workflow
1. **Brief and moodboard** — PureRef, file in the project: — [confirmed: ]
2. **Height reference** — source (OpenTopography/Terrain.Party), dataset, dataset licence: — [confirmed: ]. Real-world data is a reference; before use in the product, check the dataset licence and enter it in the licence register.
3. **Heightmap** — Gaea (free) or by hand in UE Landscape Sculpt; 16-bit PNG/RAW export: — [confirmed: ]
4. **Import into UE** — size matching the recommended Landscape dimensions (for example 1009, 2017, 4033 px), Z scale computed from the height range: — [confirmed: ]
5. **Landmass / Water** — rivers, lakes, ocean, roads as brushes: — [confirmed: ]
6. **Greybox and walk tests** — see section 4.
7. **Terrain material** — layers (for example grass, dirt, rock, auto slope), Runtime Virtual Texture if needed: — [confirmed: ]
8. **Vegetation and rocks** — PCG (slope, height, and route-exclusion rules) + Foliage for hand fixes: — [confirmed: ]
9. **Optimization** — Nanite for rocks, HLOD, PCG density, cull distances: — [confirmed: ]
10. **Sign-off** — section 6.

## 3. Terrain parameters
- **Terrain size (m)**: — [confirmed: ]
- **Height range (min–max m)**: — [confirmed: ]
- **Landscape resolution / components**: — [confirmed: ]
- **Biomes and their share %**: — [confirmed: ]
- **Version notes 5.7.4 vs 5.8.4**: — [confirmed: ]

## 4. Greybox — scale assets and slope limits
| Scale asset | Dimension (to be confirmed) | Purpose |
|---|---|---|
| Human | 180 cm | terrain scale readability |
| Door | 100 × 210 cm | building scale |
| Car | 450 × 180 × 150 cm | road and driveway scale |

| Limit for the player | Default value | Confirmed |
|---|---|---|
| Comfortable walking slope | ≤ 30° (comfort) | |
| Max step-up slope (Walkable Floor Angle) | 44° | |
| Slide/block zone | > 44° (mark with a color in the debug material) | |
| Step Height | 45 cm | |

*Default UE CharacterMovement values; the project confirms them in the GDD before sculpting.*

## 5. Tool register (toolchain)
Only the producer adds entries (`/toolchain-setup`); only the owner confirms login. Proposed commands:
```
python tools/toolchain.py assign --category concept-art --program "PureRef" --license free --add art-director --notes "owner downloads it; local, no cloud"
python tools/toolchain.py assign --category other --program "Gaea (free edition)" --license unknown --id gaea --add level-designer --notes "owner downloads it; licence to be checked before commercial use"
python tools/toolchain.py assign --category texturing --program "Material Maker" --license free --id material-maker --add technical-artist --notes "owner downloads it"
python tools/toolchain.py assign --category texturing --program "Krita" --license free --id krita --add technical-artist --notes "owner downloads it if it is missing"
python tools/toolchain.py assign --category texturing --program "Quixel Megascans (Fab)" --license free --id megascans --add technical-artist --notes "free only for use inside Unreal, the project owner's Epic account"
python tools/toolchain.py validate
```

## 6. Sign-off
- [ ] Every data source and asset has a licence in the register (`studio-grip.md`)
- [ ] Terrain passes the slope tests from section 4 (debug slope)
- [ ] PCG deterministic (saved seed), route and zone exclusions work
- [ ] Performance inside the technical-director budget
- [ ] Checked in UE 5.7.4 and 5.8.4
- [ ] Review: level-designer, technical-artist, art-director

## Open questions
- —
