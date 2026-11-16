# Character: [Name]

## Quick Reference

- **Full Name**: [Name]
- **Role in Story**: [Protagonist / Antagonist / Ally / Mentor / etc.]
- **Role in Gameplay**: [Playable / NPC / Boss / Merchant / Quest Giver / etc.]
- **First Appearance**: [Level/Area/Quest]
- **Status**: [Canon Level: Established / Provisional / Under Review]

## Concept

[One paragraph describing who this character is, what they want, and why the
player should care about them.]

## Appearance

[Physical description sufficient for the art team to create concept art.
Reference the art bible for style constraints.]

- **Build**: [Body type, height relative to player]
- **Distinguishing Features**: [What makes them visually recognizable at a distance]
- **Color Palette**: [Key colors associated with this character]
- **Costume/Armor**: [What they wear and why it makes sense for them]

## Personality

### Core Traits

- [Trait 1 -- e.g., Loyal to a fault]
- [Trait 2 -- e.g., Distrusts authority]
- [Trait 3 -- e.g., Dark sense of humor]

### Voice Profile

- **Speech Pattern**: [Formal/casual, verbose/terse, accent/dialect notes]
- **Vocabulary Level**: [Simple/educated/archaic/technical]
- **Verbal Tics**: [Any recurring phrases or speech habits]
- **Tone Reference**: [Reference character from another work, if helpful]

### Emotional Range

| Emotion | Trigger | Expression | Example Line |
|---------|---------|-----------|-------------|

## Motivation and Arc

### Primary Motivation

[What does this character want more than anything? This drives every scene.]

### Character Arc

| Phase | State | Turning Point |
|-------|-------|---------------|
| Introduction | [Who they are when the player meets them] | [What event starts their arc] |
| Development | [How they change through the middle] | [Key moment of growth/change] |
| Resolution | [Who they become by the end] | [Final transformative event] |

### Internal Conflict

[What contradictory desires or beliefs create internal tension?]

## Relationships

| Character | Relationship | Dynamic | Player Can Affect? |
|-----------|-------------|---------|-------------------|

## Gameplay Function

### What This Character Provides to the Player

- [Services: shop, training, quests, etc.]
- [Information: lore, hints, quest objectives]
- [Mechanical interactions: buffs, unlocks, gates]

### Encounter Design Notes

[If this character is fought as an enemy or boss, include combat design notes
or reference the relevant combat design document.]

## Dialogue Notes

### Topics This Character Can Discuss

- [Topic 1 -- what they know and their perspective]
- [Topic 2]

### Topics This Character Avoids or Lies About

- [Topic -- and why]

### Dialogue State Dependencies

[What game states affect this character's dialogue?]

| Game State | Dialogue Change |
|-----------|----------------|

## Lore Connections

- [Connection to world history]
- [Connection to factions]
- [Connection to locations]

## Cross-References

- **Design Doc**: [Link to relevant gameplay design]
- **Quest Doc**: [Link to quests involving this character]
- **Art Reference**: [Link to concept art or art bible section]
- **Audio Reference**: [Link to voice/theme direction]

---

# Detailed fill-in fields / Pola do wypełnienia

The sections above stay as the narrative summary; agents fill the fields below instead of free-writing.

> **Fill rule / Zasada wypełniania (mandatory):**
> - Every field starts EMPTY (`—`). The *italic* text is only the instruction; delete nothing, replace `—` with the value.
> - Empty field = ASK the author: `python tools/ask.py find "<words>"`; if no answer, `python tools/ask.py ask --section narrative --question "..." --by <agent> --why "..."` and leave the field empty until answered. Never invent, never fill from the web or from outside the project (zakaz wymyślania).
> - Every filled field records who confirmed it: `[confirmed: <author|agent> YYYY-MM-DD, Q-<ID> if any]`. A value without confirmation counts as empty.
> - Reference sources: only sources the author approved. The author's memory always wins over any web source.
> - Unknowns go to **Open questions** (with their Q-IDs), not into the fields.

## A. Identity / Tożsamość

- **Name and nicknames**: — *(all names used, who uses which)* [confirmed: ]
- **Age / date of birth**: — *()* [confirmed: ]
- **Gender / pronouns**: — *()* [confirmed: ]
- **Origin**: — *(place and background)* [confirmed: ]
- **Occupation / social position**: — *()* [confirmed: ]

## B. Appearance (measurable) / Wygląd (wymiary)

- **Height (cm)**: — *()* [confirmed: ]
- **Build / weight**: — *(body type, kg if known)* [confirmed: ]
- **Face**: — *(shape, features)* [confirmed: ]
- **Hair**: — *(colour, length, style)* [confirmed: ]
- **Eyes**: — *()* [confirmed: ]
- **Skin / marks**: — *(scars, tattoos, marks)* [confirmed: ]
- **Posture / gait**: — *(how they stand and walk)* [confirmed: ]
- **Silhouette read**: — *(what identifies them at distance)* [confirmed: ]

## C. Clothing / Ubiór

- **Default outfit**: — *(each piece, material, colour)* [confirmed: ]
- **Alternate outfits**: — *(when worn)* [confirmed: ]
- **Condition**: — *(new, worn, repaired)* [confirmed: ]

## D. Voice and speech / Głos i mowa

- **Voice**: — *(pitch, timbre, tempo)* [confirmed: ]
- **Speech register**: — *(formal, slang, dialect)* [confirmed: ]
- **Catchphrases / tics**: — *()* [confirmed: ]
- **Words they never use**: — *()* [confirmed: ]

## E. Personality / Osobowość

- **Core traits**: — *(3 max)* [confirmed: ]
- **Values**: — *()* [confirmed: ]
- **Flaws**: — *()* [confirmed: ]
- **Under stress**: — *(how they behave)* [confirmed: ]

## F. Motivation and fears / Motywacja i lęki

- **Want (external goal)**: — *()* [confirmed: ]
- **Need (internal)**: — *()* [confirmed: ]
- **Fears**: — *()* [confirmed: ]
- **Secrets**: — *()* [confirmed: ]

## G. Relationships / Relacje

- **Relationship list**: — *(name - relation - attitude, one per line)* [confirmed: ]

## H. History / Historia

- **Key past events**: — *(date - event)* [confirmed: ]
- **What the player learns, when**: — *()* [confirmed: ]

## I. Gameplay hook / Zaczep gameplayowy

- **Role in gameplay**: — *(playable, NPC, boss, vendor...)* [confirmed: ]
- **Abilities**: — *(link to GAS/ability design doc)* [confirmed: ]
- **Stats hook**: — *(attribute set / data asset name, values from design doc only)* [confirmed: ]
- **AI behaviour notes**: — *(link to AI design)* [confirmed: ]

## J. Items / Przedmioty

- **Carried items**: — *()* [confirmed: ]
- **Signature item**: — *()* [confirmed: ]

## K. Arc / Łuk postaci

- **Start state**: — *()* [confirmed: ]
- **Turning points**: — *()* [confirmed: ]
- **End state**: — *()* [confirmed: ]

## L. Never does / Czego postać nigdy nie robi

- — [confirmed: ]

## M. Animation / mocap notes / Animacja i mocap

- **Movement style**: — *()* [confirmed: ]
- **Idle behaviour**: — *()* [confirmed: ]
- **Signature gestures**: — *()* [confirmed: ]
- **Mocap actor / reference**: — *(approved by author only)* [confirmed: ]
- **Facial animation notes**: — *()* [confirmed: ]

## N. Open questions / Otwarte pytania

| Q-ID | Field | Question | Status |
|------|-------|----------|--------|
