---
licence: wlasny_PP
agent: economy-designer
zrodlo: wlasny_PP
---

# Prompts for agent `economy-designer`

Five short, repeatable prompts. One prompt does not cover the whole project.
Each prompt is tied to one existing skill (all skills are in the CCGS catalog).
The next iteration changes one verb or one scope. The result must agree
with `PROJECT_TRUTH.md`. An iteration does not add a fact. A change waits for confirmation;
the review step is before the write, not after it.

## P-economy-designer-01 — Search for deviations in existing economy formulas

- **Agent:** `economy-designer`
- **Skill:** `balance-check` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** Existing formulas, tables, or economy, progression, or reward data, indicated in the task.
- **Place:** An existing formulas or tables file indicated in the task, for example `design/registry/entities.yaml`, if that is the one indicated.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Indicate
- **Scope:** Only the indicated set of numbers: deviations, dead ends, dominant strategies, source-and-sink imbalance. Out of scope: a new currency, a new loot table, changing every system, implementation.
- **Criterion:** The report points to concrete existing values and the reason for the deviation. No number is changed in this run.
- **Large task:**
  1. Record the existing sources, sinks, and values from the indicated file. **Point criterion:** Every value has a place in the file. A missing formula is explicit.
     A failed point starts over. The next point waits.
  2. Indicate deviations, dead ends, or dominant paths only from those numbers. **Point criterion:** Every charge quotes a source value. No guesses outside the file.
     A failed point starts over. The next point waits.
  3. Propose questions for a correction, without writing new numbers into the file. **Point criterion:** The data file stays untouched until confirmation.
     A failed point starts over. The next point waits.

## P-economy-designer-02 — Determination of economy changes for one live event

- **Agent:** `economy-designer`
- **Skill:** `team-live-ops` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing description of one season or event, and existing reward formulas or tables, indicated in the task.
- **Place:** An existing event description indicated in the task, and an existing rewards file.
- **Context:** One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Collate
- **Scope:** Only the rewards and sources of the indicated event against the existing economy. Out of scope: community communication, the whole calendar, a new currency, event implementation.
- **Criterion:** The collation shows which existing event rewards fit the existing economy and where a number is missing. Nothing is added to the table without confirmation.
- **Large task:**
  1. List the rewards and sources from the event description. **Point criterion:** The list comes from the event description.
     A failed point starts over. The next point waits.
  2. Collate them with the existing economy formulas. **Point criterion:** Every reward has a state: fits / formula missing / contradictory, with a source.
     A failed point starts over. The next point waits.
  3. Record the findings for the live-ops team, without changing tables and without publication. **Point criterion:** The tables stay untouched.
     A failed point starts over. The next point waits.

## P-economy-designer-03 — Check of sources and sinks of one existing currency

- **Agent:** `economy-designer`
- **Skill:** `ue-designops-source-sink` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing source-and-sink model or an existing economy section, indicated in the task, plus currency names already present in that file.
- **Place:** An existing source-and-sink model file or economy GDD indicated in the task.
- **Context:** The result must agree with `PROJECT_TRUTH.md`. An iteration does not add a fact.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Record
- **Scope:** Only the indicated model: sources (faucets), sinks, and the window already recorded for currencies that already exist. Out of scope: a new currency (`ue-designops-currency`), new loot rows (`ue-designops-loot-datatables`), a battle-pass track, code.
- **Criterion:** The report ends with the line `CCGS_DESIGNOPS SINK` or an explicit lack of data. A currency with only a source or only a sink is a gap, unless the document already records an exception. The file is not overwritten.
- **Large task:**
  1. List from the file the existing currencies and their already named sources, sinks, and window. **Point criterion:** The list is rooted in the file. No new currency.
     A failed point starts over. The next point waits.
  2. Mark currencies that are balanced, source-only, or sink-only, according to the skill. **Point criterion:** An exception counts only when it is already recorded. No rate is invented.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_DESIGNOPS SINK` for review, without editing tables and without new loot rows. **Point criterion:** The model file stays untouched until confirmation.
     A failed point starts over. The next point waits.
## P-economy-designer-04 — Check of the loot table in a DataTable or CurveTable

- **Agent:** `economy-designer`
- **Skill:** `ue-designops-loot-datatables` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** An existing `UDataTable` asset (and optionally a `UCurveTable`) with loot or weights, indicated in the task, plus the required row names.
- **Place:** An existing loot-table asset indicated in the task, or a registry that points to that table.
- **Context:** `PROJECT_TRUTH.md` in the set directory is the only approved version of the state.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Check
- **Scope:** Only the indicated table: `UDataTable::FindRow` / `GetRowNames` and, if there is a curve, `UCurveTable::FindCurve` and `FCurveTableRowHandle::Eval`. Out of scope: a new row, a new loot subsystem, the whole RPG genre, quests, combat.
- **Criterion:** The report ends with the line `CCGS_DESIGNOPS LOOT`. Every required row has a non-empty `FindRow`. `FindSimpleCurve` is not used when `ECurveTableMode` is `RichCurves`. No new item is added.
- **Large task:**
  1. Record the row names of the indicated `UDataTable` through `GetRowNames` or from an existing table record. **Point criterion:** The list comes from the asset or from the record. No new name.
     A failed point starts over. The next point waits.
  2. Check every required row through `FindRow`. If there is a curve, record `ECurveTableMode` and do not use `FindSimpleCurve` on `RichCurves`. **Point criterion:** A missing required row is an explicit gap. Types come from the skill.
     A failed point starts over. The next point waits.
  3. Write the line `CCGS_DESIGNOPS LOOT`, without editing the table and without inventing a loot subsystem. **Point criterion:** The file and the asset stay untouched.
     A failed point starts over. The next point waits.
## P-economy-designer-05 — Comparison of the economy in two indicated documents

- **Agent:** `economy-designer`
- **Skill:** `review-all-gdds` (live)
- **Licence:** wlasny_PP
- **Engine:** 5.7.4 and 5.8.4
- **Input:** Exactly two existing documents that describe rewards, costs, or currency, indicated in the task.
- **Place:** Two existing files indicated in the task.
- **Context:** One prompt does not cover the whole project.
- **Rule:** Pins stay Unreal Engine 5.7.4 and 5.8.4. Lack of consent for a script remains lack of consent.
- **Verb:** Compare
- **Scope:** Only economic contradictions between these two documents. Out of scope: the rest of the GDD, the story, implementation, a new currency.
- **Criterion:** The report quotes pairs of sentences or numbers that exclude each other or duplicate a source and a sink. A lack of contradiction is a result too.
- **Large task:**
  1. List from both files the sentences and numbers about rewards, costs, and currency. **Point criterion:** Every item has a place in one of the two files.
     A failed point starts over. The next point waits.
  2. Compare the pairs and mark agreement, duplication, or contradiction. **Point criterion:** A contradiction requires two sources.
     A failed point starts over. The next point waits.
  3. Record the report without editing the documents. **Point criterion:** Both files stay untouched.
     A failed point starts over. The next point waits.
