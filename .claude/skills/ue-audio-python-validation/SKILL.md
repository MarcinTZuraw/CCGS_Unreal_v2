---
name: ue-audio-python-validation
description: "MUST use when headless or Python validation of Unreal audio must emit a CCGS_AUDIO PYVAL line: PythonScriptPlugin, -ExecutePythonScript, -AllowCommandletAudio for commandlets, -muteaudio instead of -nosound. 5.8-only CVars forbidden on 5.7.4."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [qa-lead, tools-programmer, engine-programmer]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-17) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees (Engine audio runtime, AudioMixer, and the official plugins named in the body). No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** QA / tools (headless Python audio proofs and host flags). Complements `ue-automation-tests` and the feature-specific `ue-audio-*` skills.

# Headless and Python validation for official audio

Feature skills emit their own `CCGS_AUDIO` lines. This skill is the shared host: run a pin-confirmed Python or headless editor pass that can actually render audio, and prove the device came up.

On both pins the official Python plugin is `PythonScriptPlugin` (`Engine/Plugins/Experimental/PythonScriptPlugin/PythonScriptPlugin.uplugin`): Beta, `EnabledByDefault` false. Enable it only after sign-off, a lock, and "May I write this to [path]?". Editor hosts use `-ExecutePythonScript=`. A commandlet cannot use that token; use `-run=PythonScript` only after confirming it on this pin.

Official audio-host rules (both pins, `FApp::CanEverRenderAudio` in `Core/Public/Misc/App.h` and `FAudioDeviceManager::GetOrCreate`):

- Do not pass `-nosound`. That flag disables the audio device manager unless `-enablesound` is also present. The engine logs that audio was disabled and points at `-nosound`.
- Commandlets start with audio off (`PRIVATE_GAllowCommandletAudio` defaults false). Pass `-AllowCommandletAudio` (`LaunchEngineLoop.cpp`).
- To mute speakers without stopping the mixer, pass `-muteaudio` or set `au.MuteAudio 1`. Official comments describe this as the safer mute: analysis, gameplay hooks, and memory/perf profiles stay valid.
- On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.

The host must print:

`CCGS_AUDIO PYVAL pin=<5.7.4|5.8.4> device=<0|1> assets=<int> playable=<int>`

FAIL if the line is missing, if `device` is 0, if Python was unavailable, or if `playable` is below the written minimum.

## Identifiers checked (2026-11-17)

| Identifier | 5.7.4 | 5.8.4 |
|---|---|---|
| `PythonScriptPlugin` (Beta, `EnabledByDefault` false) | available | available |
| `FApp::CanEverRenderAudio`, `-nosound`, `-enablesound`, `-muteaudio`, `au.MuteAudio`, `-AllowCommandletAudio` | available | available |
| `-RenderOffScreen` (LaunchEngineLoop) | available | available |

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the proof line.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when a headless or Python audio validation host must emit `CCGS_AUDIO PYVAL` and prove the audio device is up. Do NOT use it for: feature-specific asset proofs (`ue-audio-metasound-assets`, Quartz, Modulation, and the other `ue-audio-*` skills); general non-audio automation (`ue-automation-tests`); passing `-nosound` and treating silence as a pass.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the script or editor command, whether the host is an editor or a commandlet, the asset list, and the minimum `playable` count.
3. Confirm `PythonScriptPlugin` on this pin. Enable it only after sign-off and a lock. Choose `-ExecutePythonScript` on an editor host, or a pin-confirmed commandlet token (never pass `-ExecutePythonScript` to a commandlet).
4. Build the command line: no `-nosound`; commandlets include `-AllowCommandletAudio`; optional mute via `-muteaudio` or `au.MuteAudio 1`. On 5.7.4 use `-RenderOffScreen`, never `-nullrhi`.
5. Run the host, capture `CCGS_AUDIO PYVAL`, and confirm `device=1`. FAIL if the device manager did not initialize or if `playable` is below the written minimum.
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER pass `-nullrhi` on 5.7.4; use `-RenderOffScreen`.
- NEVER pass `-nosound` on a proof host: `FApp::CanEverRenderAudio()` disables the audio device manager when `-nosound` is present without `-enablesound`.
- NEVER report PASS when the `CCGS_AUDIO` line is missing or when a written FAIL threshold is crossed.
- NEVER pass `-ExecutePythonScript` to a commandlet; the official executer rejects it.
- NEVER pass `-nosound` on this host. Use `-muteaudio` or `au.MuteAudio 1` when output must be silent.
- NEVER omit `-AllowCommandletAudio` when the host is a commandlet.
- NEVER require a 5.8-only audio CVar on 5.7.4.

### 4. Definition of Done (evidence required)

- Required evidence: the launch command (all audio-host flags visible), plugin enable state, proof the host ran, and a `CCGS_AUDIO PYVAL pin=... device=... assets=... playable=...` line compared to the written minimums.
- FAIL if the line is missing, if Python was unavailable, if `device` is 0, if `-nosound` was used, if a commandlet lacked `-AllowCommandletAudio`, or if `playable` is below the minimum.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] `PythonScriptPlugin` is present and enabled only after sign-off
- [ ] Editor hosts used `-ExecutePythonScript`; commandlets did not
- [ ] Commandlets passed `-AllowCommandletAudio`
- [ ] `-nosound` was not passed; mute used `-muteaudio` or `au.MuteAudio` if needed
- [ ] 5.7.4 used `-RenderOffScreen`
- [ ] `CCGS_AUDIO PYVAL` shows `device=1`

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `PythonScriptPlugin` is present (Beta, off by default). `-nosound` / `-AllowCommandletAudio` / `-muteaudio` / `au.MuteAudio` / `-RenderOffScreen` are in the official Core, Launch and AudioMixer trees. A live Python audio run was not executed in this staging pass. |
| 5.8.4 | The same plugin and the same official host flags are present. A live Python audio run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: `-nullrhi` can exit before Python starts, so a missing line looks like a script bug. `-nosound` leaves `FAudioDeviceManager` uninitialized (`device=0`) even if Python ran.
- 5.8.4: the same `-nosound` rule applies. Do not require 5.8-only CVars (`au.submix.solo`, Modulation clamp CVars, AGV priority CVars) in a shared validation script that also runs on 5.7.4.
- Both pins: `-muteaudio` and `au.MuteAudio` mute the final output submix; they must not be confused with `-nosound`, which tears down the device.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-17.
- `Engine/Source/Runtime/Core/Public/Misc/App.h` (`CanEverRenderAudio`, `IsAudioMuted`), `Engine/Source/Runtime/Launch/Private/LaunchEngineLoop.cpp` (`-AllowCommandletAudio`), `AudioDeviceManager.cpp`, `au.MuteAudio` in `AudioMixerDevice.cpp`, `PythonScriptPlugin.uplugin`.
<!-- skill-contract:end -->
