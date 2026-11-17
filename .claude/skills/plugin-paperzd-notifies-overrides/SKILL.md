---
name: plugin-paperzd-notifies-overrides
description: "Use when 2D actions need timed events or one-off clips: PaperZDAnimNotify/NotifyState (OnReceiveNotify, begin/tick/end), animation overrides (StopAllAnimationOverrides, StopAnimationOverrideByGroup), hit frames and sound sync."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [gameplay-programmer, technical-artist, sound-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
source: "analysis of plugin PaperZD (licencja_nieznana) installed for UE 5.7; text written from scratch"
license: "wlasny_PP"
metadata:
  source_plugins: [PaperZD]
  plugin_licence: licencja_nieznana
  skill_licence: wlasny_PP
  roles: [animation, audio]
  content_kinds: [animation, blueprint]
  engine_574: "plugin installed (2.2.4); workflow NOT ASSESSED until run"
  engine_584: "plugin installed (2.2.4); workflow NOT ASSESSED until run"
  trigger_keywords: ["PaperZD notify", "anim notify state", "animation override", "attack animation", "footstep"]
  stream: skille-wtyczek-20261117
---

> **Źródło / Source:** own CCGS skill (`wlasny_PP`), stream "skille z wtyczek 5.7" (2026-11-17). Source plugin(s): `PaperZD`, read-only analysis of `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PaperZD2e8a5df400f9V20`. The source plugin is tagged `licencja_nieznana`: it may be used only for learning and tests, never in P.P. or anything sold. This skill is our own text (`wlasny_PP`), written from scratch after reading how the plugin works; no plugin code, documentation text or asset was copied or translated line by line.
> **Pin:** Unreal Engine 5.7.4 and 5.8.4 (per-pin status below)

# PaperZD: notifies, notify states and animation overrides for actions

Attacks, footsteps and effects hang off notifies. Overrides play a one-off clip over the state machine; both need clean ends so characters never get stuck.

## What the plugin contains (read-only analysis)

- `UPaperZDAnimNotify::OnReceiveNotify`, `UPaperZDAnimNotifyState` (`OnNotifyBegin`, `OnNotifyTick`, `OnNotifyEnd`); `UPaperZDAnimInstance`: `StopAllAnimationOverrides`, `StopAnimationOverrideByGroup`, `OnAnimSequencePlaybackComplete`.
- Modules `PaperZD` (runtime: Win64, Linux, Mac, Android, iOS) and `PaperZDEditor`; depends on Paper2D and Niagara.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | PaperZD 2.2.4 installed for 5.7 under `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PaperZD2e8a5df400f9V20/`. This workflow has not been run in a project yet, so its result stays NOT ASSESSED until the evidence in section 4 exists. |
| UE 5.8.4 | PaperZD 2.2.4 installed for 5.8 under `<UE_ROOT_5_8>/Engine/Plugins/Marketplace/PaperZDf217bb713972V21/`. Public header list identical to the 5.7 copy (compared 2026-11-17). Workflow NOT ASSESSED until run on 5.8.4. |

## When to use

- Attacks, hit frames, footsteps or VFX must sync with 2D animation.

## When not to use

state machines (`plugin-paperzd-anim-blueprints`), 3D montages (`ue-cpp-animation-system`).

## Workflow

1. Mark hit frames with notifies and enable hitboxes only within a notify state.
2. Play attacks as overrides and handle completion and interruption.
3. Stop all overrides on death, stun or cutscene start.
4. Sync footstep sounds and VFX by notify, not timers.
5. Test interrupting every action mid-way.

## Verify

- Interrupt test log: no stuck states or lingering hitboxes.

## Gotchas found in the plugin

- Notify states may not end if the sequence is interrupted; handle cleanup.
- Timers drift from animation under time dilation.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence from section 4 of the contract.

## References

- Plugin descriptor and sources: `<UE_ROOT_5_7>/Engine/Plugins/Marketplace/PaperZD2e8a5df400f9V20/` (read-only; never copied into the project)

## Related skills

- `plugin-paperzd-anim-blueprints`
- `ue-audio-concurrency-voices`
- `ue-cpp-gameplay-tags-messaging`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when PaperZD notifies or overrides are used. Do NOT use it for: state machines (`plugin-paperzd-anim-blueprints`), 3D montages (`ue-cpp-animation-system`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Mark hit frames with notifies and enable hitboxes only within a notify state.
3. Play attacks as overrides and handle completion and interruption.
4. Stop all overrides on death, stun or cutscene start.
5. Sync footstep sounds and VFX by notify, not timers.
6. Test interrupting every action mid-way.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); PaperZD is installed for both pins (2.2.4 on 5.7.4, 2.2.4 on 5.8.4), so check the version folder of the active pin before citing a name.
- NEVER guess a function, class, CVar, asset or file name: cite the plugin source path, the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER copy, translate line by line or ship plugin code, docs text or `.uasset` files in P.P. or a sold build: the plugin is `licencja_nieznana` (learning and tests only); write our own implementation from scratch and tag it `wlasny_PP`.
- NEVER leave hitboxes enabled outside a notify state.
- NEVER use timers to sync with animation frames.
- NEVER skip interruption tests.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: interrupt test log on the active pin.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Hit notifies
- [ ] Overrides handled
- [ ] Stop on state change
- [ ] Sound/VFX sync
- [ ] Interrupt test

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
