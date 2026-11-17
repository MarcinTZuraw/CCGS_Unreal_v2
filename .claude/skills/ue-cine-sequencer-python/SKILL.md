---
name: ue-cine-sequencer-python
description: "MUST use when Sequencer is scripted through SequencerScripting (UMovieSceneSequenceExtensions, ULevelSequenceEditorBlueprintLibrary) with a CCGS_CINE PYSEQ line. The plugin is beta and off by default; it needs PythonScriptPlugin."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [tools-programmer, unreal-specialist, qa-lead]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Sequencer, Movie Render Pipeline and the other official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Tools (official SequencerScripting Python/Blueprint extensions). Complements `ue-cpp-sequencer-cinematics` and `ue-automation-tests`.

# Sequencer Python scripting

Runtime C++ playback stays in `ue-cpp-sequencer-cinematics`. This skill is editor scripting of a `ULevelSequence` through the official plugin `SequencerScripting` (`Engine/Plugins/MovieScene/SequencerScripting/SequencerScripting.uplugin`). It is marked beta on both pins and does not declare `EnabledByDefault` true. Enable it only after sign-off, a lock, and "May I write this to [path]?".

Official types on both pins:

- `UMovieSceneSequenceExtensions`
- `USequencerToolsFunctionLibrary` (`SequencerTools.h` / `SequencerTools.cpp`)
- `ULevelSequenceEditorBlueprintLibrary` (declared from the SequencerScripting editor module)

On both pins the Python host plugin is `PythonScriptPlugin` (Beta, `EnabledByDefault` false). Editor hosts use `-ExecutePythonScript=`. Do not pass that token to a commandlet. On both pins use `-RenderOffScreen` (real RHI, off-screen), never `-nullrhi`.

The host must print:

`CCGS_CINE PYSEQ pin=<5.7.4|5.8.4> bindings=<int> ok=<0|1>`

FAIL if the line is missing, if Python or `SequencerScripting` was unavailable, or if `ok` is 0.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| Plugin `SequencerScripting` (beta, not default-on) | available | available |
| `UMovieSceneSequenceExtensions`, `USequencerToolsFunctionLibrary`, `ULevelSequenceEditorBlueprintLibrary` | available | available |
| `PythonScriptPlugin` (Beta, `EnabledByDefault` false); `-ExecutePythonScript` | available | available |

## Related skills

- `ue-cine-sequencer-authoring`
- `ue-sequencer-anim-tools`
- `ue-automation-tests`

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when Sequencer must be scripted through official SequencerScripting types and must emit `CCGS_CINE PYSEQ`. Do NOT use it for: C++ playback (`ue-cpp-sequencer-cinematics`); headless Movie Render jobs (`ue-cine-mrq-mrg`); general non-Sequencer automation (`ue-automation-tests`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the sequence path, the script or editor command, the expected binding count, and whether the host is an editor or a commandlet.
3. Confirm plugins `SequencerScripting` and `PythonScriptPlugin` on this pin. Enable them only after sign-off and a lock (both are beta / not default).
4. Script only through official extension types (`UMovieSceneSequenceExtensions`, `USequencerToolsFunctionLibrary`, `ULevelSequenceEditorBlueprintLibrary`). Use `-ExecutePythonScript` on an editor host, never on a commandlet.
5. Capture `CCGS_CINE PYSEQ`. Use `-RenderOffScreen` on both pins. FAIL if `ok` is 0 or Python was unavailable.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on either pin; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host that plays or checks sound: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`; use `-muteaudio` to silence it.
- NEVER report PASS when the `CCGS_CINE PYSEQ` line is missing or when a written FAIL threshold is crossed.
- NEVER pass `-ExecutePythonScript` to a commandlet.
- NEVER invent undocumented Python type names; cite the official extension headers or report `NOT SOURCEABLE`.
- NEVER enable the beta `SequencerScripting` plugin without sign-off.

### 4. Definition of Done (evidence required)

- Required evidence: plugin enable state (beta noted), the official extension types used, the launch command, and a `CCGS_CINE PYSEQ pin=... bindings=... ok=...` line.
- FAIL if the line is missing, if Python or `SequencerScripting` was unavailable, if a commandlet received `-ExecutePythonScript`, or if `ok` is 0.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `SequencerScripting` is enabled after beta sign-off
- [ ] Script used official extension library types
- [ ] Editor hosts used `-ExecutePythonScript`; commandlets did not
- [ ] Host used `-RenderOffScreen` (both pins)
- [ ] `CCGS_CINE PYSEQ` shows `ok=1`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Plugin `SequencerScripting` is present (beta, not default-on). The listed extension types were found. A live Python Sequencer run was not executed in this staging pass. |
| 5.8.4 | The same beta plugin and extension types are present. A live Python Sequencer run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can exit before Python starts. Passing `-ExecutePythonScript` to a commandlet is rejected by the official executer.
- 5.8.4: do not require 5.8-only experimental Sequencer toolsets in a shared script that also runs on 5.7.4.
- Both pins: this is editor scripting, not a substitute for `ULevelSequencePlayer` gameplay playback.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Plugins/MovieScene/SequencerScripting/SequencerScripting.uplugin`, `MovieSceneSequenceExtensions.h`, `SequencerTools.h`.
<!-- skill-contract:end -->
