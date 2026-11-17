---
name: ue-motion-import-anim
description: "MUST use when an animation or motion-matching dataset is imported through Interchange to UAnimSequence with a licence tag and a CCGS_MOTION IMPORT line. General import: ue-import-interchange; skeleton reimport: ue-skeleton-reimport-compat."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, unreal-specialist, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (the official animation and movement plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools (official Interchange animation import and a licence receipt). Complements `ue-import-interchange`, `ue-interchange-58` and `ue-skeleton-reimport-compat`.

# Animation / dataset import with a licence tag

General Interchange planner/executor work stays in `ue-import-interchange` and `ue-interchange-58`. Skeleton reimport compatibility stays in `ue-skeleton-reimport-compat`. This skill is the animation-only pass: official Interchange animation types produce a `UAnimSequence`, and every imported sequence (or dataset clip feeding Pose Search) carries a licence tag.

Official types on both pins, under the default-on `Interchange` plugin:

- `UInterchangeAnimSequenceFactory` — `Engine/Plugins/Interchange/Runtime/Source/Import/Public/Animation/InterchangeAnimSequenceFactory.h`
- `UInterchangeAnimSequenceFactoryNode`
- `UInterchangeAnimationTrackSetNode` and related track nodes in `InterchangeAnimationTrackSetNode.h`
- `UInterchangeGenericAnimationPipeline` (used by the official animation pipeline)

The skill text is `wlasny_PP`. The imported bytes are not: record the licence tag (the project's own tag, or a declared third-party licence) before the import is considered done. An import with no licence tag is FAIL. Use exactly one CCGS asset provenance tag: `wlasny_PP` (made from scratch by the project), `producent_1_1` (unchanged third-party or Epic file), `pochodny_od_producenta` (edited third-party file, including anything derived from the Game Animation Sample) or `licencja_nieznana` (unknown - blocks commercial use and counts as FAIL for a product build). Do not copy Game Animation Sample clips; if a clip originates from that sample, cite `pochodny_od_producenta` and still record the sample's licence terms — never paste its content into the repository as original work.

On 5.7.4, if an editor host is used, pass `-RenderOffScreen` and never `-nullrhi`.

The host must print:

`CCGS_MOTION IMPORT pin=<5.7.4|5.8.4> seq=<asset> licence=<tag> frames=<int>`

FAIL if the line is missing, if `licence` is empty or not one of the four tags, if it is `licencja_nieznana` for a product build, if `frames` is 0, or if the result is not a `UAnimSequence`.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `Interchange` (`EnabledByDefault` true) | available | available |
| `UInterchangeAnimSequenceFactory`, `UInterchangeAnimSequenceFactoryNode`, `UInterchangeAnimationTrackSetNode` | available | available |
| `UAnimSequence` | available | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when an animation sequence or motion-matching dataset clip is imported to `UAnimSequence` and must carry a licence tag plus `CCGS_MOTION IMPORT`. Do NOT use it for: general Interchange planner/executor work (`ue-import-interchange`, `ue-interchange-58`); skeleton compatibility (`ue-skeleton-reimport-compat`); copying Game Animation Sample clips.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the source file, the expected official factory or pipeline, the destination path, and the licence tag that must be recorded.
3. Confirm plugin `Interchange` and the official animation factory / track-set / pipeline types on this pin. Do not invent factory names.
4. Refuse to import when the licence tag is missing. Run the official Interchange animation path to produce a `UAnimSequence` only after a lock and "May I write this to [path]?". Do not copy Game Animation Sample content.
5. Capture `CCGS_MOTION IMPORT` with `licence` and `frames`. On 5.7.4 editor hosts use `-RenderOffScreen`. FAIL if `licence` is empty, `frames` is 0, or the object is not `UAnimSequence`.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_MOTION IMPORT` line is missing or when a written FAIL threshold is crossed.
- NEVER import animation without a recorded licence tag.
- NEVER copy Game Animation Sample clips into the project as original content.
- NEVER redo the general Interchange planner/executor contract, or skip `ue-skeleton-reimport-compat` when the skeleton itself changes.

### 4. Definition of Done (evidence required)

- Required evidence: the source path, the official factory or pipeline used, the licence tag, the resulting `UAnimSequence` path, and a `CCGS_MOTION IMPORT pin=... seq=... licence=... frames=...` line.
- FAIL if the line is missing, if `licence` is empty or not one of the four tags, if it is `licencja_nieznana` for a product build, if `frames` is 0, if the result is not a `UAnimSequence`, or if sample content was copied.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Factory / pipeline types are official Interchange animation types
- [ ] Result object is `UAnimSequence`
- [ ] Licence tag is recorded in the proof line
- [ ] `frames` is greater than 0
- [ ] Game Animation Sample content was not copied
- [ ] 5.7.4 editor hosts used `-RenderOffScreen`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Interchange is default-on. The official animation factory, factory node, track-set node and `UAnimSequence` were found. A live import was not executed in this staging pass. |
| 5.8.4 | The same official Interchange animation types are present. A live import was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: a clip imported without a licence tag is still FAIL even if the factory succeeds.
- 5.8.4: do not pull 5.8-only Interchange stacks (cloth, AxF, and similar) into a skeletal animation import.
- Both pins: the skill text being `wlasny_PP` does not licence the animation bytes. Dataset clips added to Pose Search need the same tag.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/Interchange/Runtime/Source/Import/Public/Animation/InterchangeAnimSequenceFactory.h`, `InterchangeAnimationTrackSetNode.h`, `InterchangeGenericAnimationPipeline`.
<!-- skill-contract:end -->
