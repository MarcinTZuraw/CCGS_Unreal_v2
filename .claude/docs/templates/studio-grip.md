# Studio Grip — production process: [Project name]

*Owner: producer (with game-designer, creative-director, technical-director, release-manager)*
*Status: [Draft / Confirmed / In force]*
*Related: `game-design-document.md`, `milestone-definition.md`, `risk-register-entry.md`*

> **Fill rule (mandatory):**
> - Every field starts EMPTY (`—`). *Italic* text is only an instruction; replace `—` with a value, and do not remove anything.
> - An empty field = a QUESTION to the author: `python tools/ask.py find "<words>"`; if there is no answer → `python tools/ask.py ask --section <section> --question "..." --by <agent> --why "..."` and the field stays empty until an answer. Do not invent plot, lore, characters, or data from outside the project.
> - Every filled field has a confirmation: `[confirmed: <author|agent> YYYY-MM-DD, Q-<ID>]`. A value without confirmation counts as empty.
> - Before working on an asset: `python tools/toolchain.py require --agent <agent> --category <category>`; code 3 = do not start, log a GAP (`python tools/team.py gap add`) and report it to the producer.
> - Engine versions: the document must be valid for **UE 5.7.4 and UE 5.8.4**; write version differences in the "Version notes" field, and do not guess.

## 1. GDD — core (summary; the full document is in `game-design-document.md`)
- **Core loop**: — *(3–5 loop steps, for example explore → fight → obtain → upgrade)* [confirmed: ]
- **Primary mechanic**: — [confirmed: ]
- **Supporting mechanics**: — [confirmed: ]
- **Controls**: — *(keyboard+mouse / gamepad; mapping in Enhanced Input)* [confirmed: ]
- **Style (visual/tonal)**: — *(pointer to the art bible)* [confirmed: ]

## 2. IP and rights
- **Owner confidentiality**: the project owner's data does NOT go into the product, builds, metadata, or public documents. In documents use the phrase "project owner".
- **NDA**: — *(whether collaborators sign an NDA; who keeps the copies — outside the repository)* [confirmed: ]
- **Rights to original content (plot, dialogue)**: they belong to the author; agents do not create the plot.

### 2.1 Licence register (per asset)
| ID | Asset / data | Source | Licence | Limits (for example UE only, Daz Interactive) | Evidence (path/order number with no personal data) | Status | Checked by |
|---|---|---|---|---|---|---|---|
| L-001 | — | — | — | — | — | to be checked | |

*Status: to be checked / allowed / forbidden. An asset without status "allowed" does not go into the build. Check of external packages: `python tools/third_party_check.py` (when it applies).*

## 3. Technology
- **Engine**: Unreal Engine — supported versions **5.7.4 and 5.8.4**; version differences: — [confirmed: ]
- **Version control**: Git (+ Git LFS for `.uasset/.umap`, One File Per Actor). GitHub publish is allowed for the kit (`docs/GITHUB-PUBLISH.md`). No Perforce in the cloud. Agents do not add remotes or push unless the owner asks.
- **Backups**: local, on the disk the owner names: — [confirmed: ]
- **Content tools**: Blender, Material Maker, Krita, PureRef, ComfyUI + Flux (locally), MetaSounds (UE) — status in `production/toolchain.json` (`python tools/toolchain.py status`).

## 4. Milestones
| Milestone | Goal | Scope | Date | Definition of Done | Confirmed |
|---|---|---|---|---|---|
| Concept | — | — | — | GDD core + pillars confirmed | |
| Prototype | — | — | — | core loop playable in a greybox | |
| Vertical slice | — | — | — | one slice at target quality | |
| Alpha | — | — | — | all features, stand-in content | |
| Beta | — | — | — | content complete, fixes only | |
| Release | — | — | — | see `release-checklist-template.md` | |

### 4.1 Definition of Done (every task)
- [ ] Matches the task card and the GDD; no invented content
- [ ] Works in UE 5.7.4 and 5.8.4 (or the difference is recorded)
- [ ] No errors/warnings in the Output Log for the changed assets
- [ ] Every new asset has an entry in the licence register (2.1)
- [ ] Naming and paths match the project convention
- [ ] Commit in local Git with a description; tests pass
- [ ] Review by the named reviewer (not by the author of the change)

## Open questions
- —
