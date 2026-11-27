<!-- scenario_version: SV-DRAFT -->
# Author scenario: [Game title]

> **Author only.** This file is written and changed only by the human author.
> Agents read it and never edit it. An agent that wants a change writes a proposal
> (`.claude/docs/templates/scenario-change-proposal.md`) in its own workspace and asks the author.
> Only the author approves a version; the approval is recorded in
> `production/truth/scenario-approval.json` (new `scenario_version`, sha256, changed ids).
>
> **Whole scenario first.** No production stage starts until this whole file is complete and approved.
> Machine checks (`scenario_completeness` in `.claude/docs/scenario/scenario-pipeline.yaml`, SCN-01..SCN-12):
> every SC-* section filled; every act and chapter has text; every scene has all fields
> (Status, Summary, Location, Characters, Player does, Must happen, Leads to; a cut scene needs only `Status: cut`);
> at least one ending `- E01 — ...` reached by a `Leads to`; no open question (unchecked box) left in SC-OPEN;
> no unfinished-work markers and no bracketed template placeholders anywhere; line 1 carries the approved
> `SV-<YYYYMMDD>-<NN>` (never the draft value) and the approval record's sha256 matches the file.
>
> Ids: act `A01`, chapter `A01.C01`, scene `A01.C01.S01`. Never renumber or reuse an approved id.

## SC-META — Metadata
- scenario_version: SV-DRAFT
- Game title: [title]
- genre_id: [id from .claude/docs/genres/genres.json]
- Modifiers: [none, or modifier ids from genres.json]
- Linked PROJECT_TRUTH sections: [section names]
- Status: draft

## SC-PREMISE — Premise
[One paragraph: who, where, what is at stake.]

## SC-TONE — Tone and themes
[Tone, themes, what the game must never be.]

## SC-CAST — Cast
| Character id | Role | One line | First scene id |
|---|---|---|---|
| [char-slug] | [role] | [line] | A01.C01.S01 |

## SC-STRUCTURE — Structure
[Number of acts, chapters and scenes; how the parts connect.]

## A01 — [Act title]
[Act goal and turning point.]

### A01.C01 — [Chapter title]
[Chapter goal.]

#### A01.C01.S01 — [Scene title]
- Status: planned
- Summary: [what happens]
- Location: [location name]
- Characters: [char-slug, ...]
- Player does: [gameplay intent: verbs, systems]
- Must happen: [beats that cannot change]
- Must not happen: [hard limits]
- Leads to: [next scene id(s) or ending id]

## SC-ENDINGS — Endings
- E01 — [ending: what the player sees; reached from scene id]

## SC-OPEN — Open questions of the author
- [ ] [question the author has not decided yet; tick it ([x]) with the answer when decided]
