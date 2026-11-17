---
name: ue-designops-source-sink
description: "MUST use when source (faucet) and sink rates for existing currencies must be proven with a CCGS_DESIGNOPS SINK line. Do not invent a currency type or a loot DataTable row."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [economy-designer, live-ops-designer, systems-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Source and sink rate model for currencies that already exist. Complements `ue-designops-currency` (what the currencies are), `ue-designops-loot-datatables` (item rows), `ue-designops-battle-pass` (pass-only economy), and `balance-check` (outliers).

# Source and sink rates

This skill checks written sources (faucets) and sinks for currencies or resources that already exist in the project documents or tables. It does not invent a currency and it does not author loot rows.

For each existing currency in the indicated model: list sources already named, sinks already named, a window (for example per hour, per day, or per session — only as written), and a unit. A currency with sources and no sink (or sinks and no source) is a gap unless the document already marks it as a special-case stock. Rates may cite a `UCurveTable` and `FCurveTableRowHandle::Eval` when that curve already exists; do not add a curve here.

Currency identity, caps, and exchange stay in `ue-designops-currency`. Item drop rows stay in `ue-designops-loot-datatables`.

Proof line:

`CCGS_DESIGNOPS SINK pin=<5.7.4|5.8.4> currencies=<int> balanced=<int> source_only=<int> sink_only=<int>`

FAIL if the line is missing, `currencies` is 0, or `source_only` or `sink_only` is greater than 0 without a written special-case exception in the source document.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Written source/sink model | available (process) | available (process) |
| Optional existing `FCurveTableRowHandle::Eval` for a named rate | available | available |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when source and sink rates for existing currencies must emit `CCGS_DESIGNOPS SINK`. Do NOT use it for: defining currency types, caps or exchanges (`ue-designops-currency`), authoring loot rows (`ue-designops-loot-datatables`), or a battle-pass track (`ue-designops-battle-pass`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing source/sink document or table, and the currency names already listed.
3. For each existing currency, list named sources, named sinks, the written window, and units. Do not add a currency.
4. Count `balanced` when both at least one source and one sink are named, or when the document already writes a special-case exception. Optional: Eval an existing rate curve with a context string. Do not add curves.
5. Capture `CCGS_DESIGNOPS SINK`. FAIL if `currencies` is 0, or if a currency is source-only or sink-only without a written exception.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a currency, a faucet, a sink, or a rate curve.
- NEVER author `UDataTable` loot rows or a new currency cap here.
- NEVER treat a battle-pass XP curve as a global sink unless the model already names it as one.

### 4. Definition of Done (evidence required)

- Required evidence: the model path, the per-currency table (sources, sinks, window, units, exception if any), optional Eval notes, and a `CCGS_DESIGNOPS SINK pin=... currencies=... balanced=... source_only=... sink_only=...` line.
- FAIL if the line is missing, `currencies` is 0, a currency is source-only or sink-only without a written exception, or a currency/rate was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every currency comes from the existing model
- [ ] Each currency has sources and sinks, or a written special-case exception
- [ ] Windows and units are those already written
- [ ] No loot row or currency type was authored
- [ ] `CCGS_DESIGNOPS SINK` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Process check, with optional use of `FCurveTableRowHandle::Eval` already verified on this pin. A live economy simulation was not executed in this staging pass. |
| 5.8.4 | Same process and the same optional Eval API on 5.8.4. A live economy simulation was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A cap is not a sink. Caps belong to `ue-designops-currency` unless the model already lists the cap as a sink event.
- 5.8.4: Same as 5.7.4.
- Both pins: Do not invent an 'implicit gold sink' to make `balanced` rise.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- Source/sink model as indicated in the task. Optional: `Engine/Source/Runtime/Engine/Classes/Engine/CurveTable.h`.

<!-- skill-contract:end -->
