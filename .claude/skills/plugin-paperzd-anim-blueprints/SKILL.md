---
name: plugin-paperzd-anim-blueprints
description: "Use when a 2D game animates sprites with PaperZD: anim sources and sequences over flipbooks, PaperZDAnimInstance state machines (JumpToNode, OnTick), PaperZDCharacter/AnimationComponent, directional sequences and playback checks."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, gameplay-programmer, art-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin PaperZD (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [PaperZD]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [animation, programming]
  content_kinds: [animation, blueprint]
  engine_574: "plugin installed (2.2.4); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.2.4); workflow NOT ASSESSED until run"
  trigger_keywords: ["PaperZD", "2D animation", "flipbook", "PaperZDAnimInstance", "anim sequence", "state machine"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PaperZD`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PaperZD2e8a5df400f9V20`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PaperZD: 2D animation blueprints, sequences and state machines

PaperZD brings animation-blueprint style state machines to Paper2D flipbooks. The key decisions are the anim source, directional sequences, and keeping gameplay logic out of the anim graph.

## What the plugin contains (read-only analysis)

- `UPaperZDAnimInstance`: `JumpToNode`, `OnInit`, `OnTick`, `GetPlayer`, `GetPaperCharacter`, `OnAnimSequenceUpdated`, `OnAnimSequencePlaybackComplete`; `UPaperZDAnimPlayer` (`GetCurrentAnimSequence`, `GetPlaybackProgress`, `PausePlayback`/`ResumePlayback`).
- `UPaperZDAnimSequence` (`GetFramesPerSecond`, `GetTotalDuration`); `APaperZDCharacter::GetAnimInstance`; `UPaperZDAnimationComponent::SetAnimInstanceClass`.
- Modules `PaperZD` (runtime: Win64, Linux, Mac, Android, iOS) and `PaperZDEditor`; depends on Paper2D and Niagara.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PaperZD 2.2.4 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PaperZD2e8a5df400f9V20/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | PaperZD 2.2.4 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PaperZDf217bb713972V21/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- A Paper2D character needs more than one flipbook switch.

## When not to use

3D animation blueprints (`ue-cpp-animation-system`), notifies and overrides (`plugin-paperzd-notifies-overrides`).

## Workflow

1. Create one anim source per character and sequences per action (directional where needed).
2. Drive state machine transitions from variables set by gameplay code, not from logic inside the graph.
3. Use `JumpToNode` only for hard resets (respawn, cutscene).
4. Check frame rates and durations of every sequence against design timing.
5. Test all transitions with a debug input map.

## Verify

- Transition test log and a sequence timing table.

## Gotchas found in the plugin

- Mismatched frame rates between flipbooks make timing drift.
- Directional sequences need consistent direction sets.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PaperZD2e8a5df400f9V20/` (read-only; never copied into the project)

## Related skills

- `plugin-paperzd-notifies-overrides`
- `ue-cpp-animation-system`
- `ue-cpp-character-movement`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PaperZD animates a 2D character. Do NOT use it for: 3D animation blueprints (`ue-cpp-animation-system`), notifies and overrides (`plugin-paperzd-notifies-overrides`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Create one anim source per character and sequences per action (directional where needed).
3. Drive state machine transitions from variables set by gameplay code, not from logic inside the graph.
4. Use `JumpToNode` only for hard resets (respawn, cutscene).
5. Check frame rates and durations of every sequence against design timing.
6. Test all transitions with a debug input map.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PaperZD is installed for both pins (2.2.4 on 5.7.4, 2.2.4 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER put gameplay decisions inside the anim graph.
- NEVER mix pixel-art filtering settings across sprites.
- NEVER skip the transition test.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: transition log and timing table on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Anim source
- [ ] Variable-driven transitions
- [ ] JumpToNode use
- [ ] Timing table
- [ ] Transition test

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | PaperZD 2.2.4 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PaperZD2e8a5df400f9V20/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| 5.8.4 | PaperZD 2.2.4 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PaperZDf217bb713972V21/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: PaperZD 2.2.4.
- 5.8.4: PaperZD 2.2.4; same headers.

### 8. Sources

- Own CCGS skill, provenance `wlasny_PP` (skill_licence), source plugin(s) PaperZD tagged `licencja_nieznana`; written from a read-only analysis of the plugin sources, descriptors and asset names. No plugin text, code or asset copied.
<!-- skill-contract:end -->
