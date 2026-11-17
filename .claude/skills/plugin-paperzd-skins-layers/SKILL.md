---
name: plugin-paperzd-skins-layers
description: "Use when 2D characters swap outfits or variants with PaperZD skins: ApplyAnimationSkinToLayer/RemoveSkinsFromLayer, registering render components and layer links on the anim player, and sprite sheet consistency rules."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, art-director, gameplay-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin PaperZD (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [PaperZD]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [animation, art]
  content_kinds: [animation, texture]
  engine_574: "plugin installed (2.2.4); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.2.4); workflow NOT ASSESSED until run"
  trigger_keywords: ["PaperZD skins", "animation layers", "ApplyAnimationSkinToLayer", "outfit", "sprite swap"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PaperZD`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PaperZD2e8a5df400f9V20`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PaperZD: animation skins and layers for outfits and variants

Skins let one state machine drive different sprite sets per layer (body, weapon, hat). It only works when every skin has matching sequences and frame counts.

## What the plugin contains (read-only analysis)

- `UPaperZDAnimInstance::ApplyAnimationSkinToLayer`, `RemoveSkinsFromLayer`; `UPaperZDAnimPlayer`: `RegisterRenderComponent`, `RegisterLayerLinks`, `ApplyAnimationSkinToLayer`.
- Modules `PaperZD` (runtime: Win64, Linux, Mac, Android, iOS) and `PaperZDEditor`; depends on Paper2D and Niagara.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PaperZD 2.2.4 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PaperZD2e8a5df400f9V20/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | PaperZD 2.2.4 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PaperZDf217bb713972V21/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Characters have outfits, weapons or colour variants as separate sprite sets.

## When not to use

base state machines (`plugin-paperzd-anim-blueprints`), material-based palette swaps (`ue-material-graph-effects`).

## Workflow

1. Define layers (body, weapon, accessory) and register render components per layer.
2. Require every skin to provide the same sequences with the same frame counts.
3. Apply skins at spawn or equip time; remove on unequip.
4. Write a check that lists missing sequences per skin.
5. Test every skin through the full state machine.

## Verify

- Missing-sequence report and a capture of skins cycling.

## Gotchas found in the plugin

- A missing sequence falls back silently.
- Layer render order must be fixed per facing direction.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PaperZD2e8a5df400f9V20/` (read-only; never copied into the project)

## Related skills

- `plugin-paperzd-anim-blueprints`
- `ue-material-graph-effects`
- `plugin-paperzd-notifies-overrides`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PaperZD skins or layers are used. Do NOT use it for: base state machines (`plugin-paperzd-anim-blueprints`), material-based palette swaps (`ue-material-graph-effects`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Define layers (body, weapon, accessory) and register render components per layer.
3. Require every skin to provide the same sequences with the same frame counts.
4. Apply skins at spawn or equip time.
5. Write a check that lists missing sequences per skin.
6. Test every skin through the full state machine.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PaperZD is installed for both pins (2.2.4 on 5.7.4, 2.2.4 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER ship skins with mismatched frame counts.
- NEVER swap skins mid-attack without a design reason.
- NEVER skip the missing-sequence check.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: report and capture on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Layers defined
- [ ] Matching sequences
- [ ] Apply/remove
- [ ] Missing check
- [ ] Full test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PaperZD 2.2.4 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PaperZD2e8a5df400f9V20/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | PaperZD 2.2.4 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PaperZDf217bb713972V21/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: same API as 5.8 copy.
- 5.8.4: same API as 5.7 copy.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PaperZD tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
