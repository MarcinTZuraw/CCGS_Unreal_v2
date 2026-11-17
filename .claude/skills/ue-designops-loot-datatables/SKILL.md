---
name: ue-designops-loot-datatables
description: "MUST use when loot or drop tables must be proven from official UDataTable / UCurveTable APIs with a CCGS_DESIGNOPS LOOT line. Do not invent a custom loot subsystem or Evaluate a RichCurves table via FindSimpleCurve."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [economy-designer, systems-designer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Loot and drop tables stored in official `UDataTable` and `UCurveTable` assets. Complements `ue-designops-source-sink` (economy rates), `ue-designops-currency` (currency types), `ue-designops-battle-pass` (pass tracks), and `balance-check` (outlier numbers).

# Loot tables as DataTables and CurveTables

This skill proves that a named loot or drop set is an official `UDataTable` (rows of `FTableRowBase`, looked up with `FindRow` / `GetAllRows` / `GetRowNames`) and, when weights or scales vary by input, an official `UCurveTable` (rows found with `FindCurve` and evaluated with `FCurveTableRowHandle::Eval`).

Verified on both 5.7.4 and 5.8.4 in `Engine/Source/Runtime/Engine/Classes/Engine/DataTable.h` and `CurveTable.h`:

- `UDataTable::FindRow<T>(FName RowName, const TCHAR* ContextString, bool bWarnIfRowMissing = true)`
- `UDataTable::GetAllRows<T>(const TCHAR* ContextString, TArray<T*>& OutRowArray)`
- `UDataTable::GetRowNames() const`
- `FDataTableRowHandle` (holds `DataTable` and `RowName`)
- `FTableRowBase`
- `UCurveTable::FindCurve(FName RowName, const FString& ContextString, bool bWarnIfNotFound = true)`
- `FCurveTableRowHandle::Eval(float XValue, const FString& ContextString) const`
- `ECurveTableMode`: `Empty`, `SimpleCurves`, `RichCurves` (`GetCurveTableMode()`)
- `UCompositeDataTable` with `ParentTables` when the project already uses a composite table

Do not call `FindSimpleCurve` when `GetCurveTableMode()` is `RichCurves`. Do not invent a C++ loot manager type, a drop CVar, or a row that is not already in the table. A required `FindRow` that returns null is a FAIL.

Proof line:

`CCGS_DESIGNOPS LOOT pin=<5.7.4|5.8.4> table=<path> rows=<int> required_found=<int> curve=<path|none> curve_mode=<Empty|SimpleCurves|RichCurves|none>`

FAIL if the line is missing, `rows` is 0, `required_found` is less than the number of required row names, a required `FindRow` is null, or `FindSimpleCurve` was used on `RichCurves`.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `UDataTable` FindRow / GetAllRows / GetRowNames, `FDataTableRowHandle`, `FTableRowBase` | available | available |
| `UCurveTable` FindCurve, `FCurveTableRowHandle::Eval`, `ECurveTableMode` | available | available |
| `UCompositeDataTable` `ParentTables` | available | available |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when loot or drop tables must be read from official `UDataTable` / `UCurveTable` assets and emit `CCGS_DESIGNOPS LOOT`. Do NOT use it for: global source/sink rates (`ue-designops-source-sink`), currency policy (`ue-designops-currency`), battle-pass tracks (`ue-designops-battle-pass`), or a generic balance pass (`balance-check`) except as a later consumer.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing `UDataTable` and optional `UCurveTable` paths, plus the required row names.
3. Confirm `UDataTable::FindRow`, `GetAllRows`, `GetRowNames` and, if a curve is named, `UCurveTable::FindCurve` and `FCurveTableRowHandle::Eval` on this pin. Record `ECurveTableMode` when a curve is used.
4. Look up every required row. Count `required_found` only on non-null `FindRow` results. If a curve is required, Eval it with a documented X and a context string. Do not add rows. Do not use `FindSimpleCurve` on `RichCurves`.
5. Capture `CCGS_DESIGNOPS LOOT`. FAIL if `rows` is 0, a required row is missing, or the wrong curve finder was used.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a loot subsystem, drop CVar, or DataTable row that is not already in the asset.
- NEVER call `FindSimpleCurve` when `GetCurveTableMode()` is `ECurveTableMode::RichCurves`.
- NEVER treat a spreadsheet outside the project as a `UDataTable` proof.

### 4. Definition of Done (evidence required)

- Required evidence: table and curve paths, `GetRowNames` / required `FindRow` results, optional `Eval` X and Y with context string, `ECurveTableMode` if any, and a `CCGS_DESIGNOPS LOOT pin=... table=... rows=... required_found=... curve=... curve_mode=...` line.
- FAIL if the line is missing, `rows` is 0, a required `FindRow` is null, `FindSimpleCurve` was used on `RichCurves`, or a loot type was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Table is an existing UDataTable (or UCompositeDataTable) cited by path
- [ ] Every required row name returned a non-null FindRow
- [ ] Curve mode was recorded before choosing FindCurve / FindSimpleCurve / FindRichCurve helpers
- [ ] No invented loot class or CVar
- [ ] `CCGS_DESIGNOPS LOOT` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UDataTable`, `FDataTableRowHandle`, `UCurveTable`, `FCurveTableRowHandle::Eval`, `ECurveTableMode` and `UCompositeDataTable` were found in the official 5.7 tree. A live cook of a game table was not executed in this staging pass. |
| 5.8.4 | The same types and methods were found in the official 5.8 tree. A live cook of a game table was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: A CSV on disk is not a FindRow proof until it is the indicated `UDataTable` asset.
- 5.8.4: Same as 5.7.4.
- Both pins: `FindSimpleCurve` on a rich-curve table logs an error in engine code; treat that as a FAIL. `AddRow` is not this skill's job.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- `Engine/Source/Runtime/Engine/Classes/Engine/DataTable.h`
- `Engine/Source/Runtime/Engine/Classes/Engine/CurveTable.h`
- `Engine/Source/Runtime/Engine/Classes/Engine/CompositeDataTable.h`

<!-- skill-contract:end -->
