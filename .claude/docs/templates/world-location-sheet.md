# World / Location Sheet: [Name]

*Owner: world-builder (with level-designer, art-director, narrative-director)*
*Status: [Draft / Confirmed by author / Implemented]*

Fill-in template: agents fill fields, they do not free-write. Use it for a whole world or for one location; link factions to `faction-design.md` and playable spaces to `level-design-document.md`.

> **Fill rule / Zasada wypełniania (mandatory):**
> - Every field starts EMPTY (`—`). The *italic* text is only the instruction; delete nothing, replace `—` with the value.
> - Empty field = ASK the author: `python tools/ask.py find "<words>"`; if no answer, `python tools/ask.py ask --section narrative --question "..." --by <agent> --why "..."` and leave the field empty until answered. Never invent, never fill from the web or from outside the project (zakaz wymyślania).
> - Every filled field records who confirmed it: `[confirmed: <author|agent> YYYY-MM-DD, Q-<ID> if any]`. A value without confirmation counts as empty.
> - Reference sources: only sources the author approved. The author's memory always wins over any web source.
> - Unknowns go to **Open questions** (with their Q-IDs), not into the fields.

## 1. Identity / Tożsamość

- **Name**: — *(official name of the world/location)* [confirmed: ]
- **Era / period**: — *(year or range, calendar used)* [confirmed: ]
- **Place**: — *(real or fictional geography it sits in)* [confirmed: ]
- **Tone**: — *(2-3 words, e.g. mood the player should feel)* [confirmed: ]
- **Scale**: — *(room / street / district / city / region / world)* [confirmed: ]

## 2. Geography and layout / Geografia i układ

- **Terrain**: — *(flat, hills, river, coast...)* [confirmed: ]
- **Overall layout**: — *(grid, radial, organic; main axes)* [confirmed: ]
- **Size**: — *(approx. dimensions in m/km)* [confirmed: ]
- **Key landmarks**: — *(visible orientation points)* [confirmed: ]
- **Borders / edges**: — *(what stops the player and why)* [confirmed: ]
- **Map reference**: — *(path to an approved map/sketch in the project)* [confirmed: ]

## 3. Districts / Dzielnice

One block per district; copy as needed.

### District: —

- **Function**: — *(residential, industrial, market...)* [confirmed: ]
- **Social character**: — *(who lives/works here)* [confirmed: ]
- **Rule of this district**: — *(the one rule that is always true here)* [confirmed: ]
- **Density**: — *(people, traffic, buildings)* [confirmed: ]
- **Access**: — *(how one enters/leaves; restrictions)* [confirmed: ]
- **Distinct look**: — *(what tells it apart at a glance)* [confirmed: ]

## 4. Architecture (measurable) / Architektura (wymiary)

- **Street width (m)**: — *(typical carriageway width)* [confirmed: ]
- **Pavement width (m)**: — *(per side)* [confirmed: ]
- **Building heights**: — *(floors and metres, min-max)* [confirmed: ]
- **Floor height (m)**: — *(floor-to-floor)* [confirmed: ]
- **Gates / passages**: — *(width x height in m, type)* [confirmed: ]
- **Stairwells**: — *(type, width (m), lit/unlit)* [confirmed: ]
- **Doors / windows**: — *(typical dimensions in m)* [confirmed: ]
- **Courtyards / yards**: — *(size, enclosed or open)* [confirmed: ]
- **Roofs**: — *(shape, material, accessible?)* [confirmed: ]
- **Architectural style**: — *(name of the style, period)* [confirmed: ]

## 5. Materials and colours / Materiały i kolory

- **Facade materials**: — *(brick, plaster, concrete...)* [confirmed: ]
- **Ground surfaces**: — *(asphalt, cobbles, dirt...)* [confirmed: ]
- **Dominant palette**: — *(3-5 colours, hex if known)* [confirmed: ]
- **Wear / ageing**: — *(clean, weathered, damaged; where)* [confirmed: ]
- **Signage**: — *(material, script, language)* [confirmed: ]

## 6. Light, weather, time of day / Światło, pogoda, pora dnia

- **Default time of day**: — *(when it is usually seen)* [confirmed: ]
- **Season**: — *(season(s) shown)* [confirmed: ]
- **Weather**: — *(typical and allowed weather)* [confirmed: ]
- **Natural light**: — *(direction, colour, hardness)* [confirmed: ]
- **Artificial light**: — *(street lamps, windows, colour temperature)* [confirmed: ]
- **Night look**: — *(what changes after dark)* [confirmed: ]

## 7. Sounds / Dźwięki

- **Ambient bed**: — *(constant background sound)* [confirmed: ]
- **Recurring sounds**: — *(bells, trains, machines...)* [confirmed: ]
- **Human sounds**: — *(speech, language, crowd level)* [confirmed: ]
- **Silence zones**: — *(where it is quiet and why)* [confirmed: ]

## 8. Smells / Zapachy

- **Dominant smells**: — *(per area if they differ)* [confirmed: ]
- **Seasonal / time smells**: — *(what changes)* [confirmed: ]

## 9. People and daily life / Ludzie i codzienność

- **Who is here**: — *(groups, ages, professions)* [confirmed: ]
- **Clothing norms**: — *(typical dress, link to art bible)* [confirmed: ]
- **Daily rhythm**: — *(morning / day / evening / night)* [confirmed: ]
- **Typical activities**: — *(what people do in public)* [confirmed: ]
- **Etiquette / taboos**: — *(social rules)* [confirmed: ]
- **Language / dialect**: — *(what is spoken, how)* [confirmed: ]

## 10. Institutions / Instytucje

- **Authority**: — *(who rules / polices)* [confirmed: ]
- **Services**: — *(shops, health, school, transport)* [confirmed: ]
- **Religion / belief**: — *(if any)* [confirmed: ]
- **Economy**: — *(what money/trade looks like)* [confirmed: ]

## 11. Vehicles / Pojazdy

- **Vehicle types**: — *(with approximate dimensions)* [confirmed: ]
- **Traffic rules**: — *(which side, density)* [confirmed: ]
- **Parking / depots**: — *(where vehicles stand)* [confirmed: ]

## 12. Objects and props / Obiekty i rekwizyty

- **Street furniture**: — *(benches, bins, lamps, kiosks)* [confirmed: ]
- **Interior props**: — *(typical rooms and contents)* [confirmed: ]
- **Signature props**: — *(objects unique to this place)* [confirmed: ]
- **Interactive props**: — *(what the player may use)* [confirmed: ]

## 13. Rules of the world / Zasady świata

- **Physical rules**: — *(anything non-real-world)* [confirmed: ]
- **Social rules**: — *(what is allowed/forbidden)* [confirmed: ]
- **Gameplay-relevant rules**: — *(rules that systems must respect)* [confirmed: ]

## 14. History and key events / Historia i kluczowe wydarzenia

- **Timeline**: — *(date - event, one per line)* [confirmed: ]
- **Visible traces**: — *(how history shows in the space)* [confirmed: ]

## 15. Never in this world / Nigdy w tym świecie

*List things that must never appear (objects, tech, words, styles, behaviours). One per line, each confirmed.*

- — [confirmed: ]

## 16. Reference sources / Źródła referencyjne

*Only sources the author approved. Author's memory always wins over web sources. Never add a source on your own - ask.*

| Source | What it is used for | Approved by | Date |
|--------|--------------------|-------------|------|

## 17. Open questions / Otwarte pytania

*Every empty field you could not fill = one line here with its ask.py ID.*

| Q-ID | Field | Question | Status |
|------|-------|----------|--------|
