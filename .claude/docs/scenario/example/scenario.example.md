<!-- scenario_version: SV-20260101-01 -->
# Author scenario: Example

> Format example for tests and onboarding. Neutral sample content, not a game of this project.

## SC-META — Metadata
- scenario_version: SV-20260101-01
- Game title: Example
- genre_id: action_adventure
- Modifiers: none
- Linked PROJECT_TRUTH sections: none (example)
- Status: complete

## SC-PREMISE — Premise
A courier must carry a sealed letter across a flooded city before the last bridge closes.

## SC-TONE — Tone and themes
Quiet, hopeful, small acts of help. Never cynical, no gore.

## SC-CAST — Cast
| Character id | Role | One line | First scene id |
|---|---|---|---|
| courier | lead | Young courier who never opens a letter | A01.C01.S01 |
| keeper | helper | Bridge keeper who counts every crossing | A01.C02.S01 |

## SC-STRUCTURE — Structure
Two acts, three chapters, five scenes (one cut). Linear, one ending.

## A01 — The flood
The courier leaves the dry district; the turning point is the broken pier.

### A01.C01 — Departure
The courier takes the letter and finds the usual road under water.

#### A01.C01.S01 — Opening
- Status: planned
- Summary: The courier receives the sealed letter at the post office.
- Location: post office
- Characters: courier
- Player does: walk, talk, pick up the letter
- Must happen: the letter is sealed and must stay sealed
- Leads to: A01.C01.S02

#### A01.C01.S02 — Flooded street
- Status: planned
- Summary: The main street is flooded; the courier climbs over the market roofs.
- Location: market roofs
- Characters: courier
- Player does: climb, jump, balance
- Must happen: the courier loses the bicycle
- Leads to: A01.C02.S01

### A01.C02 — The pier
The broken pier forces a detour to the bridge keeper.

#### A01.C02.S01 — Broken pier
- Status: planned
- Summary: The keeper agrees to open the gate if the courier fixes the pulley.
- Location: old pier
- Characters: courier, keeper
- Player does: solve the pulley puzzle
- Must happen: the keeper tells the closing time
- Leads to: A02.C01.S01

## A02 — The last bridge
The race against the closing time.

### A02.C01 — Crossing
The courier crosses before the bridge closes.

#### A02.C01.S01 — Climax
- Status: planned
- Summary: The courier crosses the closing bridge and hands over the letter.
- Location: last bridge
- Characters: courier, keeper
- Player does: run, time the jump over the gap
- Must happen: the letter arrives sealed
- Leads to: E01

#### A02.C01.S02 — Cut example
- Status: cut

## SC-ENDINGS — Endings
- E01 — The letter arrives sealed; the city lights come on behind the courier.

## SC-OPEN — Open questions of the author
None.
