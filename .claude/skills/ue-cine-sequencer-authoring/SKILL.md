---
name: ue-cine-sequencer-authoring
description: "MUST use when a Level Sequence is authored with shot tracks, subsequences or take tracks and proven with a CCGS_CINE SEQ line. Animation tools: ue-sequencer-anim-tools; C++ playback: ue-cpp-sequencer-cinematics."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [unreal-specialist, narrative-director, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Sequencer, Movie Render Pipeline and the other official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Cinematic authoring (official shot, subsequence and take tracks). Complements `ue-sequencer-anim-tools` and `ue-cpp-sequencer-cinematics`.

# Level Sequencer authoring: shots, subsequences and takes

`ue-cpp-sequencer-cinematics` is the C++ playback and binding skill. `ue-sequencer-anim-tools` covers Sequence Validator, Ease Curve and related editor tools. This skill is the authoring pass for a `ULevelSequence`: official cinematic shot tracks, subsequences and take tracks, with a duration proof.

Official types on both pins:

- Shots: `UMovieSceneCinematicShotTrack`, `UMovieSceneCinematicShotSection`
- Subsequences: `UMovieSceneSubTrack` and `UMovieSceneSubSection` (`Engine/Source/Runtime/MovieScene/Public/Sections/MovieSceneSubSection.h`). Do not invent `UMovieSceneSubSequenceSection` — that name was not found.
- Takes: `UMovieSceneTakeTrack`, `UMovieSceneTakeSection` in the `Takes` plugin (`Engine/Plugins/VirtualProduction/Takes/Takes.uplugin`). The plugin is not marked beta, but it does not declare `EnabledByDefault` true — enable it only after sign-off, a lock, and "May I write this to [path]?" when take tracks are in scope.

`LevelSequenceEditor` is present and enabled by default on both pins. Do not require Experimental `SequenceValidator` here (that is `ue-sequencer-anim-tools`).

On both pins the proof host uses `-RenderOffScreen` (real RHI, off-screen), never `-nullrhi`.

The host must print:

`CCGS_CINE SEQ pin=<5.7.4|5.8.4> shots=<int> subs=<int> takes=<int> duration_frames=<int>`

FAIL if the line is missing, if `duration_frames` is 0, or if every count is 0 when the brief required shots, subsequences or takes.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `ULevelSequence`; `UMovieSceneCinematicShotTrack` / `UMovieSceneCinematicShotSection` | available | available |
| `UMovieSceneSubTrack`, `UMovieSceneSubSection` | available | available |
| `UMovieSceneTakeTrack`, `UMovieSceneTakeSection`; plugin `Takes` | available | available |
| `UMovieSceneSubSequenceSection` | not found in scoped roots | not found in scoped roots |

## Related skills

- `ue-sequencer-anim-tools`
- `ue-cpp-sequencer-cinematics`
- `ue-cine-sequencer-python`

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a Level Sequence must be authored with cinematic shots, subsequences or take tracks and must emit `CCGS_CINE SEQ`. Do NOT use it for: C++ playback and runtime bindings (`ue-cpp-sequencer-cinematics`); Sequence Validator or Ease Curve tools (`ue-sequencer-anim-tools`); Movie Render Queue or Graph jobs (`ue-cine-mrq-mrg`, `ue-movie-render-graph`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the `ULevelSequence` path, whether shots, subsequences and/or takes are required, and the expected `duration_frames`.
3. Confirm official track types on this pin. Enable plugin `Takes` only when take tracks are in scope, after sign-off and a lock. Do not use the unsourced name `UMovieSceneSubSequenceSection`.
4. Author or inspect shots (`UMovieSceneCinematicShotTrack` / section), subsequences (`UMovieSceneSubTrack` / `UMovieSceneSubSection`) and takes (`UMovieSceneTakeTrack` / section) as required. Lock before writing assets.
5. Capture `CCGS_CINE SEQ` on the host. Use `-RenderOffScreen` on both pins. FAIL if `duration_frames` is 0 or required counts are missing.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on either pin; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_CINE SEQ` line is missing or when a written FAIL threshold is crossed.
- NEVER invent `UMovieSceneSubSequenceSection`; the official subsequence section is `UMovieSceneSubSection`.
- NEVER treat this skill as a C++ playback or Movie Render Graph skill.
- NEVER enable plugin `Takes` without a lock and sign-off when it is not already on.

### 4. Definition of Done (evidence required)

- Required evidence: the sequence path, official track/section types used, plugin enable state for `Takes` when used, the launch command, and a `CCGS_CINE SEQ pin=... shots=... subs=... takes=... duration_frames=...` line.
- FAIL if the line is missing, if `duration_frames` is 0, if required shot/sub/take counts are 0, or if an unsourced section class was used.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Asset is a `ULevelSequence`
- [ ] Shots use `UMovieSceneCinematicShotTrack` / section when required
- [ ] Subsequences use `UMovieSceneSubTrack` / `UMovieSceneSubSection`
- [ ] Take tracks used plugin `Takes` official types only
- [ ] Host used `-RenderOffScreen` (both pins)
- [ ] `CCGS_CINE SEQ` shows a non-zero `duration_frames`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Shot, subsequence and take track types are present. Plugin `Takes` is present and not declared enabled by default. A live authoring run was not executed in this staging pass. |
| 5.8.4 | The same official types and the same `Takes` plugin are present. A live authoring run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can exit before the sequence is inspected. A guessed `UMovieSceneSubSequenceSection` will not compile.
- 5.8.4: do not require 5.8-only Sequencer editor toolsets (`SequencerAnimMixerToolset`, `MovieSceneMixedControlRig`) for a shot/subsequence proof.
- Both pins: Sequence Validator work belongs in `ue-sequencer-anim-tools`, not here.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- Engine LevelSequence / MovieScene headers, `MovieSceneSubSection.h`, cinematic shot types, and `Engine/Plugins/VirtualProduction/Takes/`.
<!-- skill-contract:end -->
