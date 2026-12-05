---
name: ue-harmonix-music-clock
description: "MUST use when gameplay follows musical time with Harmonix: UMusicClockComponent beat/bar/section events, MIDI tempo maps, Harmonix MetaSound MIDI nodes, quantised rhythm judgement. Non-MIDI audio scheduling: ue-audio-quartz."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [engine-programmer, gameplay-programmer, sound-designer, audio-director]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Source:** original CCGS skill (provenance `wlasny_PP`, 2026-11-28) written from identifier checks in the official 5.7.4 and 5.8.4 engine trees: `Engine/Plugins/Runtime/Harmonix` and `Engine/Plugins/Runtime/MusicEnvironment`. No text was copied from unlicensed skill collections. Facts not present on the active pin are left out (`NOT SOURCEABLE`).
> **Pin:** Unreal Engine 5.7.4 and 5.8.4
> **Role:** Music-synchronised gameplay (C++, Blueprint, data). Complements `ue-metasounds`, `ue-audio-metasound-assets` and `ue-audio-quartz`.

# Harmonix music clock

Harmonix ships as the official plugin `Engine/Plugins/Runtime/Harmonix/Harmonix.uplugin`. On both pins the descriptor has `IsBetaVersion` and `IsExperimentalVersion` set, so every use needs the risk acceptance recorded for EXP plugins in `docs/WYMAGANIA-CCGS-UE-AAA.md` before a Shipping build. Its dependencies are `Metasound` (on the allowlist), `MusicEnvironment` (`Engine/Plugins/Runtime/MusicEnvironment`, also Beta + Experimental) and `EditorScriptingUtilities` (allowlisted, `Q-ARCHITECTURE-002`). The engine enables the dependencies with the plugin; record them in the plugin review, but do not add them to `.uproject` by hand unless the owner approves.

## What the plugin gives a game

| Need | Official piece (both pins unless marked) | Module |
|---|---|---|
| Song tempo, time signature and sections as data | `UMidiFile` ("Standard MIDI File", `.mid` import through `MidiFileFactory`) | `HarmonixMidi` / `HarmonixMidiEditor` |
| A clock that gameplay can read and subscribe to | `UMusicClockComponent` (`UActorComponent`, implements `IMusicEnvironmentClockSource`) | `HarmonixMetasound` |
| Music playback that drives the clock | a MetaSound with Harmonix nodes (`MidiPlayerNode`, `MidiClockStateNode`, `TransportWavePlayerControllerNode`, `MetronomeNode`, ...) whose `MIDI Clock` output feeds the component | `HarmonixMetasound` |
| Visual pulse / meters | `MusicTempometerComponent`, `MusicParameterBlueprintLibrary` | `HarmonixMetasound` |
| Musical timers and quantise from Blueprint | `BP_AddTimer`, `RemoveTimer`, `PauseTimer`, `Quantize(FMusicTimestamp, ...)`, `MsToBeat` (`MusicTimerManager.h`) | **5.8.4 only** |

Node list checked on 2026-11-28: 39 node sources in `HarmonixMetasound/Private/HarmonixMetasound/Nodes` on 5.7.4; 5.8.4 adds `MidiNoteGeneratorNode`.

## C++ path

Build.cs: add `"HarmonixMetasound"` (component) and `"HarmonixMidi"` (MIDI types) to the module that owns the gameplay class. Header: `HarmonixMetasound/Components/MusicClockComponent.h`.

- Drive method: `EMusicClockDriveMethod` is `WallClock`, `MetaSound` or `Custom`. For a song that plays audio, use `MetaSound`: create the component with `UMusicClockComponent::CreateMetasoundDrivenMusicClock` or call `ConnectToMetasoundOnAudioComponent` on an `UAudioComponent` that plays the MetaSound. The output name is the `MetasoundOutputName` property (default `MIDI Clock`); it must match the MetaSound output. `WallClock` (`CreateWallClockDrivenMusicClock`, `ConnectToWallClockForMidi`, `SetTempoMapForWallClock`) is for menus and tests with no audio.
- Transport: `Start`, `Pause`, `Continue`, `Stop`; state from `GetState()` (`EMusicClockState`: `Stopped`, `Paused`, `Running`).
- Events (`BlueprintAssignable`): `BeatEvent(BeatNumber, BeatInBar)`, `BarEvent`, `SectionEvent`, `PlayStateEvent`, `MusicClockConnectedEvent`, `MusicClockDisconnectedEvent`, and the three discontinuity events for loop or seek (`AudioRender...`, `PlayerExperience...`, `VideoRender...MusicTimeDiscontinuityEvent`).
- Timebase: `TimebaseForBarAndBeatEvents` takes `ECalibratedMusicTimebase` (`AudioRenderTime`, `ExperiencedTime`, `VideoRenderTime`, `RawAudioRenderTime`, from `Harmonix/MusicalTimebase.h`). Judge player input against `ExperiencedTime`; schedule audio against `AudioRenderTime`. Mixing the two is the most common timing bug.
- Reading time: `GetCurrentTimestamp`, `GetSongPos`, `GetCurrentBeatsPerMinute`, `GetCurrentTimeSignature`, `GetDistanceToClosestBeat`, `GetDistanceToNextBeat`, `GetDistanceFromCurrentBar`, `BeatToMs`, `BarToMs`, `TickToMs`, `GetSongLengthMs`, `GetSongRemainingMs`, section getters (`GetCurrentSectionName`, `GetSongSections`).

## Blueprint path

Add the component to the actor that owns the song. Bind `BeatEvent` and `BarEvent` for visuals and AI pulses; use `GetDistanceToClosestBeat` in the input handler for a judgement window. Keep the judgement thresholds in data (below), not as literals in the graph. On 5.8.4 prefer `BP_AddTimer` and `Quantize` for "act on the next beat"; on 5.7.4 compute it with `GetDistanceToNextBeat` or do it in C++ with `Quantize(FMusicalTime, ...)`.

## Data

- `UMidiFile` per song: tempo map, time signature, section markers. Import `.mid` from `SourceArt`; never author tempo by hand when a MIDI file exists.
- Judgement windows, latency offset and scoring: a project `UPrimaryDataAsset` or DataTable (owner `game-designer`), per difficulty. The values come from the game design document; this skill does not set them.
- Audio: the song MetaSound (owner `sound-designer`), built with `ue-audio-metasound-assets`.

## Python (editor only)

Only when the project has `PythonScriptPlugin` enabled (allowlisted for both pins, `Q-ARCHITECTURE-002`). Run through `python tools/ue_run.py python --script <file>`, never through a remote console. A check script may list `unreal.MidiFile` assets under the song folder and confirm that each song MetaSound has a matching MIDI file. If Python is not enabled, record the step as "not applicable".

## Proof

1. Engine self-test of the plugin on the active pin: `python tools/ue_run.py test --filter Harmonix.Midi` and `--filter Harmonix.Metasound` (78 `Harmonix.*` test name literals in the plugin test sources on 5.7.4, 111 on 5.8.4). Exit code 0 and the test log are evidence.
2. Project functional test with a wall-clock or MetaSound-driven clock that runs a known tempo for a fixed time and prints:

`CCGS_AUDIO MUSIC_CLOCK pin=<5.7.4|5.8.4> drive=<WallClock|MetaSound> bpm=<n> beats=<n> expected=<n> state=<Running|Stopped>`

FAIL when the line is missing, when `beats` differs from `expected` by more than one beat, or when `state` is not the one the test asked for. A MetaSound-driven run needs an audio-capable host (no `-nosound`; 5.7.4 uses `-RenderOffScreen`).

## Genre profiles

- `rhythm`: the core. MIDI tempo map, `ExperiencedTime` judgement, latency offset in the save game, beat-locked note highway (`ue-niagara-vfx`, `ue-umg-commonui`).
- `fps`, `tpp_action`, `fighting`: optional music-reactive layers (beat-synced VFX or enemy pulses) on `BeatEvent` / `BarEvent`; never gate combat input on the music clock unless the game design document says so.
- `sim_management`, `sandbox_building`: section events to switch music intensity; data-driven.
- Any genre with a menu: wall-clock drive for UI pulses without audio.

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when gameplay, UI or VFX must follow musical time through Harmonix: `UMusicClockComponent`, a tempo map from a `UMidiFile`, Harmonix MetaSound MIDI nodes, beat/bar/section events or quantised actions. Do NOT use it for: sample-accurate scheduling without MIDI (`ue-audio-quartz`); MetaSound graph authoring alone (`ue-audio-metasound-assets`); native MetaSound node registration (`ue-audio-metasound-cpp-nodes`).

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. Read the inputs this skill names: the song list, the MIDI file per song, the drive method, the timebase for events and the judgement data from the game design document.
3. Confirm `Harmonix` is in `project.yaml` `engine_plugins` for the pin and that the EXP risk acceptance is recorded; list `MusicEnvironment` and `EditorScriptingUtilities` as dependencies in the plugin review.
4. Import each `.mid` from `SourceArt` as `UMidiFile` and connect the clock: MetaSound drive through `ConnectToMetasoundOnAudioComponent` with the matching `MetasoundOutputName`, or wall-clock drive for menus and tests.
5. Bind beat, bar and section events, choose `ECalibratedMusicTimebase` per consumer (`ExperiencedTime` for input judgement, `AudioRenderTime` for audio scheduling) and keep thresholds in a data asset. Lock and ask before writing source or assets.
6. Run `python tools/ue_run.py test --filter Harmonix.Midi` on the active pin, then the project functional test that prints `CCGS_AUDIO MUSIC_CLOCK`.
7. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER call `BP_AddTimer`, `RemoveTimer`, `PauseTimer`, `MsToBeat`, `TryGetAudioSourceLocation` or the Blueprint `Quantize(FMusicTimestamp, ...)` on 5.7.4; they exist only in the 5.8.4 header.
- NEVER judge player input against `AudioRenderTime` or `RawAudioRenderTime`; input judgement uses `ExperiencedTime` plus the calibrated latency offset.
- NEVER hard-code BPM, time signature or section times when a `UMidiFile` tempo map exists for the song.
- NEVER ship a build with Harmonix without the recorded EXP risk acceptance, and NEVER pass `-nosound` on a MetaSound-driven proof run.

### 4. Definition of Done (evidence required)

- Required evidence: the pin, the `Harmonix.*` automation run (command, exit code, log path), the `CCGS_AUDIO MUSIC_CLOCK` line, the MIDI asset per song and the data asset holding the judgement windows.
- FAIL if the line is missing, if `beats` differs from `expected` by more than one beat, if a 5.8-only call is used on 5.7.4, or if input is judged on an audio-render timebase.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Tempo, time signature and sections come from a `UMidiFile`, not literals
- [ ] `MetasoundOutputName` matches the MetaSound `MIDI Clock` output
- [ ] Input judgement uses `ExperiencedTime` and a saved latency offset
- [ ] Loop and seek are handled through the discontinuity events
- [ ] No 5.8-only timer or quantise call on 5.7.4
- [ ] `Harmonix.Midi` automation tests pass on the active pin
- [ ] `CCGS_AUDIO MUSIC_CLOCK` beat count within one beat of expected

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | `Harmonix` plugin (Beta + Experimental) with `UMusicClockComponent`: transport, beat/bar/section events, tempo and distance getters, `CreateMetasoundDrivenMusicClock`, `ConnectToMetasoundOnAudioComponent`, wall-clock drive; `Quantize(FMusicalTime, ...)` in C++ only. 78 `Harmonix.*` test name literals. A live project run was not executed in this staging pass. |
| 5.8.4 | Everything from 5.7.4 plus `MusicTimer.h`, `MusicTimerManager.h`, `MusicSourceBlueprintLibrary.h`, Blueprint `BP_AddTimer` / `RemoveTimer` / `PauseTimer` / `Quantize(FMusicTimestamp, ...)` / `MsToBeat` / `TryGetAudioSourceLocation` / `GetCurrentTimeSignatureStruct`, and `MidiNoteGeneratorNode`. 111 `Harmonix.*` test name literals. A live project run was not executed in this staging pass. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: there is no Blueprint quantise or musical timer; a graph copied from a 5.8.4 project will not compile. Use `GetDistanceToNextBeat` or C++ `Quantize(FMusicalTime, ...)`.
- 5.8.4: the new timers are convenient but still tied to the clock state; a timer added while the clock is `Stopped` must be checked against the 5.8.4 header before relying on it.
- Both pins: a renamed MetaSound output leaves the component connected to nothing and no beat events fire; check `MusicClockConnectedEvent`.
- Both pins: `MusicEnvironment` is Beta + Experimental too; the EXP risk note covers both plugins.

### 8. Sources

- CCGS-authored skill (this repository); provenance `wlasny_PP`. Identifier checks in the official 5.7.4 and 5.8.4 engine trees on 2026-11-28.
- `Engine/Plugins/Runtime/Harmonix/Harmonix.uplugin`; `Source/HarmonixMetasound/Public/HarmonixMetasound/Components/MusicClockComponent.h`; `Source/Harmonix/Public/Harmonix/MusicalTimebase.h`; `Source/HarmonixMidi/Public/HarmonixMidi/MidiFile.h`; `Source/HarmonixMidiEditor/Private/MidiFileFactory.h`; `Engine/Plugins/Runtime/MusicEnvironment/MusicEnvironment.uplugin`.
- `docs/WYMAGANIA-CCGS-UE-AAA.md` (plugin allowlist and EXP risk rule).
<!-- skill-contract:end -->
