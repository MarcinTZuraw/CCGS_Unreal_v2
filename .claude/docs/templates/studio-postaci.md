# Studio Characters — character style guide: [Character name]

*Owner: art-director (with technical-artist, narrative-director, writer, unreal-specialist)*
*Status: [Draft / Confirmed by the author / Implemented in UE]*
*Related: `narrative-character-sheet.md` (character plot — from the author only), `art-bible.md`, `studio-grip.md` (licence register)*

A template to fill field by field. Studio Characters describes LOOK and IMPLEMENTATION of a character; biography and plot are copied only from the author's materials.

> **Fill rule (mandatory):**
> - Every field starts EMPTY (`—`). *Italic* text is only an instruction; replace `—` with a value, and do not remove anything.
> - An empty field = a QUESTION to the author: `python tools/ask.py find "<words>"`; if there is no answer → `python tools/ask.py ask --section <section> --question "..." --by <agent> --why "..."` and the field stays empty until an answer. Do not invent plot, lore, characters, or data from outside the project.
> - Every filled field has a confirmation: `[confirmed: <author|agent> YYYY-MM-DD, Q-<ID>]`. A value without confirmation counts as empty.
> - Before working on an asset: `python tools/toolchain.py require --agent <agent> --category <category>`; code 3 = do not start, log a GAP (`python tools/team.py gap add`) and report it to the producer.
> - Engine versions: the document must be valid for **UE 5.7.4 and UE 5.8.4**; write version differences in the "Version notes" field, and do not guess.

## 1. Introduction and concept

### 1.1 Record
- **Name**: — *(official name/alias)* [confirmed: ]
- **Age**: — *(years or a range; apparent age if different)* [confirmed: ]
- **Height**: — *(cm; scale basis in UE: 1 uu = 1 cm)* [confirmed: ]
- **Role**: — *(playable / NPC / enemy / boss / background)* [confirmed: ]

### 1.2 Archetype, personality, biography
- **Archetype**: — *(for example mentor, rebel — only if the author named it)* [confirmed: ]
- **Personality (3–5 traits)**: — [confirmed: ]
- **Biography (summary)**: — *(quote/pointer to the author's material; do not add to it)* [confirmed: ]

### 1.3 Leitmotif
- **Design keywords (3–7)**: — *(for example "raw", "asymmetry", "worn metal")* [confirmed: ]
- **Silhouette in one sentence**: — *(readable in black at a distance)* [confirmed: ]
- **Moodboard (PureRef)**: — *(path in the project to the .pur file)* [confirmed: ]

## 2. Visual model

### 2.1 Turnaround
| View | File (path in the project) | Pose (T/A) | Confirmed |
|---|---|---|---|
| Front | — | — | |
| Profile | — | — | |
| 3/4 | — | — | |
| Back | — | — | |

*Rule: one pose for the whole turnaround; A-pose is recommended for a UE rig (Manny/Quinn, MetaHuman), T-pose only when the source rig requires it.*

### 2.2 Proportions and scale
- **Height in heads**: — *(for example 7.5 heads)* [confirmed: ]
- **Height comparison with other characters**: — *(line-up sheet; path)* [confirmed: ]
- **Reference scale in UE**: — *(comparison with a 180 cm mannequin, a 210 cm door)* [confirmed: ]

### 2.3 Detail sheets
- **Hands / face / eyes / hair / accessories**: — *(paths to close-up sheets)* [confirmed: ]

## 3. Anatomy and geometry
- **Primary masses**: — *(dominant shapes: circle/square/triangle and what they communicate)* [confirmed: ]
- **Do**: — *(list of rules that always apply)* [confirmed: ]
- **Don't**: — *(mistakes that must not be made — for example changing proportions, symmetrizing a scar)* [confirmed: ]
- **Topology for animation**: — *(edge loops around eyes, mouth, joints; elbow/knee deformation)* [confirmed: ]

## 4. Expression

### 4.1 Basic facial expression
| Emotion | Sheet | Key features | Confirmed |
|---|---|---|---|
| Joy | — | — | |
| Sadness | — | — | |
| Anger | — | — | |
| Fear | — | — | |
| Surprise | — | — | |

- **Extreme expressions (deformation limits)**: — [confirmed: ]

### 4.2 Lip-sync visemes
| Viseme | Mouth shape | Morph/curve in UE | Confirmed |
|---|---|---|---|
| A | — | — | |
| E | — | — | |
| I | — | — | |
| O | — | — | |
| U | — | — | |
| M/P/B | — | — | |
| F/V | — | — | |
| L/Th | — | — | |
| Rest | — | — | |

*Mapping onto ARKit (52 blendshapes) — see 8.4. The author writes dialogue; Studio Characters supplies mouth shapes only.*

## 5. Poses and motion
- **Key poses — idle stance**: — [confirmed: ]
- **Key poses — walk**: — [confirmed: ]
- **Key poses — run**: — [confirmed: ]
- **Line of action (characteristic)**: — *(sketch; how the character "carries" themselves)* [confirmed: ]
- **Interaction with props**: — *(weapon/tool grip, hand sockets `hand_r`/`hand_l`)* [confirmed: ]

## 6. Color

### 6.1 Official palette
| Element | HEX | RGB (sRGB) | Notes | Confirmed |
|---|---|---|---|---|
| Skin (base) | — | — | | |
| Skin (shadow) | — | — | | |
| Hair | — | — | | |
| Eyes (iris) | — | — | | |
| Clothing 1 | — | — | | |
| Clothing 2 | — | — | | |
| Accent | — | — | | |

*HEX/RGB values are sRGB; in UE materials Base Color is an sRGB texture, vector parameters are computed linearly — the technical-artist checks the conversion.*

### 6.2 Shading and lighting
- **Shading style**: — *(realistic PBR / stylized / cel-shading)* [confirmed: ]
- **Day**: — *(reference in UE: Lumen test scene, directional + sky)* [confirmed: ]
- **Night**: — *(how the character should read in the dark; emission?)* [confirmed: ]

## 7. Outfits and variants
| Variant | Type (base/alternate/age/state) | Sheet | Material/mesh slot | Confirmed |
|---|---|---|---|---|
| Base outfit | base | — | — | |
| — | alternate | — | — | |
| — | age (for example youth) | — | — | |
| — | state (wounded) | — | — | |
| — | state (flashback) | — | — | |

*Only variants the author listed. A missing variant means no row; do not invent one.*

## 8. Implementation in Unreal Engine (5.7.4 / 5.8.4)

### 8.1 Production path
- **Source**: — *(MetaHuman Creator / MetaHuman from a mesh / own Skeletal Mesh from Blender / Daz asset)* [confirmed: ]
- **Skeleton**: — *(UE5 Manny/Quinn / MetaHuman body / own + IK Retargeter)* [confirmed: ]
- **Export**: — *(FBX from Blender: scale 1.0, Z-up→UE, Apply Transform; name `SK_<Character>`)* [confirmed: ]
- **Version notes 5.7.4 vs 5.8.4**: — *(for example MetaHuman/Mutable changes; check the release notes, do not guess)* [confirmed: ]

### 8.2 LOD and budgets
| LOD | Triangles (max) | Textures (max) | Screen (screen size) | Confirmed |
|---|---|---|---|---|
| LOD0 (hero/cutscene) | — | — | — | |
| LOD1 | — | — | — | |
| LOD2 | — | — | — | |
| LOD3 | — | — | — | |

*The technical-director and performance-analyst set budgets for the target platform; empty = a question. Nanite for a skeletal mesh only after a technical-director decision (check support in that version).*

### 8.3 Material slots
| Slot | Material/Instance | Textures (BC/N/ORM) | Confirmed |
|---|---|---|---|
| Skin | `MI_<Character>_Skin` | — | |
| Eyes | — | — | |
| Hair (groom/cards) | — | — | |
| Clothing | — | — | |

### 8.4 Face: ARKit / visemes
- **Standard**: — *(ARKit 52 blendshapes / MetaHuman Face rig / own morph targets)* [confirmed: ]
- **Viseme → curve mapping**: — *(table 4.2 + Pose Asset)* [confirmed: ]
- **Face animation source**: — *(Live Link Face locally / MetaHuman Animator / by hand; no cloud)* [confirmed: ]

### 8.5 Asset licences (required per asset)
| Asset | Source | Licence | Daz Interactive License required? | Held? | Entry in the licence register (`studio-grip.md`) |
|---|---|---|---|---|---|
| — | — | — | — *(YES for every Daz asset used in the game)* | — | — |

*Daz 3D assets in the game require an Interactive License per product. No licence = the asset does NOT go into the build; GAP to the producer.*

### 8.6 Sign-off list
- [ ] Sections 1–7 filled and confirmed by the author
- [ ] Turnaround in one pose, scale matches 2.2 (test next to a mannequin in UE)
- [ ] Topology and deformation checked in the poses from section 5
- [ ] Facial expression and visemes work (Pose Asset / ARKit curves)
- [ ] Palette matches 6.1 in day/night lighting
- [ ] LODs and budgets from 8.2 met (stat, profiler)
- [ ] Material slots match 8.3, naming `SK_/MI_/T_`
- [ ] Every asset has a licence in the register; Daz Interactive License confirmed
- [ ] Checked in UE 5.7.4 and 5.8.4
- [ ] Review: art-director (look), technical-artist (technique), producer (licences)

## 9. Tools and agents
| Task | Tool | Toolchain category | Agent |
|---|---|---|---|
| Moodboard | PureRef | concept-art | art-director |
| Concept/turnaround | ComfyUI + Flux (locally) | concept-art | art-director |
| Model, rig, retopology | Blender | modeling, animation | technical-artist |
| Textures | Material Maker, Krita | texturing | technical-artist |
| Digital character | MetaHuman (UE) | modeling | technical-artist, unreal-specialist |
| Implementation | Unreal Engine | other | unreal-specialist |

## Open questions
- — *(Q-ID, question, to whom)*
