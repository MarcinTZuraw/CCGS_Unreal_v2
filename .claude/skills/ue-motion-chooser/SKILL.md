---
name: ue-motion-chooser
description: "MUST use when a Chooser table is authored or evaluated (UChooserTable, UChooserFunctionLibrary::EvaluateChooser, FAnimNode_ChooserPlayer) with a CCGS_MOTION CHOOSER line. Chooser is off by default; overview in ue-motion-matching."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [systems-designer, gameplay-programmer, unreal-specialist]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (the official animation and movement plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Systems / animation (official Chooser tables). Complements `ue-motion-matching` (Chooser mentioned, not proven).

# Chooser tables and evaluation

`ue-motion-matching` mentions Choosers as a filter beside Pose Search. This skill is the table itself: a `UChooserTable` (`Engine/Plugins/Chooser/Source/Chooser/Internal/Chooser.h`) evaluated with `UChooserFunctionLibrary::EvaluateChooser` or `EvaluateChooserMulti` (`ChooserFunctionLibrary.h`). Columns implement `IChooserColumn`. The Anim Graph player is `FAnimNode_ChooserPlayer` on both pins.

The official plugin is `Chooser` (`Engine/Plugins/Chooser/Chooser.uplugin`). It is `EnabledByDefault` false and not marked beta on either pin. Enable it only after sign-off, a lock, and "May I write this to [path]?". Do not invent a class named `UChooserColumn` (the official column type is `IChooserColumn`). Do not require Experimental `UAFChooser` for this proof.

A Pose Search column type lives under the Pose Search plugin (`PoseSearchChooserColumn.h`) when Motion Matching results are filtered through a Chooser. Use it only after both plugins are enabled and the header is confirmed on this pin.

On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

The host must print:

`CCGS_MOTION CHOOSER pin=<5.7.4|5.8.4> table=<name> result=<0|1>`

FAIL if the line is missing, if the plugin was not enabled, or if `result` is 0 when a row was supposed to match.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `Chooser` (`EnabledByDefault` false) | available | available |
| `UChooserTable`, `IChooserColumn` | available | available |
| `UChooserFunctionLibrary::EvaluateChooser`, `EvaluateChooserMulti`, `FAnimNode_ChooserPlayer` | available | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Chooser table must be authored or evaluated and must emit `CCGS_MOTION CHOOSER`. Do NOT use it for: Pose Search database indexing (`ue-motion-pose-search-db`); the Motion Matching overview (`ue-motion-matching`); Experimental `UAFChooser`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the table asset, the context object, the expected result class or row, and whether evaluation is single (`EvaluateChooser`) or multi.
3. Confirm plugin `Chooser` on this pin and that it is enabled (it is not enabled by default). If a Pose Search column is required, also confirm `PoseSearch` and the official column header.
4. Evaluate through `UChooserFunctionLibrary::EvaluateChooser` or `EvaluateChooserMulti`, or play via `FAnimNode_ChooserPlayer`. Columns must be `IChooserColumn` implementations. Lock before enabling plugins.
5. Capture `CCGS_MOTION CHOOSER` on the host. On 5.7.4 use `-RenderOffScreen`. FAIL if `result` is 0 when a match was required.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_MOTION CHOOSER` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UChooserColumn` as a class name; use `IChooserColumn`.
- NEVER require Experimental `UAFChooser` for this proof.
- NEVER skip enabling the `Chooser` plugin (`EnabledByDefault` is false).

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state, the table path, the evaluate call or player node, the launch command, and a `CCGS_MOTION CHOOSER pin=... table=... result=...` line.
- FAIL if the line is missing, if `Chooser` was not enabled, if an unsourced column class was used, or if `result` is 0 when a match was required.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `Chooser` is enabled (not default)
- [ ] Table is a `UChooserTable`
- [ ] Evaluation used `EvaluateChooser` / `EvaluateChooserMulti` or `FAnimNode_ChooserPlayer`
- [ ] Columns are official `IChooserColumn` types
- [ ] `UAFChooser` was not required
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_MOTION CHOOSER` matches the written expectation

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `Chooser` is present and off by default. Table, function library and player node were found. A live evaluate was not executed in this staging pass. |
| 5.8.4 | The same plugin and types are present. A live evaluate was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a Pose Search column also needs the `PoseSearch` plugin; enabling only `Chooser` is not enough for that column type.
- 5.8.4: do not switch to Experimental `UAFChooser` APIs for a table that already evaluates with `UChooserFunctionLibrary`.
- Both pins: `EvaluateChooser` can legally return null when no row matches — that is `result=0` and FAIL only when the brief required a match.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Chooser/Chooser.uplugin`, `ChooserFunctionLibrary.h`, `Chooser/Internal/Chooser.h`, `IChooserColumn.h`, `AnimNode_ChooserPlayer.h`.
<!-- skill-contract:end -->
