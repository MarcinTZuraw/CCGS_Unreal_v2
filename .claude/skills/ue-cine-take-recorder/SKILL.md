---
name: ue-cine-take-recorder
description: "MUST use when a take is recorded with Take Recorder (UTakeRecorder, UTakeRecorderSources, UTakeMetaData, UTakePreset) and proven with a CCGS_CINE TAKE line. Live Link sources: ue-live-link-hub."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [unreal-specialist, tools-programmer, producer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Sequencer, Movie Render Pipeline and the other official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Virtual production / cinematic recording (official Take Recorder types). Complements `ue-live-link-hub` and `ue-cine-sequencer-authoring`.

# Take Recorder

`ue-cine-sequencer-authoring` covers take *tracks* already on a sequence. `ue-live-link-hub` covers Live Link Hub, not Take Recorder itself. This skill is the recording pass.

The official plugin is `Takes` (`Engine/Plugins/VirtualProduction/Takes/Takes.uplugin`) on both pins. It is not marked beta or experimental, and it does not declare `EnabledByDefault` true — enable it only after sign-off, a lock, and "May I write this to [path]?".

Official types on both pins: `UTakeRecorder`, `UTakeRecorderSources`, `FTakeRecorderParameters`, `UTakeRecorderPanel`, `UTakeMetaData`, `UTakePreset`. Record sources through `UTakeRecorderSources`; do not invent source class names that are not confirmed on this pin.

A recorded take that lands as a sequence may also carry `UMovieSceneTakeTrack` / `UMovieSceneTakeSection`. Live Link sources, if used, still follow `ue-live-link-hub` for the Live Link plugins.

On both pins use `-RenderOffScreen` (real RHI, off-screen), never `-nullrhi`.

The host must print:

`CCGS_CINE TAKE pin=<5.7.4|5.8.4> sources=<int> recorded=<0|1>`

FAIL if the line is missing, if the plugin was not enabled, if `sources` is 0 when a source was required, or if `recorded` is 0.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `Takes` (not default-on) | available | available |
| `UTakeRecorder`, `UTakeRecorderSources`, `FTakeRecorderParameters`, `UTakeRecorderPanel` | available | available |
| `UTakeMetaData`, `UTakePreset` | available | available |

## Related skills

- `ue-live-link-hub`
- `ue-cine-sequencer-authoring`
- `ue-sequencer-anim-tools`

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a take must be recorded with official Take Recorder types and must emit `CCGS_CINE TAKE`. Do NOT use it for: placing take tracks only (`ue-cine-sequencer-authoring`); Live Link Hub setup (`ue-live-link-hub`); Movie Render jobs (`ue-cine-mrq-mrg`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the sources to record, the take preset or metadata, the destination, and the expected `sources` count.
3. Confirm plugin `Takes` on this pin and enable it after sign-off and a lock (it is not declared enabled by default).
4. Configure `UTakeRecorderSources` and start the recorder through official `UTakeRecorder` / `FTakeRecorderParameters` types. Lock before writing recorded assets.
5. Capture `CCGS_CINE TAKE`. Use `-RenderOffScreen` on both pins. FAIL if `recorded` is 0 or required sources are missing.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on either pin; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_CINE TAKE` line is missing or when a written FAIL threshold is crossed.
- NEVER invent Take Recorder source classes that are not confirmed on this pin.
- NEVER treat a Live Link Hub check as a take-recording proof.
- NEVER skip enabling plugin `Takes` when it is not already on.

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state, the official recorder and source types, the recorded asset path, the launch command, and a `CCGS_CINE TAKE pin=... sources=... recorded=...` line.
- FAIL if the line is missing, if `Takes` was not enabled, if `sources` is 0 when required, or if `recorded` is 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Plugin `Takes` is enabled after sign-off
- [ ] Recorder types are official (`UTakeRecorder`, `UTakeRecorderSources`)
- [ ] Metadata / preset types are official when used
- [ ] This is not only a Live Link Hub check
- [ ] Host used `-RenderOffScreen` (both pins)
- [ ] `CCGS_CINE TAKE` shows `recorded=1`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `Takes` and the listed recorder types are present and not declared enabled by default. A live recording was not executed in this staging pass. |
| 5.8.4 | The same plugin and types are present. A live recording was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can prevent a recorded camera or scene capture from being useful even if the take asset is saved — do not use it.
- 5.8.4: do not require 5.8-only experimental Sequencer toolsets for a basic take.
- Both pins: a take track already on a sequence is authoring (`ue-cine-sequencer-authoring`), not a recording proof.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/VirtualProduction/Takes/Takes.uplugin` and TakesCore / TakeRecorderSources headers for `UTakeRecorder`, `UTakeRecorderSources`, `FTakeRecorderParameters`.
<!-- skill-contract:end -->
