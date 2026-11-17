---
name: ue-ui-string-tables
description: "MUST use when player-facing UI text is authored in FText or UStringTable assets and a CCGS_UI STRINGS line is required. Complements localize and ue-ui-localization-gather; do not use it to run gather commandlets or to invent translations."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [writer, localization-lead, ui-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (UMG, Slate, SlateCore, CommonUI, ModelViewViewModel, localization commandlets, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Writer (player-facing UI FText and string tables, no hardcoded strings). Complements `localize` (pipeline) and `ue-ui-localization-gather` (Dashboard / GatherText execution).

# UI string tables and FText authoring

Writers own the source strings. This skill is the authoring pass for widget text: every player-facing string in UMG or CommonUI is an `FText` backed by a `UStringTable` (`FText::FromStringTable`) or by a compiled `LOCTEXT` / `NSLOCTEXT` namespace, never a literal `FText::FromString` or raw `FString` drawn on screen.

Official types on both pins: `UStringTable`, `FText::FromStringTable` (`KismetTextLibrary.cpp`), `LOCTEXT`, `NSLOCTEXT`. Widget blueprints go through `UWidgetBlueprint` / `UWidgetBlueprintGeneratedClass`. Accessible text (`AccessibleText`) is also `FText` and must follow the same rule.

Do not run gather commandlets here (`ue-ui-localization-gather`) and do not perform cultural review, string freeze, VO or RTL (`localize`).

If an editor host is used on 5.7.4, pass `-RenderOffScreen` and never `-nullrhi`. A count-only audit that does not launch the editor may skip the host flags; say so in the evidence.

Proof line:

`CCGS_UI STRINGS pin=<5.7.4|5.8.4> tables=<int> widgets=<int> hardcoded=<int>`

FAIL if the line is missing, if `tables` is 0, if `widgets` is 0, or if `hardcoded` is greater than 0.

| Type | 5.7.4 | 5.8.4 |
|---|---|---|
| `UStringTable`, `FText::FromStringTable`, `LOCTEXT`, `NSLOCTEXT` | available | available |
| `UWidgetBlueprint` / `UWidgetBlueprintGeneratedClass` | available | available |


<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when player-facing UI text is authored in `FText` or `UStringTable` assets and must emit `CCGS_UI STRINGS`. Do NOT use it for: running GatherText or the Localization Dashboard (`ue-ui-localization-gather`), or the studio localization pipeline (`localize`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the widget set, the string-table assets, and the namespaces that must own player-facing text.
3. Confirm `UStringTable` and `FText::FromStringTable` (or `LOCTEXT` / `NSLOCTEXT`) on this pin. Plan every player-facing widget string, including `AccessibleText`, against a table or compiled loc namespace.
4. After a lock and "May I write this to [paths]?", replace hardcoded `FText::FromString` / raw on-screen `FString` with table-backed or `LOCTEXT` text. If an editor host is used on 5.7.4, pass `-RenderOffScreen` and never `-nullrhi`.
5. Capture `CCGS_UI STRINGS`. FAIL if `tables` is 0, if `widgets` is 0, or if `hardcoded` is greater than 0.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER report PASS when the `CCGS_UI` line is missing or when a written FAIL threshold is crossed.
- NEVER leave a player-facing widget string as `FText::FromString` or a raw `FString` and report PASS.
- NEVER run gather commandlets from this skill; hand that to `ue-ui-localization-gather`.
- NEVER invent a translation; source strings only, in the project's namespace.

### 4. Definition of Done (evidence required)

- Required evidence: the string-table paths, the widget count, the hardcoded remainder, and a `CCGS_UI STRINGS pin=... tables=... widgets=... hardcoded=...` line.
- FAIL if the line is missing, `tables` is 0, `widgets` is 0, or `hardcoded` is greater than 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] At least one `UStringTable` (or compiled `LOCTEXT` / `NSLOCTEXT` namespace) is in use
- [ ] Player-facing widget text, including `AccessibleText`, is `FText`
- [ ] `hardcoded` is 0
- [ ] Gather commandlets were not run from this skill
- [ ] If an editor host ran on 5.7.4, it used `-RenderOffScreen` (no `-nullrhi`)
- [ ] `CCGS_UI STRINGS` is present

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `UStringTable`, `FText::FromStringTable`, `LOCTEXT` and `NSLOCTEXT` were found. A live string-table audit was not executed in this staging pass. |
| 5.8.4 | The same string-table and FText types are present. A live string-table audit was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a widget default of `FText::FromString("OK")` will gather poorly and fails this line even if the menu looks finished.
- 5.8.4: the same rule applies; do not invent a 5.8-only string-table type.
- Both pins: a green `localize` status report is not a `CCGS_UI STRINGS` count.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Engine/Private/KismetTextLibrary.cpp` (`FText::FromStringTable`), `UStringTable`, `Engine/Source/Runtime/UMG` widget generated classes.

<!-- skill-contract:end -->
