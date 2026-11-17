---
name: ue-designops-retention-kpis
description: "MUST use when retention KPIs (window, formula, source event) for a live game must be proven with a CCGS_DESIGNOPS RETAIN line. Do not invent an Unreal Analytics API or a telemetry CVar."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [live-ops-designer, analytics-engineer, producer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Written retention KPIs (D1/D7-style windows, formula, source). Complements `ue-designops-season-cadence` (content window), `ue-designops-feedback-triage` (qualitative player feedback), and `playtest-report` (one session).

# Retention KPI definitions

This skill checks a written set of retention metrics for one existing product or live window. It does not invent an engine analytics subsystem.

Each KPI needs a name already in the source, a window (for example D1 or D7 as written — do not invent a window the document does not use), a formula or definition, and a source event or log already named. A KPI without a formula or without a source is a gap.

No official player-retention service, `UAnalytics` hook, or telemetry CVar is required by this skill, and none should be invented. If the project already records an event in an existing document or tool, cite that document. Engine Insights and Unreal Insights remain performance traces, not retention KPIs.

Proof line:

`CCGS_DESIGNOPS RETAIN pin=<5.7.4|5.8.4> kpis=<int> complete=<int> unsourced=<int>`

FAIL if the line is missing, `kpis` is 0, or `complete` is less than `kpis` (every KPI must have a window, a formula, and a source).

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Written KPI sheet | available (process) | available (process) |
| Invented Unreal Analytics / retention CVar | forbidden | forbidden |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when retention KPIs for one product or live window must emit `CCGS_DESIGNOPS RETAIN`. Do NOT use it for: season calendars, battle-pass economy, qualitative feedback routing (`ue-designops-feedback-triage`), playtest write-ups (`playtest-report`), or any invented Unreal Analytics API.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing KPI sheet or live-ops document and the window or product name.
3. List each KPI already named. Record its window, formula, and source event or log. Do not add a KPI the sheet does not name, and do not invent a D1/D7 window that is not already written.
4. Count `complete` only when window, formula and source are all present. Treat Unreal Insights as out of scope unless the sheet already names it as a source, and still do not invent an analytics CVar.
5. Capture `CCGS_DESIGNOPS RETAIN`. FAIL if `kpis` is 0 or `complete` is less than `kpis`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent an Unreal Analytics class, retention subsystem, or telemetry CVar.
- NEVER treat Unreal Insights frame traces as retention KPIs.
- NEVER add a KPI or a D1/D7 window that the source document does not already use.

### 4. Definition of Done (evidence required)

- Required evidence: the KPI table (name, window, formula, source path), the counts, and a `CCGS_DESIGNOPS RETAIN pin=... kpis=... complete=... unsourced=...` line.
- FAIL if the line is missing, `kpis` is 0, any KPI is missing a window, formula or source, or an analytics API was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every KPI comes from the existing sheet
- [ ] Each KPI has a window, a formula and a source
- [ ] No Unreal Analytics API or telemetry CVar was invented
- [ ] Unreal Insights was not used as a stand-in for retention
- [ ] `CCGS_DESIGNOPS RETAIN` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Process check only. No official retention-analytics type is required. A live telemetry export was not executed in this staging pass. |
| 5.8.4 | Same process check on 5.8.4. A live telemetry export was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Do not 'fill in' D7 because D1 exists. If D7 is not written, it is not a KPI here.
- 5.8.4: Same as 5.7.4.
- Both pins: A playtest quote is not a retention formula. A season end date is not a KPI window unless the sheet says so.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- KPI sheet as indicated in the task. No invented engine analytics URL.

<!-- skill-contract:end -->
