<!-- scenario_version: SV-DRAFT -->
# Author scenario: [Game title]

> **Author only.** This file is written and changed only by the human author.
> Agents read it and never edit it. An agent that wants a change writes a proposal
> (`.claude/docs/templates/scenario-change-proposal.md`) in its own workspace and asks the author.
> Only the author approves a version; the approval is recorded in
> `production/truth/scenario-approval.json` (new `scenario_version`, sha256, changed ids).
> Production order and data ownership: `.claude/docs/scenario/scenario-pipeline.yaml`.
>
> Ids: act `A01`, chapter `A01.C01`, scene `A01.C01.S01`. Never renumber or reuse an approved id;
> a cut scene keeps its id with `Status: cut`. Version format: `SV-<YYYYMMDD>-<NN>`.

## SC-META — Metadata
- scenario_version: SV-DRAFT
- Game title: [title]
- genre_id: [id from .claude/docs/genres/genres.json]
- Linked PROJECT_TRUTH sections: [section names]
- Status: draft | approved

## SC-PREMISE — Premise
[One paragraph: who, where, what is at stake.]

## SC-TONE — Tone and themes
[Tone, themes, what the game must never be.]

## SC-CAST — Cast
| Character id | Role | One line | First scene id |
|---|---|---|---|
| [char-slug] | [role] | [line] | A01.C01.S01 |

## SC-STRUCTURE — Structure
[Acts follow as level-2 headings, chapters level 3, scenes level 4.]

## A01 — [Act title]
[Act goal and turning point.]

### A01.C01 — [Chapter title]
[Chapter goal.]

#### A01.C01.S01 — [Scene title]
- Status: planned | cut
- Summary: [what happens]
- Location: [location name]
- Characters: [char-slug, ...]
- Player does: [gameplay intent: verbs, systems]
- Must happen: [beats that cannot change]
- Must not happen: [hard limits]
- Leads to: [next scene id(s)]

## SC-ENDINGS — Endings
[Ending ids E01.. and the scene ids that lead to them.]

## SC-OPEN — Open questions of the author
[Questions the author has not decided yet. Agents ask about these; they never fill them.]
