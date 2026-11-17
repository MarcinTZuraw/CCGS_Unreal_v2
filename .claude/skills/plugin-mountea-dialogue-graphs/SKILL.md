---
name: plugin-mountea-dialogue-graphs
description: "Use when branching dialogue is built with Mountea Dialogue (5.7 only): UMounteaDialogueGraph nodes (lead, answer, delay, return-to), dialogue rows in data tables, decorators (only first time, override, send command), manager/participant components."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [narrative-director, writer, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin MounteaDialogueSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [MounteaDialogueSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [narrative, programming]
  content_kinds: [blueprint, docs]
  engine_574: "plugin installed (3.0.4.57); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["Mountea Dialogue", "dialogue graph", "decorators", "participant", "dialogue manager", "data table rows"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `MounteaDialogueSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF6c550accbee1V9`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Mountea Dialogue: dialogue graphs, participants, decorators and data-table rows

Mountea keeps dialogue in graphs with text in data tables, and puts conditions in decorators. Writers edit tables; designers wire graphs; code stays in decorators.

## What the plugin contains (read-only analysis)

- Graph nodes: `MounteaDialogueGraphNode_StartNode`, `_LeadNode`, `_AnswerNode`, `_Delay`, `_ReturnToNode`, `_CompleteNode`; `UMounteaDialogueDataTable`, `UMounteaDialogueContext`.
- Decorators (`UMounteaDialogueDecoratorBase`: `EvaluateDecorator`, `ExecuteDecorator`, `ValidateDecorator`): `_OnlyFirstTime`, `_OverrideDialogue`, `_SaveNodeAsStart`, `_SelectRandomDialogueRow`, `_SendCommand`; manager/participant interfaces (`CanStartDialogue`, `GetDialogueGraph`, `PlayParticipantVoice`, `GetTraversedPath`); `MounteaDialogueDialogueNetSync.h`.
- Modules `MounteaDialogueSystem`, `MounteaDialogueSystemEditor`, `MounteaDialogueSystemDeveloper` (Linux, Mac, Win64); depends on CommonUI. Upstream describes it as open source, but this copy has no licence file, so it stays `licencja_nieznana`. Installed for 5.7 only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Mountea Dialogue System 3.0.4.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF6c550accbee1V9/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: Mountea Dialogue System is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- A 5.7 project needs branching NPC dialogue.

## When not to use

general dialogue design (`disc-dialogue-systems`), UI widgets (`plugin-mountea-dialogue-ui`), 5.8 projects (plugin not installed there).

## Workflow

1. Keep line text in dialogue data tables with string-table-friendly keys.
2. Build graphs from start to complete nodes; use return-to nodes for loops.
3. Express conditions and side effects as decorators; validate them in the editor.
4. Save traversed paths with the game save so "only first time" survives reloads.
5. Walk every branch in a test and log the path.

## Verify

- Branch walk log and decorator validation output.

## Gotchas found in the plugin

- Traversed paths not saved make one-time lines repeat.
- Decorators that change state on evaluate break previews.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF6c550accbee1V9/` (read-only; never copied into the project)

## Related skills

- `disc-dialogue-systems`
- `plugin-mountea-dialogue-ui`
- `ue-ui-string-tables`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Mountea Dialogue graphs are authored. Do NOT use it for: general dialogue design (`disc-dialogue-systems`), UI widgets (`plugin-mountea-dialogue-ui`), 5.8 projects (plugin not installed there).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Keep line text in dialogue data tables with string-table-friendly keys.
3. Build graphs from start to complete nodes.
4. Express conditions and side effects as decorators.
5. Save traversed paths with the game save so "only first time" survives reloads.
6. Walk every branch in a test and log the path.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Mountea Dialogue System is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER hardcode dialogue text in graph nodes.
- NEVER change game state in `EvaluateDecorator`.
- NEVER use this plugin in a 5.8.4 project (not installed).
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: branch log on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Text in tables
- [ ] Graph structure
- [ ] Decorators validated
- [ ] Paths saved
- [ ] Branch walk

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Mountea Dialogue System 3.0.4.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF6c550accbee1V9/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: Mountea Dialogue System is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: Mountea Dialogue 3.0.4.57 installed.
- 5.8.4: not installed for 5.8.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) MounteaDialogueSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
