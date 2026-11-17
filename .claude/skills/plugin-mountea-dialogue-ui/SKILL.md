---
name: plugin-mountea-dialogue-ui
description: "Use when Mountea Dialogue screens are built (5.7 only): manager CreateDialogueUI/CloseDialogueUI, option and options-container interfaces with focus index, row typewriter effect, skip widget, themes, gamepad focus and subtitles."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [ui-programmer, ux-designer, localization-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin MounteaDialogueSystem (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [MounteaDialogueSystem]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [ui/ux]
  content_kinds: [blueprint]
  engine_574: "plugin installed (3.0.4.57); workflow NOT ASSESSED until run"
  engine_584: "not available (plugin not installed for 5.8)"
  trigger_keywords: ["Mountea Dialogue UI", "dialogue widget", "options container", "typewriter", "skip", "CommonUI"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `MounteaDialogueSystem`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF6c550accbee1V9`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# Mountea Dialogue: dialogue UI widgets, options, typewriter and skip

The plugin drives UI through interfaces, so the project can supply its own CommonUI widgets. Focus, readable speed and skip are what players notice.

## What the plugin contains (read-only analysis)

- `MounteaDialogueManagerInterface`: `CreateDialogueUI`, `CloseDialogueUI`, `ExecuteWidgetCommand`, `GetDialogueWidget`; options container interface (`AddNewDialogueOptions`, `GetFocusedOptionIndex`, `ClearDialogueOptions`); row interface (`StartTypeWriterEffect`, `StopTypeWriterEffect`, `EnableTypeWriterEffect`); skip interface (`RequestShowWidget`/`RequestHideWidget`); `MounteaDialogueUIBaseInterface::ApplyTheme`.
- Modules `MounteaDialogueSystem`, `MounteaDialogueSystemEditor`, `MounteaDialogueSystemDeveloper` (Linux, Mac, Win64); depends on CommonUI. Upstream describes it as open source, but this copy has no licence file, so it stays `licencja_nieznana`. Installed for 5.7 only.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Mountea Dialogue System 3.0.4.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF6c550accbee1V9/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | not available: Mountea Dialogue System is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

## When to use

- Dialogue in a 5.7 project needs project-styled widgets.

## When not to use

graphs (`plugin-mountea-dialogue-graphs`), CommonUI basics (`ue-umg-commonui`).

## Workflow

1. Implement the plugin interfaces on project CommonUI widgets.
2. Make options focusable by gamepad and keep the focused index visible.
3. Let players set typewriter speed or turn it off; always allow skip.
4. Check long localised lines (German, Polish) for overflow.
5. Test keyboard, gamepad and mouse through a full conversation.

## Verify

- Input test log and long-text screenshots.

## Gotchas found in the plugin

- Typewriter effects can hide text from screen readers.
- Option focus lost after widget refresh.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF6c550accbee1V9/` (read-only; never copied into the project)

## Related skills

- `plugin-mountea-dialogue-graphs`
- `ue-umg-commonui`
- `ue-ui-accessibility-hud`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Mountea Dialogue UI is built. Do NOT use it for: graphs (`plugin-mountea-dialogue-graphs`), CommonUI basics (`ue-umg-commonui`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Implement the plugin interfaces on project CommonUI widgets.
3. Make options focusable by gamepad and keep the focused index visible.
4. Let players set typewriter speed or turn it off.
5. Check long localised lines (German, Polish) for overflow.
6. Test keyboard, gamepad and mouse through a full conversation.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); Mountea Dialogue System is installed for 5.7.4 only, so on 5.8.4 every plugin feature is unavailable and the result is ENV_BLOCKED.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER force a typewriter effect without a skip or speed option.
- NEVER ship options that gamepad cannot reach.
- NEVER clip localised lines.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: test log and screenshots on 5.7.4.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Interfaces implemented
- [ ] Gamepad focus
- [ ] Typewriter options
- [ ] Long text
- [ ] Input test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Mountea Dialogue System 3.0.4.57 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/MounteaF6c550accbee1V9/`. Not installed for 5.8. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | not available: Mountea Dialogue System is not installed for UE 5.8 (no folder under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace`). Report NOT ASSESSED / ENV_BLOCKED on 5.8.4; nothing from this skill may be claimed there. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: installed for 5.7 only.
- 5.8.4: not installed for 5.8.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) MounteaDialogueSystem tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
