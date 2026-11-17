---
name: plugin-fuzzylogicx-rule-authoring
description: "Designer workflow for FuzzyLogicX: choosing sets (triangle/bell), overlaps, rule coverage tables, the plugin editor widget and JSON/txt exchange with programmers. Use when designers author or tune fuzzy AI rules."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, game-designer, ai-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin FuzzyLogicX (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [FuzzyLogicX]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [systems-designer, game-designer]
  content_kinds: [config, widget, blueprint]
  engine_574: "plugin installed (5.7 port); workflow NOT ASSESSED until run"
  engine_584: "nie sprawdzone (port 5.8 zablokowany SDK)"
  trigger_keywords: ["fuzzy rules", "membership function", "fuzzy set design", "FuzzyLogicLightEditor", "AI tuning"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `FuzzyLogicX`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/FuzzyLogicX`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# FuzzyLogicX: designing fuzzy sets and rules for AI behaviour (designer workflow)

Fuzzy logic lets designers express AI judgement in words ("if health is low and enemy is near then flee"). The quality depends on set shapes, overlaps and full rule coverage. This skill gives the designer a repeatable way to build those, using the plugin's editor widget and its file export for review.

## What the plugin contains (read-only analysis)

- `Content/Editor/FuzzyLogicLightEditor` (Editor Utility Widget) with list entries, data wrappers and `BPI_` interfaces; `UFuzzyLogicFunctionLibrary::DrawBell` for previewing bell curves.
- Set shapes: `EMfType` Triangle (three parameters) and Bell; `FFuzzySet` has `Name`, `MfType`, `Params`; variables have `OperatingRange` (Min, Max) and `CrispValue`.
- Export: `ExportConfiguration(path)` writes JSON, `ExportRules(path)` writes one rule per line to a .txt under the project Content folder.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Plugin `FuzzyLogicX` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Editor widget content is part of the installed 5.7 plugin. |
| UE 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

## When to use

- A designer creates or retunes fuzzy AI behaviour.
- Playtests show AI decisions jumping or never choosing an option.

## When not to use

Code integration and packaging (`plugin-fuzzylogicx-mamdani-ai`).

## Workflow

1. For each input, sketch 3-5 sets over the range with neighbours overlapping (each point covered by 1-2 sets; no gaps).
2. Name sets so rules read as sentences and are unique across variables (HealthLow, DistanceNear, not Low/Near twice).
3. Build a coverage table: rows = sets of input A, columns = sets of input B, cell = output set; every cell needs a rule (or a written reason).
4. Write rules from the table in the grammar `IF X [AND|OR Y] THEN Z`; no NOT.
5. Export configuration JSON and rules txt and hand both to the AI programmer for review and version control.
6. Tune with a test map: sweep one input while holding the other, plot the crisp output, and remove sudden jumps by widening overlaps.

## Verify

- Coverage table with no empty cell (or a written reason).
- Sweep plots (screenshot or CSV) showing a continuous output.

## Gotchas found in the plugin

- Sets with gaps produce zero activation and erratic output at those values.
- Rule grammar allows two antecedents; a 3-input design needs rule chaining via intermediate components.
- Export paths land under the project Content folder.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- [Editor Utility Widgets (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/editor-utility-widgets-in-unreal-engine?application_version=5.7)
- [Editor Utility Widgets (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/editor-utility-widgets-in-unreal-engine?application_version=5.8)
- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/FuzzyLogicX/` (read-only; never copied into the project)

## Related skills

- `plugin-fuzzylogicx-mamdani-ai`
- `disc-ai-behavior-trees-utility-ai`
- `balance-check`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when designers author or tune fuzzy sets and rules for the FuzzyLogicX plugin. Do NOT use it for: Code integration and packaging (`plugin-fuzzylogicx-mamdani-ai`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Sketch sets per input with overlaps and no gaps, recording parameters.
3. Check set names are unique and read as sentences.
4. Fill the coverage table and write one rule per cell.
5. Export JSON and txt and get programmer review.
6. Run input sweeps in a test map and record the output curve.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); on 5.8.4 this plugin is not built (port blocked by the Windows SDK), so treat every plugin feature there as unavailable.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER leave coverage table cells empty without a written reason.
- NEVER reuse a set name across two variables.
- NEVER tune by feel alone; keep the sweep plots as evidence.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the set sketches with parameters, the coverage table, exported JSON/txt files, and sweep plots from a 5.7.4 test map.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Neighbouring sets overlap, no gaps
- [ ] Unique sentence-like set names
- [ ] Coverage table complete
- [ ] Files exported and reviewed
- [ ] Sweep output continuous

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `FuzzyLogicX` installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/_Przeniesione_z_5_5/` (port build OK, smoke 2026-11-16: modules loaded, editor reached "Engine is initialized"). This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. Editor widget content is part of the installed 5.7 plugin. |
| 5.8.4 | nie sprawdzone (port 5.8 zablokowany SDK): the plugin is not built or installed for 5.8.4 (UE 5.8 needs Windows SDK 10.0.22621 or newer). |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: the editor widget is an Editor Utility Widget; it runs only in the editor, not in cooked builds.
- 5.8.4: the plugin is not built for 5.8.4 (port blocked by the Windows SDK); before any use there, rebuild it against the 5.8.4 tree and repeat every step of this skill - a 5.7 result does not carry over.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) FuzzyLogicX tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
- [Editor Utility Widgets (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/editor-utility-widgets-in-unreal-engine?application_version=5.7)
- [Editor Utility Widgets (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/editor-utility-widgets-in-unreal-engine?application_version=5.8)
<!-- skill-contract:end -->
