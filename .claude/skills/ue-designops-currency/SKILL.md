---
name: ue-designops-currency
description: "MUST use when currency types (identity, cap, stack, exchange) must be proven with a CCGS_DESIGNOPS CURRENCY line. Do not invent a faucet/sink rate model or loot rows."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [economy-designer, systems-designer, live-ops-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees where this skill names an engine type, and from CCGS design-ops practice where the work is a document, calendar or process. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Currency identity, caps, stacking and exchange. Complements `ue-designops-source-sink` (rates), `ue-designops-loot-datatables` (item rows), and `ue-designops-battle-pass` (premium track cost).

# Currency types, caps and exchange

This skill checks the identity of currencies that already exist: name, soft or hard classification only if the document already uses those words, cap or stack rule, and any exchange already written. It does not compute faucet or sink rates.

Each currency needs a stable name already in the source, a cap or a written 'no cap' statement, and a stack or wallet rule already written. Exchanges need two named currencies and a rate or table that already exists (a document or an existing `UDataTable` / `FDataTableRowHandle`). Do not add a currency. Do not invent a soft/hard split if the document does not use it.

`UGameUserSettings` has no currency or wallet API — do not invent one. Persistence of wallets, if described, must cite an existing project save or document, not a guessed engine type.

Proof line:

`CCGS_DESIGNOPS CURRENCY pin=<5.7.4|5.8.4> currencies=<int> capped=<int> exchanges=<int> unsourced_fx=<int>`

FAIL if the line is missing, `currencies` is 0, a currency has neither a cap nor a written no-cap statement, or `unsourced_fx` is greater than 0.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| Written currency sheet | available (process) | available (process) |
| Optional existing `FDataTableRowHandle` for an exchange table | available | available |
| Currency fields on `UGameUserSettings` | absent — do not invent | absent — do not invent |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when currency types, caps, stack rules or exchanges must emit `CCGS_DESIGNOPS CURRENCY`. Do NOT use it for: source/sink rate models (`ue-designops-source-sink`), loot row authoring (`ue-designops-loot-datatables`), or battle-pass track structure (`ue-designops-battle-pass`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the existing currency sheet or registry, and any existing exchange table.
3. List each named currency with its cap or written no-cap statement and its stack or wallet rule. Do not add a currency and do not invent a soft/hard label the sheet does not use.
4. For each exchange, cite both currencies and the existing rate or `UDataTable` / `FDataTableRowHandle`. Do not invent a `UGameUserSettings` wallet property.
5. Capture `CCGS_DESIGNOPS CURRENCY`. FAIL if `currencies` is 0, a currency has no cap rule, or an exchange is unsourced.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen` when a visual Slate/UMG proof needs a real RHI.
- NEVER report PASS when the `CCGS_DESIGNOPS` line is missing or when a written FAIL threshold is crossed.
- NEVER invent a currency, a cap, or an exchange rate.
- NEVER invent a `UGameUserSettings` or engine wallet/currency property (no such field was found).
- NEVER write source/sink rates or loot rows here.

### 4. Definition of Done (evidence required)

- Required evidence: the sheet path, the currency table (name, cap or no-cap, stack rule), the exchange list with sources, and a `CCGS_DESIGNOPS CURRENCY pin=... currencies=... capped=... exchanges=... unsourced_fx=...` line.
- FAIL if the line is missing, `currencies` is 0, a currency has no cap or no-cap statement, an exchange is unsourced, a currency was invented, or a GameUserSettings wallet API was invented.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Every currency is already named in the sheet
- [ ] Every currency has a cap or a written no-cap statement
- [ ] Every exchange cites two named currencies and an existing rate source
- [ ] No GameUserSettings wallet API was invented
- [ ] `CCGS_DESIGNOPS CURRENCY` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `FDataTableRowHandle` is available when an exchange already uses a DataTable. `UGameUserSettings` in `GameUserSettings.h` has ApplySettings / SaveSettings / LoadSettings / resolution scale, and no currency field. A live wallet was not executed in this staging pass. |
| 5.8.4 | The same DataTable handle and the same absence of a GameUserSettings currency field were found. A live wallet was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Do not store a cap inside `SetResolutionScaleNormalized`; that API is 3D resolution, not typography or wallets.
- 5.8.4: Same as 5.7.4.
- Both pins: A faucet rate is not a cap. Soft/hard is only a label when the sheet already uses it.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17 where an engine type is named.
- Currency sheet as indicated in the task. Optional: `Engine/Source/Runtime/Engine/Classes/Engine/DataTable.h`. `Engine/Source/Runtime/Engine/Classes/GameFramework/GameUserSettings.h` (no currency fields).

<!-- skill-contract:end -->
