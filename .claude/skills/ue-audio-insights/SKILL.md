---
name: ue-audio-insights
description: "Audio Insights (Beta 5.7, Production Ready 5.8): live monitoring, loudness metering, signal flow, event log, plots; Waveform Editor (Beta 5.8). MUST use when audio performance or behaviour must be diagnosed with Audio Insights."
user-invocable: false
allowed-tools: Read, Glob, Grep
model: inherit
owners: [audio-director, sound-designer, performance-analyst]
engine-pin: "Unreal Engine 5.7.4 and 5.8.4"
---

> **Źródło / Source:** original CCGS skill (2026-11-16) written from Epic's official Unreal Engine documentation and release notes only - every fact links to a versioned page under References. Facts Epic does not document are left out; report them as `NOT SOURCEABLE`, never guess an API or console variable.
> **Właściciele / owners:** audio-director, sound-designer, performance-analyst
> **Pin:** Unreal Engine 5.7.4 and 5.8.4

# Audio Insights, Waveform Editor and WASAPI

Audio Insights is Epic's primary audio profiling/debugging tool, in editor and standalone (via Unreal Insights).

## Availability per engine pin

| Pin | Status |
|---|---|
| UE 5.7.4 | Audio Insights Beta; Waveform Editor shows markers/loop regions. |
| UE 5.8.4 | Audio Insights Production Ready; Waveform Editor Beta; WASAPI default on Windows/Xbox. |

Plugins (read-only check of the `.uplugin` files in the installed 5.7.4 and 5.8.4 engine trees, 2026-11-16; plugin behaviour NOT verified against an install):

| Plugin (`.uplugin`) | Name in Edit > Plugins | Present in | EnabledByDefault |
|---|---|---|---|
| `AudioInsights` | Audio Insights | 5.7.4 and 5.8.4 | 5.7.4: true; 5.8.4: true |
| `AudioInsightsRuntime` | Audio Insights Runtime | 5.8.4 | 5.8.4: true |
| `WaveformEditor` | Waveform Editor | 5.7.4 and 5.8.4 | 5.7.4: false; 5.8.4: false |

## Before you start (CCGS rules)

1. Read `project.yaml` `engine.version` and the `.uproject` `EngineAssociation`; never hardcode an engine path. Use the row for the active pin above; a 5.8-only step on a 5.7 pin is `NOT ASSESSED`.
2. Experimental or Beta status: production use needs `technical-director` sign-off through `/architecture-decision`.
3. Enabling a plugin or changing config edits the `.uproject` or `Config/*.ini`: take a lock (`python tools/locks.py acquire <path> --owner <agent> --task <id>`) and ask "May I write this to [path]?" first.
4. This skill is read-only guidance (`allowed-tools: Read, Glob, Grep`); it never approves `PROJECT_TRUTH.md` and never invents lore, mechanics or assets.

## When to use

- Loudness compliance, voice-count/mixing bugs, routing issues.
- Basic trims/fades without a DAW.

## When not to use

MetaSound graph authoring -> `/ue-metasounds`.

## Workflow

1. 5.7: live monitoring without writing to disk; snapshots/tail recording (up to 32 MB); loudness metering; scrollable event history.
2. 5.8: Loudness Metering (momentary/short-term/integrated, true peak), Signal Flow Visualizer, Control Bus Mix visibility, Event Log, Plots, configurable cache.
3. Waveform Editor 5.8: independent Fade transformations, toolbar reimport modes, Launch Transformations, LUFS/peak metadata auto-update.
4. WASAPI (5.8): module `AudioMixerWasapi` selected automatically (not a plugin); to revert add to `Config/Windows/WindowsEngine.ini`: `[Audio]` `AudioMixerModuleName=AudioMixerXAudio2` (lock + ask).

## Verify

- Record a loudness pass of a representative level; attach the Insights capture to the report.

## Gotchas

- Waveform Editor transformations change the SoundWave asset - lock first.

## Verdict

Report `PASS`, `CONCERNS`, `FAIL` or `NOT ASSESSED` with the active pin and the evidence (doc URL, log line, capture). Anything not run or not documented is `NOT ASSESSED` / `NOT SOURCEABLE`, never PASS.

## References

- [Audio Insights (5.8)](https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-insights-in-unreal-engine?application_version=5.8)
- [Audio Insights (5.7)](https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-insights-in-unreal-engine?application_version=5.7)
- [UE 5.8 release notes - Audio Insights](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#audioinsights(productionready))
- [UE 5.8 release notes - WASAPI](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#wasapi)

## Related skills

- `ue-metasounds`
- `ue-audio-subtitles`
- `ue-metasound-node-config`

<!-- skill-contract:begin (enforced by tools/test_skill_contract.py) -->
## Skill contract (enforced)

This block is binding. Where it is stricter than the text above, this block wins.

### 1. Trigger

You MUST use this skill when audio performance or behaviour must be diagnosed with Audio Insights. Do NOT use it for: MetaSound graph authoring -> `/ue-metasounds`.

### 2. Mandatory steps (in order)

1. Resolve the pin: read `project.yaml` `engine.version` (5.7 -> 5.7.4, 5.8 -> 5.8.4) and the `.uproject` `EngineAssociation`; run `python tools/ue_engine_path.py` and stop with NOT ASSESSED unless it reports CONSISTENT.
2. 5.7: live monitoring without writing to disk; snapshots/tail recording (up to 32 MB); loudness metering; scrollable event history.
3. 5.8: Loudness Metering (momentary/short-term/integrated, true peak), Signal Flow Visualizer, Control Bus Mix visibility, Event Log, Plots, ...
4. Waveform Editor 5.8: independent Fade transformations, toolbar reimport modes, Launch Transformations, LUFS/peak metadata auto-update.
5. WASAPI (5.8): module `AudioMixerWasapi` selected automatically (not a plugin); to revert add to `Config/Windows/WindowsEngine.ini`: `[Audio]` ...
6. Produce every Definition-of-Done item in section 4 and report the verdict with the active pin.

You MUST NOT skip, reorder or merge these steps; a step that does not apply is written down as "not applicable" with the reason, and a silently skipped step makes the result NOT ASSESSED.

### 3. Hard prohibitions

- NEVER use an API, class, plugin, console variable or editor feature that is not available on the active pin (5.7.4 or 5.8.4); 5.9-only or unreleased features are forbidden.
- NEVER guess a function, class, CVar, asset or file name: cite the engine source path under the installed engine, a versioned Epic doc URL (`?application_version=5.7` or `5.8`) or a file in this repository, or report NOT SOURCEABLE.
- NEVER claim an audio fix without a before/after Audio Insights trace.
- NEVER approve `PROJECT_TRUTH.md`, invent canon, or report "done" without the evidence in section 4.
- NEVER write files from this skill: it is read-only guidance (`allowed-tools: Read, Glob, Grep`); hand changes to the owner agent with a task card.

### 4. Definition of Done (evidence required)

- Required evidence: two Audio Insights traces (`-trace=default,audio`) before and after with the voice count and the changed sound settings listed.
- Each evidence item MUST be a file path, command with exit code, log excerpt or capture; state the pin it was produced on.
- "Done", "works" or "should work" without that evidence is FAIL. Anything not run is NOT ASSESSED, never PASS.

### 5. AAA quality checklist

- [ ] Voice counts and CPU are measured
- [ ] Virtualisation and concurrency are checked
- [ ] Traces come from the target configuration
- [ ] Record a loudness pass of a representative level; attach the Insights capture to the report.
- [ ] Waveform Editor transformations change the SoundWave asset - lock first.

### 6. Availability per engine pin

| Pin | Status for this skill |
|---|---|
| 5.7.4 | Audio Insights Beta; Waveform Editor shows markers/loop regions. |
| 5.8.4 | Audio Insights Production Ready; Waveform Editor Beta; WASAPI default on Windows/Xbox. |

### 7. Common mistakes / API pitfalls per pin

- 5.7.4: only what the 5.7.4 row states is available; a feature described only for 5.8 is NOT available on 5.7.4.
- 5.8.4: status can differ from 5.7.4 (Experimental -> Beta -> Production Ready); use the 5.8.4 row, not the 5.7 docs.
- Plugin `AudioInsights` (Audio Insights): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: true; 5.8.4: true - enable it explicitly when it is not on by default.
- Plugin `AudioInsightsRuntime` (Audio Insights Runtime): present in 5.8.4; EnabledByDefault 5.8.4: true - enable it explicitly when it is not on by default.
- Plugin `WaveformEditor` (Waveform Editor): present in 5.7.4 and 5.8.4; EnabledByDefault 5.7.4: false; 5.8.4: false - enable it explicitly when it is not on by default.

### 8. Sources

- CCGS-authored skill (this repository); facts are limited to the sources listed here and in the text above.
- https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-insights-in-unreal-engine?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/audio-insights-in-unreal-engine?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#audioinsights(productionready)
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8#wasapi
<!-- skill-contract:end -->
