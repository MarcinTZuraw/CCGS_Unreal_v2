---
name: ue-sequencer-anim-tools
description: "Sequencer tooling: Sequence Validator (5.7 Experimental), Ease Curve plugin (Beta), Selection Sets, Constraint window; 5.8 linked selection, Simple View, AutoBake. MUST use when animation is authored in Sequencer with its animation tools."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [technical-artist, game-designer, sound-designer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** technical-artist, game-designer, sound-designer
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Sequencer and animation-mode tools (5.7/5.8)

> **Runner:** `python tools/ue_run.py` wraps these engine commands (`new`, `build`, `python`, `test`, `package`, `launch`, `shot`, `mcp`) with the pin from `project.yaml`, `-RenderOffScreen -muteaudio` (never `-nullrhi`), a timeout and a PASS/FAIL/ENV_BLOCKED verdict. Use it first; the raw commands below are the reference it runs.

Cinematic and gameplay-sequence authoring got validation, faster animator UX and mixing tools.

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Sequence Validator Experimental; Ease Curve Beta; Selection Sets; Animation Mode consolidation. |
| UE 5.8.4 | Linked selection/filters, Simple View, AutoBake, Animation Mixing (Experimental), Control Bus tracks. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `SequenceValidator` | Sequence Validator | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |
| `EaseCurveTool` | Ease Curve Tool | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- QA of cinematics before render or ship; animator workflow setup.

## When not to use

Rendering output -> `ue-movie-render-graph`.

## Workflow

1. Sequence Validator: queue sequences + hierarchies; checks sections outside camera cut/playback range, unassigned bindings/assets, non-whole-frame starts/ends; navigate to issues.
2. Ease Curve tool presets in Sequencer, Curve Editor and UMG (plugin Ease Curve Tool).
3. 5.7 Constraint window (Constraints, Space Switching, Snapper) with Current Frame / From Start / Infinite modes; Selection Sets.
4. 5.8: selection synced across Viewport, Sequencer, Curve Editor (Link icon); Simple View (Ctrl+Backspace); Configure AutoBake to swap baked vs live Control Rig; Animation Mixer layers/masks/transitions (Experimental).
5. 5.8 audio: Control Bus and Control Bus Mix tracks; MRQ submix selection for audio export.

## Verify

- Run the Sequence Validator on every shot before `/release-checklist` or a render; attach results.

## Gotchas

- Validator is Experimental in 5.7 - treat it as an aid, not a gate.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [UE 5.7 release notes - Sequence Validator](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#sequencevalidator(experimental))
- [UE 5.8 release notes - Simple View](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#simpleviewforsequencer)
- [UE 5.8 release notes - Animation Mixing](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#animationmixinginsequencer(experimental))

## Related skills

- `ue-movie-render-graph`
- `ue-control-rig-physics`
- `ue-audio-insights`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when animation is authored in Sequencer with its animation tools. Do NOT use it for: Rendering output -> `ue-movie-render-graph`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Sequence Validator: queue sequences + hierarchies; checks sections outside camera cut/playback range, unassigned bindings/assets, non-whole-frame ...
3. Ease Curve tool presets in Sequencer, Curve Editor and UMG (plugin Ease Curve Tool).
4. 5.7 Constraint window (Constraints, Space Switching, Snapper) with Current Frame / From Start / Infinite modes; Selection Sets.
5. 5.8: selection synced across Viewport, Sequencer, Curve Editor (Link icon); Simple View (Ctrl+Backspace); Configure AutoBake to swap baked vs live ...
6. 5.8 audio: Control Bus and Control Bus Mix tracks; MRQ submix selection for audio export.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER bake animation without keeping the source rig setup.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: the baked animation assets and `UnrealEditor-Cmd <Project>.uproject -run=DataValidation -unattended` with zero errors for the touched assets.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Tools status per pin is recorded
- [ ] Baked output is reviewed
- [ ] Source setup is preserved
- [ ] Run the Sequence Validator on every shot before `/release-checklist` or a render; attach results.
- [ ] Validator is Experimental in 5.7 - treat it as an aid, not a gate.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Sequence Validator Experimental; Ease Curve Beta; Selection Sets; Animation Mode consolidation. |
| 5.8.4 | Linked selection/filters, Simple View, AutoBake, Animation Mixing (Experimental), Control Bus tracks. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `SequenceValidator` (Sequence Validator): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: true; 5.8.4: true - enable it explicitly when it is not on by default.
- Plugin `EaseCurveTool` (Ease Curve Tool): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: true; 5.8.4: true - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7#sequencevalidator(experimental)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#simpleviewforsequencer
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#animationmixinginsequencer(experimental)
<!-- skill-contract:end -->
